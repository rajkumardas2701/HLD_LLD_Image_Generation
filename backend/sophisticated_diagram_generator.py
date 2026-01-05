# sophisticated_diagram_generator.py
from azure.cosmos import CosmosClient
from openai import AzureOpenAI
import os
import json
from dotenv import load_dotenv
import base64
from io import BytesIO
from PIL import Image
import requests

load_dotenv()

class SophisticatedDiagramGenerator:
    def __init__(self):
        self.cosmos_client = CosmosClient(
            os.getenv("COSMOS_ENDPOINT"),
            os.getenv("COSMOS_KEY")
        )
        self.container = self.cosmos_client.get_database_client("DiagramsDB").get_container_client("Architectures")
        
        self.openai_client = AzureOpenAI(
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT_DALLE"),
            api_key=os.getenv("AZURE_OPENAI_DALLE_KEY"),
            api_version="2024-04-01-preview"
        )
    
    def create_detailed_prompt(self, architecture_doc):
        """Convert architecture JSON to detailed DALL-E prompt"""
        
        arch = architecture_doc['architecture']
        topic = architecture_doc['topic']
        diagram_type = architecture_doc['diagramType']
        
        # Build sophisticated prompt
        prompt = f"""Create a professional, modern system architecture diagram for {topic} ({diagram_type}).

Style: Clean, minimalist design with pastel colors, rounded rectangles, and clear arrow connections. 
Use a white background with subtle shadows. Modern tech company style (like AWS, Azure, or ByteByteGo diagrams).

Components to include:
"""
        
        # Add components with visual descriptions
        for i, comp in enumerate(arch.get('components', [])[:12], 1):  # Limit to prevent token overflow
            color_hint = {
                'database': 'light blue cylinder shape',
                'cache': 'orange rounded rectangle',
                'service': 'green hexagon or rounded box',
                'gateway': 'purple diamond or shield shape',
                'queue': 'yellow queue/pipeline icon',
                'client': 'red/pink smartphone or laptop icon',
                'loadbalancer': 'purple cloud or distribution icon',
                'server': 'blue server rack icon'
            }.get(comp['type'], 'gray box')
            
            prompt += f"\n{i}. {comp['name']} - {color_hint} - labeled with '{comp['technology']}'"
        
        # Add relationships
        prompt += "\n\nConnections (show with arrows):\n"
        for rel in arch.get('relationships', [])[:10]:
            arrow_style = {
                'calls': 'solid arrow',
                'stores': 'dashed arrow to database',
                'retrieves': 'solid arrow from database',
                'publishes': 'arrow to queue',
                'subscribes': 'arrow from queue',
                'connects': 'bidirectional arrow'
            }.get(rel['type'], 'arrow')
            
            prompt += f"- {rel['from']} → {rel['to']} ({arrow_style}, label: '{rel['type']}')\n"
        
        # Add layout hints
        prompt += f"\nLayout: Arrange components in layers - clients on left, services in middle, databases on right. "
        prompt += "Show clear data flow from left to right. Add small icons for each component type. "
        prompt += "Include a legend showing component types. Professional, publication-ready quality."
        
        return prompt
    
    def generate_with_dalle(self, architecture_doc, output_path="diagrams/dalle_output.png"):
        """Generate diagram using DALL-E 3"""
        
        prompt = self.create_detailed_prompt(architecture_doc)
        
        print(f"\nGenerating diagram with DALL-E 3...")
        print(f"Prompt: {prompt[:200]}...\n")
        
        try:
            response = self.openai_client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size="1792x1024",  # Wide format for architecture diagrams
                quality="hd",
                n=1
            )
            
            # Download image
            image_url = response.data[0].url
            revised_prompt = response.data[0].revised_prompt
            
            print(f" DALL-E revised prompt: {revised_prompt[:150]}...")
            
            # Save image
            img_response = requests.get(image_url)
            img = Image.open(BytesIO(img_response.content))
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            img.save(output_path)
            
            print(f" Saved diagram to: {output_path}\n")
            return output_path
            
        except Exception as e:
            print(f"✗ Error generating with DALL-E: {e}")
            return None
    
    def generate_all_with_dalle(self):
        """Generate DALL-E diagrams for all architectures"""
        
        query = "SELECT c.id, c.topic FROM c"
        items = list(self.container.query_items(
            query=query,
            enable_cross_partition_query=True
        ))
        
        print(f"\n{'='*60}")
        print(f"Generating DALL-E diagrams for {len(items)} architectures")
        print(f"{'='*60}\n")
        
        results = []
        for item in items:
            doc = self.container.read_item(item=item['id'], partition_key=item['topic'])
            
            output_path = f"diagrams/dalle_{doc['topic'].replace(' ', '_')}_{doc['diagramType']}.png"
            diagram_path = self.generate_with_dalle(doc, output_path)
            
            if diagram_path:
                results.append(diagram_path)
        
        print(f"\n Generated {len(results)} DALL-E diagrams")
        return results


if __name__ == "__main__":
    generator = SophisticatedDiagramGenerator()
    
    # Generate sophisticated diagrams
    diagrams = generator.generate_all_with_dalle()
    
    print("\nGenerated diagrams:")
    for diagram in diagrams:
        print(f"  - {diagram}")