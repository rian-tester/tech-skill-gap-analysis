# AI-Powered Skill Gap Analyst - Backend

🚀 **FastAPI backend with LangGraph multi-agent AI system for comprehensive skill gap analysis and career development recommendations**

## 🎯 Overview

This backend provides a sophisticated AI-driven API for analyzing CVs, identifying skill gaps, and generating actionable career development insights through a multi-agent workflow system.

### Core Capabilities
- **🔍 CV Analysis**: AI-powered parsing and skill extraction from PDF/TXT files
- **📊 Gap Analysis**: Intelligent comparison between current skills and target job requirements  
- **📈 Market Intelligence**: Real-time job market data and salary insights
- **🎓 Learning Recommendations**: Personalized learning paths with curated resources
- **🤖 Multi-Agent Orchestration**: LangGraph workflow with specialized AI agents
- **📋 Comprehensive API**: RESTful endpoints with full Swagger documentation

## 🏗️ Architecture

### Multi-Agent System
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   CV Parser     │───▶│ Skill Analyzer  │───▶│Market Intel     │───▶│Report Generator │
│   Agent         │    │   Agent         │    │   Agent         │    │   Agent         │
└─────────────────┘    └─────────────────┘    └─────────────────┘    └─────────────────┘
        │                       │                       │                       │
        ▼                       ▼                       ▼                       ▼
  Extract skills         Analyze gaps           Gather market data      Generate reports
  & experience          & strengths            & salary trends         & recommendations
```

### Project Structure
```
backend/
├── main.py                    # FastAPI application entry point
├── requirements.txt           # Python dependencies
├── app/
│   ├── api/routes/           # API endpoint handlers
│   │   ├── analysis_main.py  # Main analysis orchestration
│   │   ├── cv_routes.py      # CV upload and parsing
│   │   ├── gap_routes.py     # Gap analysis endpoints
│   │   ├── market_routes.py  # Market intelligence
│   │   └── health.py         # Health check endpoints
│   ├── core/
│   │   └── config.py         # Application configuration
│   ├── models/
│   │   └── schemas.py        # Pydantic data models
│   └── services/             # Business logic and AI agents
│       ├── agent_manager.py  # Agent coordination
│       ├── cv_parser.py      # CV parsing and extraction
│       ├── skill_analyzer.py # Skill gap analysis
│       ├── langgraph_workflow.py # LangGraph integration
│       ├── market_intelligence.py # Market data collection
│       ├── orchestrator.py   # Main workflow orchestration
│       └── report_generator.py # Report compilation
└── storage/                  # File storage directory
```

## 🚀 Quick Start

### Prerequisites
- **Python 3.8+**
- **OpenAI API key** (required)
- **JSearch API key** (optional - has fallback data)

### Installation

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   # Create .env file with your API keys
   OPENAI_API_KEY=your_openai_api_key_here
   JSEARCH_API_KEY=your_jsearch_api_key_here  # Optional
   ```

5. **Start the server**
   ```bash
   # Development mode
   uvicorn main:app --reload
   
   # Or using Python directly
   python main.py
   ```

6. **Verify installation**
   - API: http://localhost:8000
   - Health check: http://localhost:8000/api/v1/health/
   - Documentation: http://localhost:8000/docs

## 📡 API Endpoints

### Core Analysis Workflow
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/analysis/cv/upload` | Upload and parse CV file |
| `GET` | `/api/v1/analysis/cv/{cv_id}` | Retrieve CV analysis results |
| `POST` | `/api/v1/analysis/gap-analysis` | Perform skill gap analysis |
| `GET` | `/api/v1/analysis/gap-analysis/{analysis_id}` | Get gap analysis results |
| `POST` | `/api/v1/analysis/market-intelligence` | Generate market intelligence |

### Utility Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/health/` | Health check and system status |
| `GET` | `/` | Root endpoint with API information |

### Example Workflow
```python
# 1. Upload CV
response = requests.post(
    "http://localhost:8000/api/v1/analysis/cv/upload",
    files={"file": open("cv.pdf", "rb")},
    data={"target_role": "Software Engineer"}
)
cv_id = response.json()["cv_id"]

# 2. Perform Gap Analysis
gap_response = requests.post(
    "http://localhost:8000/api/v1/analysis/gap-analysis",
    json={
        "cv_id": cv_id,
        "target_role": "Software Engineer",
        "experience_years": 3,
        "location": "San Francisco"
    }
)
analysis_id = gap_response.json()["analysis_id"]

# 3. Get Market Intelligence
market_response = requests.post(
    "http://localhost:8000/api/v1/analysis/market-intelligence",
    json={"analysis_id": analysis_id}
)
```

## 🤖 AI Agents Detailed

### 1. CV Parser Agent (`cv_parser.py`)
- **Input**: PDF/TXT CV files
- **Processing**: 
  - Text extraction and cleaning
  - Personal information identification
  - Skills and experience parsing
  - Data normalization
- **Output**: Structured CV data with extracted skills

### 2. Skill Analyzer Agent (`skill_analyzer.py`)
- **Input**: Parsed CV data + target role
- **Processing**:
  - Skill requirement mapping
  - Gap identification and prioritization
  - Strength assessment
  - Timeline estimation
- **Output**: Comprehensive gap analysis with priorities

### 3. Market Intelligence Agent (`market_intelligence.py`)
- **Input**: Skills and location data
- **Processing**:
  - Job market data collection
  - Salary trend analysis
  - Geographic demand mapping
  - Industry insights
- **Output**: Market data with salary ranges and demand metrics

### 4. Report Generator Agent (`report_generator.py`)
- **Input**: All previous agent outputs
- **Processing**:
  - Data synthesis and correlation
  - Learning recommendation generation
  - Report compilation
  - Actionable insights creation
- **Output**: Complete analysis report with recommendations

## ⚙️ Configuration

### Environment Variables
```env
# Required
OPENAI_API_KEY=your_openai_api_key

# Optional (with fallbacks)
JSEARCH_API_KEY=your_jsearch_key
DEBUG=True
LOG_LEVEL=INFO
STORAGE_PATH=./storage
```

### Dependencies
Key Python packages:
- **FastAPI** - Modern web framework
- **LangGraph** - Multi-agent workflow orchestration
- **OpenAI** - AI model integration
- **Pydantic** - Data validation
- **Uvicorn** - ASGI server
- **PyPDF2** - PDF processing

## 🧪 Testing

### Manual Testing
```bash
# Health check
curl http://localhost:8000/api/v1/health/

# Upload CV
curl -X POST "http://localhost:8000/api/v1/analysis/cv/upload" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@sample_cv.pdf" \
     -F "target_role=Software Engineer"
```

### API Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🚀 Production Deployment

### Docker (Recommended)
```bash
# Build image
docker build -t gap-analysis-backend .

# Run container
docker run -p 8000:8000 -e OPENAI_API_KEY=your_key gap-analysis-backend
```

### Manual Deployment
```bash
# Install production dependencies
pip install gunicorn

# Run with Gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

### Environment Setup
- Set `DEBUG=False` for production
- Configure proper logging
- Set up SSL certificates
- Configure CORS for frontend domains

## 🛠️ Development

### Adding New Agents
1. Create agent file in `app/services/`
2. Implement agent logic with proper input/output schemas
3. Register agent in `agent_manager.py`
4. Update LangGraph workflow in `langgraph_workflow.py`

### Adding New Endpoints
1. Create route handler in `app/api/routes/`
2. Define Pydantic schemas in `app/models/schemas.py`
3. Register routes in `main.py`

## 📊 Performance & Monitoring

### Key Metrics
- **CV Processing Time**: ~5-15 seconds
- **Gap Analysis**: ~10-20 seconds  
- **Market Intelligence**: ~15-30 seconds
- **Total Workflow**: ~30-60 seconds

### Monitoring
- Health check endpoint for uptime monitoring
- Structured logging for debugging
- Performance metrics in API responses

## 🆘 Troubleshooting

### Common Issues
1. **OpenAI API errors**: Check API key and rate limits
2. **File upload failures**: Verify file format and size limits
3. **Timeout errors**: Check network connectivity and API availability

### Debug Mode
```bash
# Enable debug logging
export DEBUG=True
export LOG_LEVEL=DEBUG
uvicorn main:app --reload --log-level debug
```

## 📄 License

MIT License - see LICENSE file for details

---

**Last Updated**: September 18, 2025
**API Version**: v1.0.0
**Python Version**: 3.8+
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
