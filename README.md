# 🏗️ AI-Powered Architecture Diagram Generator

> **Automatically generate High-Level Design (HLD) and Low-Level Design (LLD) diagrams from any topic using AI and web scraping**

[![Live Demo](https://img.shields.io/badge/demo-live-brightgreen)](https://hld-lld-architecture-generation.azurewebsites.net/)
[![Next.js](https://img.shields.io/badge/Next.js-16.1-black)](https://nextjs.org/)
[![Azure Functions](https://img.shields.io/badge/Azure-Functions-blue)](https://azure.microsoft.com/en-us/products/functions)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.x-blue)](https://www.typescriptlang.org/)
[![Python](https://img.shields.io/badge/Python-3.11-yellow)](https://www.python.org/)

## 🌟 Live Demo

**Try it now:** [https://hld-lld-architecture-generation.azurewebsites.net/](https://hld-lld-architecture-generation.azurewebsites.net/)

## ✨ Features

### 🎨 High-Level Design (HLD)
- **Interactive Component Diagrams** - Visualize system components and their relationships
- **Data Flow Visualization** - Step-by-step data flow with playback controls
- **Technology Stack Detection** - Automatically identify technologies used
- **Scalability Patterns** - Discover architectural patterns and best practices
- **Real-time Web Scraping** - Gather insights from top architecture resources
- **Hover Tooltips** - Interactive component and edge details

### 🔧 Low-Level Design (LLD)
- **Class Diagrams** - Complete UML class diagrams with properties, methods, and relationships
- **Database Schema** - Visual table structures with columns, types, and constraints
- **API Endpoints** - REST API documentation with request/response bodies
- **Sequence Diagrams** - Step-by-step interaction flows
- **Design Patterns** - Identify patterns like Factory, Repository, Observer, Strategy
- **Source Attribution** - Track all scraped sources

### 🚀 Key Capabilities
- **AI-Powered Extraction** - Uses Azure OpenAI GPT-4 for intelligent architecture analysis
- **Multi-Source Aggregation** - Scrapes and analyzes content from DuckDuckGo and Google Search
- **Parallel Processing** - 5x faster scraping with ThreadPoolExecutor (15s vs 50s)
- **Anti-Detection** - Playwright browser automation to bypass anti-bot measures
- **Cosmos DB Caching** - Store and retrieve generated diagrams for faster access
- **Interactive Visualization** - ReactFlow-powered interactive diagrams with zoom and pan

## 🏗️ Architecture

```
┌─────────────────────────────┐
│   Next.js Frontend          │
│  (React + TypeScript)       │
│  - ReactFlow Diagrams       │
│  - Multi-Tab Interface      │
└──────────┬──────────────────┘
           │ HTTP/REST
           ▼
┌─────────────────────────────┐
│  Azure Functions (Python)   │
│  - Search Integration       │
│  - Parallel Web Scraping    │
│  - GPT-4 Orchestration      │
└──────────┬──────────────────┘
           │
    ┌──────┴──────────┐
    ▼                 ▼
┌──────────┐    ┌──────────────┐
│  GPT-4   │    │  Cosmos DB   │
│  (Azure  │    │  (NoSQL)     │
│  OpenAI) │    │  - Caching   │
└──────────┘    └──────────────┘
```

## 🛠️ Tech Stack

### Frontend
- **Framework:** Next.js 16.1 (App Router)
- **Language:** TypeScript
- **UI:** React 19, Tailwind CSS 4
- **Diagrams:** ReactFlow 11.11
- **Deployment:** Azure App Service (Linux)

### Backend
- **Runtime:** Azure Functions (Python 3.11)
- **AI:** Azure OpenAI GPT-4
- **Database:** Azure Cosmos DB (NoSQL)
- **Web Scraping:** Playwright, BeautifulSoup4, Requests
- **Search:** DuckDuckGo API, Google Custom Search API
- **Concurrency:** ThreadPoolExecutor (5 workers)

## 📦 Installation

### Prerequisites
- Node.js 20+
- Python 3.11+
- Azure subscription (for deployment)
- Azure OpenAI API key
- Google Custom Search API key (optional)

### Clone Repository
```bash
git clone https://github.com/yourusername/HLDLLDImageGIFGeneration.git
cd HLDLLDImageGIFGeneration
```

### Frontend Setup
```bash
cd hld-lld-image-generator
npm install
npm run dev
```

Visit [http://localhost:3000](http://localhost:3000)

### Backend Setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Start Azure Functions locally
func start
```

### Environment Variables

Create `.env` in the project root:

```env
# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://your-endpoint.openai.azure.com/
AZURE_OPENAI_KEY=your-api-key
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o-mini
AZURE_OPENAI_API_VERSION=2024-08-01-preview

# Azure Cosmos DB
COSMOS_ENDPOINT=https://your-cosmos.documents.azure.com:443/
COSMOS_KEY=your-cosmos-key

# Google Search (Optional)
GOOGLE_API_KEY=your-google-api-key
GOOGLE_CX=your-custom-search-engine-id

# Frontend
AZURE_FUNCTION_URL=http://localhost:7071
AZURE_FUNCTION_KEY=your-function-key-here
```

## 🚀 Usage

1. **Enter a Topic** - e.g., "Netflix", "Payment Gateway", "Uber", "Vending Machine"
2. **Select Diagram Type** - Choose HLD (High-Level Design) or LLD (Low-Level Design)
3. **Generate** - AI automatically:
   - Searches relevant architecture articles
   - Scrapes content from top sources (GeeksforGeeks, Medium, ByteByteGo)
   - Extracts architecture components using GPT-4
   - Renders interactive diagrams
4. **Explore Tabs:**
   - **Classes** - Interactive class diagram with relationships
   - **Database** - Schema with tables, columns, constraints
   - **API** - REST endpoints with request/response bodies
   - **Sequences** - Step-by-step execution flows
   - **Patterns** - Design patterns used
   - **Sources** - All scraped sources with links
5. **Interact** - Hover over components for details, zoom, pan, play data flows

## 📊 Example Outputs

### HLD: Netflix Streaming Platform
- **Components:** CDN, Video Encoder, Recommendation Engine, User Service, Subscription Service
- **Technologies:** AWS, Kafka, Cassandra, Redis, Node.js
- **Patterns:** Microservices, Event-Driven, CQRS, Circuit Breaker
- **Data Flows:** User Login, Video Streaming, Content Recommendation

### LLD: Uber Ride-Hailing System
- **20 Classes:** RideController, MatchingService, UserRepository, LocationService, DriverDTO
- **4 Database Tables:** rides, users, drivers, locations
- **5 API Endpoints:** POST /api/rides/request, GET /api/rides/{id}
- **Design Patterns:** Repository, Factory, Observer, Strategy
- **Sequence Diagrams:** Ride Request Flow, Driver Matching Flow

### LLD: Vending Machine
- **15 Classes:** VendingMachine, Product, Inventory, PaymentProcessor, ChangeDispenser
- **Relationships:** State Pattern implementation, Strategy for payment
- **Database:** products, transactions, inventory_tracking

## 🎯 Key Features in Detail

### Intelligent Web Scraping
- **Parallel Processing:** 5 concurrent workers for 70% faster scraping (50s → 15s)
- **Anti-Bot Measures:** Playwright headless browser with realistic headers and user agents
- **Fallback Strategy:** DuckDuckGo → Google Search → Graceful degradation
- **Error Handling:** Continues with partial results, never fails completely
- **Site-Specific Logic:** Special handling for Medium.com, GeeksforGeeks

### GPT-4 Architecture Extraction
- **Context-Aware:** Analyzes up to 40,000 characters of scraped content
- **Structured Output:** JSON schema validation for consistent results
- **Format Flexibility:** Handles both object and array response formats
- **Relationship Mapping:** Automatic detection of class relationships (implements, extends, uses, hasMany, hasOne)
- **Validation:** Filters invalid relationships, ensures data integrity
- **Smart Defaults:** Falls back to AI knowledge when scraping fails

### Interactive Visualization
- **ReactFlow Integration:** Pan, zoom, drag nodes
- **Color-Coded Components:**
  - Controllers: Blue
  - Services: Green
  - Repositories: Purple
  - Domain Models: Yellow
  - DTOs: Pink
  - Utilities: Gray
- **UML Notation:** Standard visibility modifiers (+, -, #)
- **Responsive Design:** Works on desktop and tablet
- **Hover Tooltips:** Detailed information on mouse hover
- **Animated Edges:** Visual feedback for relationships

## 🎨 UI/UX Features

### HLD Viewer
- Interactive component canvas with drag-and-drop
- Data flow playback with step-by-step navigation
- Play/Pause/Reset controls
- Progress bar for current step
- Hover tooltips for components and edges
- Collapsible information panel

### LLD Viewer
- Multi-tab interface (Classes, Database, API, Sequences, Patterns, Sources)
- UML class diagram with properties, methods, and relationships
- Database schema tables with syntax highlighting
- API endpoint cards with HTTP method badges
- Sequence diagram with numbered steps
- Design pattern explanations with class associations
- Source attribution with clickable links

## 📈 Future Enhancements

- [ ] Export diagrams as PNG/SVG/PDF
- [ ] Real-time collaboration
- [ ] Version history and comparison
- [ ] Custom diagram editing
- [ ] Support for AWS/GCP architectures
- [ ] Sequence diagram visualization (graphical)
- [ ] API rate limiting dashboard
- [ ] Dark mode support
- [ ] Diagram templates
- [ ] Community-shared diagrams

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Guidelines
- Follow TypeScript/Python best practices
- Add tests for new features
- Update documentation
- Keep commits atomic and meaningful

## 🐛 Known Issues

- Medium.com articles may return 403 errors (automatically falls back to Playwright)
- Initial diagram generation takes 30-60 seconds (normal for AI processing)
- Some complex class diagrams may need manual layout adjustment
- Sequence diagrams currently show text format (graphical view coming soon)

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Azure OpenAI** for GPT-4 API access
- **ReactFlow** for excellent diagram visualization library
- **DuckDuckGo** for search API
- **Playwright** for browser automation
- **Medium.com**, **GeeksforGeeks**, **ByteByteGo** for architecture content
- Open source community for inspiration

## 📧 Contact

**Demo:** [https://hld-lld-architecture-generation.azurewebsites.net/](https://hld-lld-architecture-generation.azurewebsites.net/)  
**Issues:** [Issues](https://github.com/rajkumardas2701/HLD_LLD_Image_Generation/issues)  
**LinkedIn:** [Rajkumar Das](https://www.linkedin.com/in/dasrajkumar27/)

## 📸 Screenshots

### HLD Example - Netflix Architecture
![HLD Screenshot](screenshots/facebook-hld.png)

### LLD Example - Uber Class Diagram
![LLD Screenshot](screenshots/facebook-lld.png)

### Database Schema View
![Database Screenshot](screenshots/lld-database-schema.png)

### API Endpoints View
![API Screenshot](screenshots/lld-api-endpoints.png)

---

⭐ **Star this repo if you find it helpful!** ⭐

**Built with ❤️ using Azure, Next.js, and GPT-4**
