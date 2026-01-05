import azure.functions as func
import logging
import json
import os
from datetime import datetime

from webScrapper import scrape_topic
from gpt_extractor import ArchitectureExtractor
from duckduckSearch import search_ddg
from googleSearch import google_search
from azure.cosmos import CosmosClient
# from concurrent.futures import ThreadPoolExecutor

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

# ============================================
# Function 1: Generate Diagram (Main Orchestrator)
# ============================================
@app.route(route="generate-diagram", methods=["POST"])
def generate_diagram(req: func.HttpRequest) -> func.HttpResponse:
    """
    Main endpoint to generate HLD/LLD diagrams
    Request Body: {"topic": "Payment Gateway", "diagramType": "HLD"}
    """
    logging.info('Generate diagram request received')
    
    try:
        # Parse request
        req_body = req.get_json()
        topic = req_body.get('topic')
        diagram_type = req_body.get('diagramType', 'HLD')  # Default to HLD
        
        if not topic:
            return func.HttpResponse(
                json.dumps({"error": "Topic is required"}),
                mimetype="application/json",
                status_code=400
            )
        
        logging.info(f"Processing: {topic} ({diagram_type})")
        
        # Step 1: Search for URLs using DuckDuckGo
        logging.info("Step 1: Searching for URLs with DuckDuckGo...")
        search_query = f"{diagram_type} {topic} system design architecture"
        urls = search_ddg(search_query, 10)
        
        logging.info(f"DuckDuckGo returned {len(urls) if urls else 0} URLs")
        
        # Fallback to Google Search if DuckDuckGo returns no results
        if not urls:
            logging.info("No results from DuckDuckGo, trying Google Search...")
            try:
                google_api_key = os.getenv("GOOGLE_API_KEY")
                google_cx = os.getenv("GOOGLE_CX")
                
                logging.info(f"Google API Key present: {bool(google_api_key)}")
                logging.info(f"Google CX present: {bool(google_cx)}")
                
                if google_api_key and google_cx:
                    logging.info(f"Calling Google Search for topic: {topic}")
                    urls = google_search(topic, google_api_key, google_cx, num_results=10)
                    logging.info(f"Google Search returned {len(urls) if urls else 0} URLs")
                    if urls:
                        logging.info(f"Found {len(urls)} URLs from Google Search")
                        for i, url in enumerate(urls[:3], 1):
                            logging.info(f"  {i}. {url}")
                    else:
                        logging.warning("Google Search returned empty list")
                else:
                    logging.warning("Google Search credentials not configured in environment variables")
            except Exception as e:
                logging.error(f"Google Search failed with error: {str(e)}")
                import traceback
                logging.error(traceback.format_exc())
        
        if not urls:
            return func.HttpResponse(
                json.dumps({"error": "No search results found from DuckDuckGo or Google"}),
                mimetype="application/json",
                status_code=404
            )
        
        logging.info(f"Found {len(urls)} URLs total")
        
        # Step 2: Scrape content from URLs
        logging.info("Step 2: Scraping content...")
        from webScrapper import scrape_all_links
        scraped_data = scrape_all_links(urls)
        
        successful_scrapes = [s for s in scraped_data if s.get('status') == 'success']
        logging.info(f"Successfully scraped {len(successful_scrapes)} pages")
        
        if not successful_scrapes:
            return func.HttpResponse(
                json.dumps({"error": "Failed to scrape any content"}),
                mimetype="application/json",
                status_code=500
            )
        
        # Step 3: Extract architecture using GPT
        logging.info("Step 3: Extracting architecture with GPT...")
        extractor = ArchitectureExtractor()
        architecture = extractor.extract_architecture(
            scraped_content=successful_scrapes,
            topic=topic,
            diagram_type=diagram_type
        )
        
        # Step 4: Save to Cosmos DB
        logging.info("Step 4: Saving to Cosmos DB...")
        saved_doc = extractor.save_to_cosmos(
            topic=topic,
            diagram_type=diagram_type,
            architecture=architecture,
            scraped_sources=successful_scrapes
        )
        
        logging.info(f"[+] Architecture saved with ID: {saved_doc['id']}")
        
        # Return the complete document (remove Cosmos DB internal fields)
        response_doc = {k: v for k, v in saved_doc.items() if not k.startswith('_')}
        
        return func.HttpResponse(
            json.dumps(response_doc, indent=2),
            mimetype="application/json",
            status_code=200
        )
        
    except Exception as e:
        logging.error(f"Error: {str(e)}")
        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            mimetype="application/json",
            status_code=500
        )
# ============================================
# Function 2: Get Diagram by ID
# ============================================
@app.route(route="diagrams/{documentId}", methods=["GET"])
def get_diagram(req: func.HttpRequest) -> func.HttpResponse:
    """
    Get a specific diagram by document ID
    Route: /diagrams/{documentId}
    """
    logging.info('Get diagram request received')
    
    try:
        document_id = req.route_params.get('documentId')
        topic = req.params.get('topic')
        
        if not document_id or not topic:
            return func.HttpResponse(
                json.dumps({"error": "documentId and topic parameters are required"}),
                mimetype="application/json",
                status_code=400
            )
        
        extractor = ArchitectureExtractor()
        document = extractor.get_by_id(document_id, topic)
        
        if not document:
            return func.HttpResponse(
                json.dumps({"error": "Document not found"}),
                mimetype="application/json",
                status_code=404
            )
        
        return func.HttpResponse(
            json.dumps(document, indent=2),
            mimetype="application/json",
            status_code=200
        )
        
    except Exception as e:
        logging.error(f"Error: {str(e)}")
        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            mimetype="application/json",
            status_code=500
        )


# ============================================
# Function 3: List Diagrams by Topic
# ============================================
@app.route(route="diagrams", methods=["GET"])
def list_diagrams(req: func.HttpRequest) -> func.HttpResponse:
    """
    List all diagrams for a topic
    Query params: topic, diagramType (optional)
    """
    logging.info('List diagrams request received')
    
    try:
        topic = req.params.get('topic')
        diagram_type = req.params.get('diagramType')
        
        if not topic:
            return func.HttpResponse(
                json.dumps({"error": "topic parameter is required"}),
                mimetype="application/json",
                status_code=400
            )
        
        extractor = ArchitectureExtractor()
        diagrams = extractor.get_by_topic(topic, diagram_type)
        
        return func.HttpResponse(
            json.dumps({
                "topic": topic,
                "count": len(diagrams),
                "diagrams": diagrams
            }, indent=2),
            mimetype="application/json",
            status_code=200
        )
        
    except Exception as e:
        logging.error(f"Error: {str(e)}")
        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            mimetype="application/json",
            status_code=500
        )


# ============================================
# Function 4: Health Check
# ============================================
@app.route(route="health", methods=["GET"])
def health_check(req: func.HttpRequest) -> func.HttpResponse:
    """Health check endpoint"""
    return func.HttpResponse(
        json.dumps({
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat()
        }),
        mimetype="application/json",
        status_code=200
    )