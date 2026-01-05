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
            print(f"Connected to Cosmos DB: {database_name}/{container_name}\n")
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
        
        # Check if we have minimal content
        has_limited_content = len(combined_content) < 1000
        
        # Truncate if too long (GPT-4 token limits)
        max_chars = 40000
        if len(combined_content) > max_chars:
            combined_content = combined_content[:max_chars] + "\n\n[Content truncated...]"
            
        if diagram_type == "LLD":
            if has_limited_content:
                prompt = f"""
You are an expert software architect designing a comprehensive Low-Level Design (LLD) for "{topic}".

Since scraped content is limited, use your expert knowledge to create a REALISTIC, PRODUCTION-GRADE LLD.

CRITICAL: You MUST follow the EXACT JSON structure specified below. Do NOT deviate from the schema.

Return a valid JSON object with this EXACT structure (all fields are REQUIRED):

{{
  "classes": [
    {{
      "name": "ClassName",
      "type": "class",
      "description": "Detailed description of what this class does in the {topic} system",
      "properties": [
        {{
          "name": "propertyName",
          "type": "string",
          "visibility": "private"
        }}
      ],
      "methods": [
        {{
          "name": "methodName",
          "returnType": "void",
          "parameters": ["param1: type", "param2: type"],
          "visibility": "public"
        }}
      ],
      "implements": [],
      "extends": null
    }}
  ],
  "relationships": [
    {{
      "from": "UserController",
      "to": "UserService",
      "type": "uses",
      "description": "Controller depends on service for business logic",
      "cardinality": "1:1"
    }}
  ],
  "database_schema": [
    {{
      "table": "users",
      "columns": [
        {{
          "name": "id",
          "type": "INT",
          "constraints": "PRIMARY KEY AUTO_INCREMENT"
        }},
        {{
          "name": "email",
          "type": "VARCHAR(255)",
          "constraints": "UNIQUE NOT NULL"
        }}
      ],
      "indexes": ["email", "created_at"]
    }}
  ],
  "api_endpoints": [
    {{
      "method": "POST",
      "path": "/api/users/register",
      "description": "Register a new user account",
      "requestBody": {{"email": "string", "password": "string"}},
      "responseBody": {{"userId": "int", "token": "string"}},
      "authentication": "none"
    }}
  ],
  "design_patterns": [
    {{
      "pattern": "Repository",
      "usage": "Abstracts database access layer for testability and maintainability",
      "classes": ["UserRepository", "ChatRepository"]
    }}
  ],
  "sequence_diagrams": [
    {{
      "flow_name": "User Registration Flow",
      "actors": ["User", "UserController", "UserService", "UserRepository", "Database"],
      "steps": [
        {{"actor": "User", "action": "POST /api/users/register", "target": "UserController"}},
        {{"actor": "UserController", "action": "validateInput()", "target": "UserController"}},
        {{"actor": "UserController", "action": "registerUser()", "target": "UserService"}},
        {{"actor": "UserService", "action": "hashPassword()", "target": "UserService"}},
        {{"actor": "UserService", "action": "saveUser()", "target": "UserRepository"}},
        {{"actor": "UserRepository", "action": "INSERT INTO users", "target": "Database"}},
        {{"actor": "Database", "action": "return userId", "target": "UserRepository"}},
        {{"actor": "UserRepository", "action": "return user", "target": "UserService"}},
        {{"actor": "UserService", "action": "generateToken()", "target": "UserService"}},
        {{"actor": "UserService", "action": "return token", "target": "UserController"}},
        {{"actor": "UserController", "action": "200 OK + token", "target": "User"}}
      ]
    }}
  ],
  "key_algorithms": ["End-to-End Encryption using Signal Protocol", "Message Ordering using Vector Clocks"],
  "error_handling": ["Retry with exponential backoff for failed deliveries", "Circuit breaker for external services"],
  "security_measures": ["AES-256 encryption", "OAuth 2.0 authentication", "Rate limiting"]
}}

SCHEMA VALIDATION RULES (STRICTLY ENFORCE):
1. "properties" must be array of objects with "name", "type", "visibility" fields - NOT array of strings
2. "methods" must be array of objects with "name", "returnType", "parameters", "visibility" - NOT array of strings
3. "relationships" MUST have "from", "to", "type", "description", "cardinality" - ALL fields required
4. "type" in relationships must be: "implements", "extends", "uses", "hasMany", "hasOne", "aggregates", or "composes"
5. "database_schema" columns must be array of objects, not strings
6. "api_endpoints" must have "method", "path", "description", "requestBody", "responseBody", "authentication"
7. Every class in relationships[] MUST exist in classes[]
8. "implements" and "extends" can be empty arrays or null, but must be present
9. Include 15-20 classes across all layers: Controllers, Services, Repositories, Models, DTOs, Utilities

LAYERS TO INCLUDE FOR {topic}:
- Controllers (4-5): UserController, ChatController, MediaController, etc.
- Services (4-5): UserService, ChatService, MediaService, etc.
- Repositories (4-5): UserRepository, ChatRepository, MediaRepository, etc.
- Models (3-4): User, Message, Chat, etc.
- Utilities (2-3): RedisCache, BlobStorage, MessageQueue, etc.

Available scraped content (limited):
{combined_content or "No content available - use your expertise"}

Design a complete, realistic LLD for {topic} following the EXACT schema above.
"""
                prompt = f"""
    You are an expert software architect designing a comprehensive Low-Level Design (LLD) for "{topic}".

    Since scraped content is limited, use your expert knowledge to create a REALISTIC, PRODUCTION-GRADE LLD with:

    REQUIREMENTS:
    1. Extract 10-20+ classes representing ALL layers of the system
    2. Include domain models, services, repositories, controllers, DTOs, utilities, interfaces
    3. Define realistic properties and methods for each class
    4. Create proper relationships (extends, implements, uses, hasMany, hasOne)
    5. Design complete database schema with all necessary tables
    6. List comprehensive API endpoints
    7. Include design patterns, algorithms, and security measures

    LAYERS TO INCLUDE:
    - **Controllers/Handlers**: Handle HTTP requests (e.g., UserController, VideoController, PaymentController)
    - **Services**: Business logic layer (e.g., AuthService, RecommendationService, PaymentService)
    - **Repositories**: Data access layer (e.g., UserRepository, VideoRepository, OrderRepository)
    - **Domain Models**: Core entities (e.g., User, Video, Subscription, Order, Payment)
    - **DTOs**: Data transfer objects (e.g., UserDTO, VideoMetadataDTO, PaymentRequestDTO)
    - **Interfaces**: Abstractions (e.g., IPaymentGateway, IVideoStorage, INotificationService)
    - **Utilities**: Helper classes (e.g., EncryptionUtil, ValidationUtil, CacheManager)
    - **Enums**: Constants (e.g., PaymentStatus, VideoQuality, SubscriptionType)

    Return a valid JSON object with this structure:
    {{
    "classes": [
        {{
        "name": "ClassName",
        "type": "class|interface|abstract|enum",
        "description": "What this class does in the {topic} system",
        "properties": [
            {{"name": "propertyName", "type": "string|int|boolean|ClassName", "visibility": "public|private|protected"}}
        ],
        "methods": [
            {{"name": "methodName", "returnType": "void|string|ClassName", "parameters": ["param1: type"], "visibility": "public|private|protected"}}
        ],
        "implements": ["InterfaceName"],
        "extends": "ParentClassName"
        }}
    ],
    "relationships": [
        {{
        "from": "ClassA (MUST exist in classes array)",
        "to": "ClassB (MUST exist in classes array)",
        "type": "implements|extends|uses|hasMany|hasOne|aggregates|composes",
        "description": "Why this relationship exists",
        "cardinality": "1:1|1:N|N:M"
        }}
    ],
    "database_schema": [
        {{
        "table": "name",
        "columns": [
            {{"name": "column_name", "type": "VARCHAR|INT|DATETIME|DECIMAL|TEXT", "constraints": "PRIMARY KEY|FOREIGN KEY|NOT NULL|UNIQUE"}}
        ],
        "indexes": ["column1", "column2"]
        }}
    ],
    "api_endpoints": [
        {{
        "method": "GET|POST|PUT|DELETE|PATCH",
        "path": "/api/resource/:id",
        "description": "What this endpoint does",
        "requestBody": {{"field": "type"}},
        "responseBody": {{"field": "type"}},
        "authentication": "required|optional|none"
        }}
    ],
    "design_patterns": [
        {{
        "pattern": "Singleton|Factory|Repository|Strategy|Observer|etc",
        "usage": "How and why it's used",
        "classes": ["Class1", "Class2"]
        }}
    ],
    "sequence_diagrams": [
        {{
        "flow_name": "Critical user flow",
        "actors": ["Actor1", "Actor2"],
        "steps": [
            {{"actor": "Actor1", "action": "action description", "target": "Actor2"}}
        ]
        }}
    ],
    "key_algorithms": ["Algorithm descriptions"],
    "error_handling": ["Error handling strategies"],
    "security_measures": ["Security implementations"]
    }}

    CRITICAL RULES:
    - Every class in relationships[] MUST exist in classes[]
    - Design for production scale (10M+ users if applicable)
    - Use industry-standard naming conventions
    - Include authentication, authorization, caching, logging classes
    - Create 3-5 sequence diagrams for key flows
    - Design comprehensive database schema (8-15+ tables)

    Available scraped content (limited):
    {combined_content or "No content available - use your expertise"}

    Design a complete, realistic LLD for {topic} based on industry best practices.
    """
            else:
                prompt = f"""
    You are an expert software architect analyzing the "{topic}" system. 

    You have access to technical articles below. Use them as a foundation, but ENHANCE with your expertise to create a comprehensive LLD.

    CRITICAL RULES:
    1. Start with information from the articles
    2. Supplement with industry-standard patterns and best practices
    3. Extract 10-20+ classes representing ALL layers (controllers, services, repositories, models, DTOs, utilities)
    4. VALIDATION: Every class in relationships[] MUST exist in classes[]
    5. Include complete database schema, API endpoints, design patterns
    6. Create realistic properties and methods for each class

    LAYERS TO INCLUDE:
    - Controllers, Services, Repositories, Domain Models, DTOs, Interfaces, Utilities, Enums

    Return a valid JSON object with this structure:
    {{
    "classes": [...],
    "relationships": [...],
    "database_schema": [...],
    "api_endpoints": [...],
    "design_patterns": [...],
    "sequence_diagrams": [...],
    "key_algorithms": [...],
    "error_handling": [...],
    "security_measures": [...]
    }}

    Technical Articles About {topic}:
    {combined_content}

    Create a comprehensive, production-ready LLD combining article insights with best practices.
    """
        else:
            # HLD prompt remains the same
            prompt = f"""
    You are an expert system architect. Based on the following technical articles about {topic}, 
    extract a comprehensive {diagram_type} (High-Level Design).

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
    {combined_content or "Limited content - use industry knowledge for " + topic}

    Focus on industry-standard patterns, best practices, and realistic implementations.
    Extract as many components and relationships as possible.
    """
        
        try:
            print(f"Sending {len(combined_content)} characters to GPT-4 for {diagram_type} extraction...")
            if has_limited_content:
                print("  [!] Limited scraped content - GPT will use its expertise")
            
            response = self.openai_client.chat.completions.create(
                model=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o-mini"),
                messages=[
                    {
                        "role": "system",
                        "content": f"You are a senior software architect with 15+ years of experience in {'Low-Level Design, implementation patterns, and production systems' if diagram_type == 'LLD' else 'High-Level System Design and distributed architecture'}. You create comprehensive, realistic designs based on industry best practices."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.6,  # Slightly higher for creative but realistic designs
                max_tokens=12000  # Maximum for comprehensive output
            )
            
            architecture = json.loads(response.choices[0].message.content)
            
            # Validation: Clean up relationships (OPTIONAL - don't crash if missing)
            if diagram_type == "LLD":
                classes = architecture.get('classes', [])
                relationships = architecture.get('relationships', [])
                
                # If no classes extracted, that's an error
                if not classes:
                    print("ERROR: GPT returned no classes! Response may be malformed.")
                    # Still continue - maybe other fields are valid
                
                # Build set of class names for validation
                class_names = set()
                for cls in classes:
                    if isinstance(cls, dict) and 'name' in cls:
                        class_names.add(cls['name'])
                
                print(f"Found {len(class_names)} valid class names")
                
                # Clean up relationships (optional - OK to have zero)
                if relationships:
                    valid_relationships = []
                    invalid_count = 0
                    
                    for rel in relationships:
                        # Skip if not a dict
                        if not isinstance(rel, dict):
                            invalid_count += 1
                            continue
                        
                        rel_from = rel.get('from')
                        rel_to = rel.get('to')
                        
                        # Skip if missing 'from' or 'to'
                        if not rel_from or not rel_to:
                            invalid_count += 1
                            continue
                        
                        # Skip if references non-existent classes
                        if rel_from not in class_names or rel_to not in class_names:
                            invalid_count += 1
                            continue
                        
                        # Valid relationship
                        valid_relationships.append(rel)
                    
                    if invalid_count > 0:
                        print(f"WARNING: Skipped {invalid_count} invalid relationships")
                    
                    # Update with cleaned relationships
                    architecture['relationships'] = valid_relationships
                    print(f"Kept {len(valid_relationships)} valid relationships")
                else:
                    print("NOTE: No relationships defined (this is OK for some LLDs)")
                    architecture['relationships'] = []
            
            # Logging for HLD vs LLD
            if diagram_type == "LLD":
                print(f"\n{'='*50}")
                print(f"Extracted {len(architecture.get('classes', []))} classes")
                print(f"Extracted {len(architecture.get('relationships', []))} relationships")
                print(f"Extracted {len(architecture.get('database_schema', []))} database tables")
                print(f"Extracted {len(architecture.get('api_endpoints', []))} API endpoints")
                print(f"Extracted {len(architecture.get('design_patterns', []))} design patterns")
                print(f"Extracted {len(architecture.get('sequence_diagrams', []))} sequence diagrams")
                print(f"{'='*50}\n")
            else:
                print(f"Extracted {len(architecture.get('components', []))} components")
                print(f"Extracted {len(architecture.get('relationships', []))} relationships")
                print(f"Extracted {len(architecture.get('data_flows', []))} data flows\n")
            
            return architecture
            
        except json.JSONDecodeError as e:
            print(f"\nERROR: Failed to parse GPT response as JSON")
            print(f"JSON Error: {e}")
            print(f"Response preview: {response.choices[0].message.content[:500]}...")
            raise Exception(f"GPT returned invalid JSON: {e}")
            
        except Exception as e:
            print(f"\nERROR in extract_architecture: {type(e).__name__}: {e}")
            import traceback
            print(traceback.format_exc())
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
            print(f" Saved to Cosmos DB")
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
        print(f" Loaded {len(successful)} successful scraped sources\n")
        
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
        
        print(f" Also saved locally to: {output_file}\n")
        
        return saved_doc

    def get_by_id(self, doc_id, topic):
        """Retrieve document by ID and partition key"""
        try:
            item = self.container.read_item(item=doc_id, partition_key=topic)
            print(f" Retrieved document: {doc_id}")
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
        
        print(f" Found {len(items)} diagram(s) for topic: {topic}")
        return items


if __name__ == "__main__":
    # Initialize extractor
    extractor = ArchitectureExtractor()
    
    # Process the scraped Messenger App content
    result = extractor.process_scraped_file(
        json_file_path="scraped_uber_app.json",
        topic="Domain Naming System",
        diagram_type="HLD"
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
            print(f" Successfully retrieved document from Cosmos DB")
        
        # List all diagrams for this topic
        print(f"\nAll diagrams for '{result['topic']}':")
        all_diagrams = extractor.get_by_topic(result['topic'])
        for diag in all_diagrams:
            print(f"  - {diag['id']} ({diag['diagramType']}) - {diag['timestamp']}")