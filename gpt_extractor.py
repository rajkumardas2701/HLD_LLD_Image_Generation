# gpt_extractor.py
import os
import json
import uuid
from datetime import datetime
from openai import AzureOpenAI
from azure.cosmos import CosmosClient, exceptions
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ArchitectureExtractor:
    def __init__(self):
        # Azure OpenAI setup
        self.openai_client = AzureOpenAI(
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_KEY"),
            api_version="2024-08-01-preview"
        )
        
        # Cosmos DB setup
        cosmos_endpoint = os.getenv("COSMOS_ENDPOINT")
        cosmos_key = os.getenv("COSMOS_KEY")
        
        print(f"Connecting to Cosmos DB: {cosmos_endpoint}")
        self.cosmos_client = CosmosClient(cosmos_endpoint, cosmos_key)
        
        # Database and container names
        database_name = "DiagramsDB"
        container_name = "Architectures"
        
        try:
            # Get database and container (they should already exist from az commands)
            self.database = self.cosmos_client.get_database_client(database_name)
            self.container = self.database.get_container_client(container_name)
            print(f"✓ Connected to Cosmos DB: {database_name}/{container_name}\n")
        except exceptions.CosmosHttpResponseError as e:
            print(f"Error connecting to Cosmos DB: {e}")
            raise

    def extract_architecture(self, scraped_content, topic, diagram_type="HLD"):
        """Send scraped content to GPT and extract architecture components"""
        
        # Combine all scraped content
        combined_content = "\n\n---\n\n".join([
            f"Source: {item['title']}\nURL: {item['url']}\n\n{item['content']}"
            for item in scraped_content if item.get('status') == 'success'
        ])
        
        # Truncate if too long (GPT-4 token limits)
        max_chars = 30000
        if len(combined_content) > max_chars:
            combined_content = combined_content[:max_chars] + "\n\n[Content truncated...]"
        
        prompt = f"""
You are an expert system architect. Based on the following technical articles about {topic}, 
extract a comprehensive {diagram_type} (High-Level Design or Low-Level Design).

Return ONLY a valid JSON object with this exact structure:
{{
  "components": [
    {{
      "name": "Component Name",
      "type": "service|database|queue|cache|loadbalancer|api|gateway|server|client",
      "description": "Brief description of what this component does",
      "technology": "Specific technology used (e.g., Redis, PostgreSQL, Kafka)"
    }}
  ],
  "relationships": [
    {{
      "from": "Component A",
      "to": "Component B",
      "type": "calls|stores|retrieves|publishes|subscribes|connects",
      "description": "Description of the interaction",
      "protocol": "HTTP|WebSocket|TCP|gRPC|REST|etc"
    }}
  ],
  "data_flows": [
    {{
      "flow_name": "User sends message",
      "steps": ["Step 1: User sends message", "Step 2: Server processes", "Step 3: Message delivered"]
    }}
  ],
  "key_features": ["Feature 1", "Feature 2", "Feature 3"],
  "scalability_considerations": ["Consideration 1", "Consideration 2"],
  "technologies": ["Technology 1", "Technology 2"]
}}

Technical Articles:
{combined_content}

Focus on industry-standard patterns, best practices, and realistic implementations.
Extract as many components and relationships as possible from the content.
"""
        
        try:
            print(f"Sending {len(combined_content)} characters to GPT-4...")
            
            response = self.openai_client.chat.completions.create(
                model=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o"),
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert system architect who extracts structured architecture information from technical articles."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.3,
                max_tokens=4000
            )
            
            architecture = json.loads(response.choices[0].message.content)
            
            print(f"✓ Extracted {len(architecture.get('components', []))} components")
            print(f"✓ Extracted {len(architecture.get('relationships', []))} relationships")
            print(f"✓ Extracted {len(architecture.get('data_flows', []))} data flows\n")
            
            return architecture
            
        except Exception as e:
            print(f"Error calling Azure OpenAI: {e}")
            raise

    def save_to_cosmos(self, topic, diagram_type, architecture, scraped_sources):
        """Save extracted architecture to Cosmos DB"""
        
        # Generate unique ID: topic + type + UUID
        unique_id = f"{topic.replace(' ', '_').lower()}_{diagram_type.lower()}_{str(uuid.uuid4())}"
        
        document = {
            "id": unique_id,
            "topic": topic,  # Partition key
            "diagramType": diagram_type,
            "architecture": architecture,
            "sources": [
                {"title": src.get("title", ""), "url": src.get("url", "")}
                for src in scraped_sources if src.get("status") == "success"
            ],
            "timestamp": datetime.utcnow().isoformat(),
            "createdAt": datetime.utcnow().isoformat(),
            "status": "extracted",
            "version": 1
        }
        
        try:
            created_item = self.container.create_item(body=document)
            print(f"✓ Saved to Cosmos DB")
            print(f"  Document ID: {created_item['id']}")
            print(f"  Topic (Partition Key): {created_item['topic']}")
            return created_item
        except exceptions.CosmosHttpResponseError as e:
            print(f"Error saving to Cosmos DB: {e}")
            raise

    def process_scraped_file(self, json_file_path, topic, diagram_type="HLD"):
        """Complete pipeline: Read JSON → Extract Architecture → Save to Cosmos DB"""
        
        print(f"\n{'='*60}")
        print(f"Processing: {topic} ({diagram_type})")
        print(f"{'='*60}\n")
        
        # Load scraped content
        print(f"Loading scraped content from: {json_file_path}")
        with open(json_file_path, 'r', encoding='utf-8') as f:
            scraped_content = json.load(f)
        
        successful = [item for item in scraped_content if item.get('status') == 'success']
        print(f"✓ Loaded {len(successful)} successful scraped sources\n")
        
        if not successful:
            print("❌ No successful scraped content found!")
            return None
        
        # Extract architecture using GPT
        architecture = self.extract_architecture(successful, topic, diagram_type)
        
        # Save to Cosmos DB
        saved_doc = self.save_to_cosmos(topic, diagram_type, architecture, successful)
        
        # Also save locally for reference
        output_file = f"architecture_{topic.replace(' ', '_').lower()}_{diagram_type.lower()}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(saved_doc, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Also saved locally to: {output_file}\n")
        
        return saved_doc

    def get_by_id(self, doc_id, topic):
        """Retrieve document by ID and partition key"""
        try:
            item = self.container.read_item(item=doc_id, partition_key=topic)
            print(f"✓ Retrieved document: {doc_id}")
            return item
        except exceptions.CosmosResourceNotFoundError:
            print(f"✗ Document not found: {doc_id}")
            return None
    
    def get_by_topic(self, topic, diagram_type=None):
        """Get all diagrams for a topic"""
        if diagram_type:
            query = "SELECT * FROM c WHERE c.topic = @topic AND c.diagramType = @type ORDER BY c.timestamp DESC"
            params = [
                {"name": "@topic", "value": topic},
                {"name": "@type", "value": diagram_type}
            ]
        else:
            query = "SELECT * FROM c WHERE c.topic = @topic ORDER BY c.timestamp DESC"
            params = [{"name": "@topic", "value": topic}]
        
        items = list(self.container.query_items(
            query=query,
            parameters=params,
            partition_key=topic
        ))
        
        print(f"✓ Found {len(items)} diagram(s) for topic: {topic}")
        return items


if __name__ == "__main__":
    # Initialize extractor
    extractor = ArchitectureExtractor()
    
    # Process the scraped Messenger App content
    result = extractor.process_scraped_file(
        json_file_path="scraped_uber_app.json",
        topic="Uber App",
        diagram_type="LLD"
    )
    
    if result:
        print(f"\n{'='*60}")
        print("EXTRACTED ARCHITECTURE SUMMARY")
        print(f"{'='*60}")
        print(f"Document ID: {result['id']}")
        print(f"Topic: {result['topic']}")
        print(f"Type: {result['diagramType']}")
        print(f"Timestamp: {result['timestamp']}")
        print(f"\nComponents: {len(result['architecture']['components'])}")
        print(f"Relationships: {len(result['architecture']['relationships'])}")
        print(f"Data Flows: {len(result['architecture'].get('data_flows', []))}")
        print(f"\nSample Components:")
        for comp in result['architecture']['components'][:5]:
            print(f"  - {comp['name']} ({comp['type']})")
            print(f"    {comp['description']}")
        
        print(f"\nSample Relationships:")
        for rel in result['architecture']['relationships'][:3]:
            print(f"  - {rel['from']} → {rel['to']} ({rel['type']})")
        
        print(f"\n{'='*60}\n")
        
        # Test retrieval
        print("Testing document retrieval...")
        retrieved = extractor.get_by_id(result['id'], result['topic'])
        if retrieved:
            print(f"✓ Successfully retrieved document from Cosmos DB")
        
        # List all diagrams for this topic
        print(f"\nAll diagrams for '{result['topic']}':")
        all_diagrams = extractor.get_by_topic(result['topic'])
        for diag in all_diagrams:
            print(f"  - {diag['id']} ({diag['diagramType']}) - {diag['timestamp']}")