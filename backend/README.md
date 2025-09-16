# AI-Powered Skill Gap Analyst - Backend

🚀 **FastAPI backend with LangGraph multi-agent AI system for comprehensive skill gap analysis**

## 🎯 What it Does

**Core Capabilities:**
- **CV Analysis**: AI-powered parsing and skill extraction from PDF/DOCX/TXT files
- **Gap Analysis**: Intelligent comparison between current skills and target job requirements  
- **Market Intelligence**: Real-time job market data via JSearch API integration
- **Learning Recommendations**: Personalized learning paths with actionable resources
- **Multi-Agent Orchestration**: LangGraph workflow coordination with specialized AI agents

**Key Features:**
- 🤖 **OpenAI GPT-4** integration for advanced skill analysis
- 📊 **JSearch API** for live job market data from 20+ job boards  
- 🔄 **LangGraph** multi-agent workflow orchestration
- 📈 **Real-time insights** with intelligent caching (2-hour TTL)
- 📋 **RESTful API** with comprehensive Swagger documentation
- 🎯 **Smart recommendations** with priority scoring and timelines

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.8+
- OpenAI API key
- JSearch API key (optional - has fallback mock data)

### Quick Start

```bash
# 1. Clone and navigate
cd backend

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.template .env
# Edit .env with your API keys

# 4. Start server
python main.py
```

### Environment Configuration

**Required:**
```env
OPENAI_API_KEY=your_openai_api_key_here
```

**Optional (recommended):**
```env
JSEARCH_API_KEY=your_jsearch_api_key_here
SECRET_KEY=your_secret_key_here
LOG_LEVEL=INFO
```

### Server Access
- **API Server**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs  
- **Health Check**: http://localhost:8000/api/v1/health/

## 🏗️ Architecture

### Multi-Agent System (LangGraph)
```
CV Upload → Skill Analysis → Market Intelligence → Gap Analysis → Recommendations
    ↓            ↓               ↓                ↓              ↓
CV Parser → LLM Analyzer → JSearch API → Gap Calculator → Report Generator
```

### Key Services
- **`cv_parser.py`**: Document processing and text extraction
- **`llm_skill_analyzer.py`**: OpenAI GPT-4 skill identification  
- **`jsearch_job_scraper.py`**: Real-time job market data
- **`enhanced_market_intelligence.py`**: Market analysis and insights
- **`langgraph_workflow.py`**: Multi-agent orchestration
- **`orchestrator.py`**: High-level workflow coordination

### API Capabilities
- **File Processing**: PDF, DOCX, TXT support with AI enhancement
- **Skill Extraction**: GPT-4 powered skill identification and categorization
- **Market Analysis**: Live job data from Indeed, LinkedIn, Dice, etc.
- **Gap Calculation**: Intelligent skill gap assessment with priority scoring
- **Learning Paths**: Personalized recommendations with timelines and resources

## 📊 Usage Limits & Performance

### JSearch API Limits
- **Free Tier**: 250 requests/month
- **Intelligent Caching**: 2-hour TTL to minimize API usage
- **Usage Tracking**: Automatic monitoring with warnings
- **Fallback**: Mock data when API limits reached

### Performance Metrics  
- **CV Analysis**: ~3-5 seconds (OpenAI processing)
- **Gap Analysis**: ~2-3 seconds (with cached market data)
- **Market Intelligence**: ~1-2 seconds (with caching)
- **Concurrent Requests**: Async FastAPI with high throughput

## 🧪 Testing

See **[TESTING_GUIDE.md](TESTING_GUIDE.md)** for comprehensive endpoint testing instructions.

**Quick Test:**
```bash
# Health check
curl http://localhost:8000/api/v1/health/

# Swagger UI
open http://localhost:8000/docs
```

## 📁 Project Structure

```
backend/
├── main.py                 # FastAPI entry point
├── requirements.txt        # Dependencies
├── .env.template          # Environment template
├── TESTING_GUIDE.md       # Comprehensive testing guide
└── app/
    ├── api/routes/        # API endpoints
    │   ├── cv_routes.py       # CV upload & analysis
    │   ├── gap_routes.py      # Gap analysis endpoints  
    │   ├── market_routes.py   # Market intelligence
    │   ├── fulltest_routes.py # End-to-end testing
    │   └── health.py          # Health checks
    ├── core/config.py     # Configuration
    ├── models/schemas.py  # Pydantic models
    └── services/          # Business logic
        ├── cv_parser.py           # Document processing
        ├── llm_skill_analyzer.py  # GPT-4 integration
        ├── jsearch_job_scraper.py # JSearch API
        ├── enhanced_market_intelligence.py # Market analysis
        ├── langgraph_workflow.py  # Multi-agent orchestration
        └── orchestrator.py        # Workflow coordination
```

## 🚀 Production Ready

- ✅ **Async FastAPI** for high performance
- ✅ **Comprehensive error handling** with graceful fallbacks  
- ✅ **API usage monitoring** with automatic limits
- ✅ **Structured logging** for debugging and monitoring
- ✅ **Health checks** for service monitoring
- ✅ **Schema validation** with Pydantic models
- ✅ **Swagger documentation** for easy integration
