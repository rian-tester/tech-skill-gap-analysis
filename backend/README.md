# AI-Powered Skill Gap Analyst - Backend

FastAPI backend with LangGraph multi-agent AI system for CV analysis and skill gap assessment powered by OpenAI GPT-4 and JSearch API.

## What it does

- Parses CVs (PDF, DOCX, TXT) and extracts skills, experience, education using AI
- Uses LangGraph workflow orchestration with specialized AI agents
- Fetches real-time job market data via JSearch API from multiple job boards
- Provides comprehensive REST API for frontend integration
- Generates detailed reports with career recommendations in multiple formats

## Features

### CV Analysis Pipeline
- Advanced document parsing with python-docx, PyPDF2, pdfplumber
- LangGraph-coordinated multi-agent workflow processing
- OpenAI GPT-4 powered skill extraction and categorization
- Experience duration calculation with AI text analysis
- Confidence scoring and skill proficiency assessment

### Real-Time Market Intelligence  
- JSearch API integration for live job market data from Indeed, LinkedIn, Dice, etc.
- API usage tracking with 250 requests/month monitoring
- 2-hour intelligent caching to minimize API consumption
- Salary analysis based on real market data
- Skill demand assessment with location-specific insights
- Industry trend analysis and growth projections

### Advanced Report Generation
- JSON format for structured API responses
- HTML reports with professional styling and interactive elements
- PDF generation for formal documents and presentations
- Personalized career recommendations with priority scoring
- Market gap analysis with actionable learning paths

## Setup

### Requirements
- Python 3.8+
- OpenAI API key

### Installation

```bash
cd backend
pip install -r requirements.txt
```

### Environment Configuration

Copy `.env.template` to `.env` and set required variables:

```env
OPENAI_API_KEY=your_openai_api_key_here
JSEARCH_API_KEY=your_jsearch_api_key_here
```

Optional settings (defaults work fine):
```env
SECRET_KEY=your_secret_key_here
LOG_LEVEL=INFO
ALLOWED_ORIGINS=http://localhost:3000
MAX_FILE_SIZE=10485760
ALLOWED_FILE_TYPES=.pdf,.docx,.doc,.txt
```

### API Usage Guidelines

**JSearch API Limits:**
- Free tier: 250 requests/month
- Usage tracking automatically monitors consumption
- 2-hour caching reduces API calls
- System warns when approaching limits

### Run

```bash
python main.py
```

Server starts on http://localhost:8000

API documentation: http://localhost:8000/docs

## API Endpoints

### CV Analysis
```
POST /api/v1/cv/upload
- Upload CV file
- Returns analysis_id for tracking

POST /api/v1/cv/analyze
- Start full analysis workflow
- Returns extracted skills, experience, recommendations
```

### Gap Analysis
```
POST /api/v1/gap/analyze
- Compare CV skills against job requirements
- Requires analysis_id from CV upload
- Returns skill gaps and learning recommendations
```

### Reports
```
POST /api/v1/reports/generate
- Generate reports in various formats
- Supports JSON, HTML, PDF output
```

### Health Check
```
GET /api/v1/health/
- Check service status
```

## Architecture

### LangGraph Multi-Agent System
- **CV Parser Agent**: Advanced document processing and structured data extraction
- **Skill Analyzer Agent**: OpenAI GPT-4 powered skill identification and categorization
- **Market Intelligence Agent**: Real-time job market analysis via JSearch API
- **Report Generator Agent**: Comprehensive synthesis and multi-format document generation

### Key Services
- `cv_parser.py`: Advanced document parsing and text extraction
- `llm_skill_analyzer.py`: OpenAI GPT-4 integration for intelligent skill analysis
- `jsearch_job_scraper.py`: JSearch API integration with usage tracking and caching
- `enhanced_market_intelligence.py`: Real-time market data processing and analysis
- `report_generator.py`: Multi-format report generation with professional templates
- `langgraph_workflow.py`: LangGraph workflow orchestration and state management
- `orchestrator.py`: High-level coordination between all agents and services

### Data Flow
1. File upload → CV parsing → text extraction with AI enhancement
2. Text → LangGraph workflow → GPT-4 analysis → structured skill data
3. Skills → JSearch API → real-time market analysis → demand insights
4. All data → report generation → formatted output with recommendations

## Technology Stack

### Core Components
- **JSearch API Integration**: Real-time job market data from 20+ job boards
  - API usage tracking with 250/month limit monitoring
  - Intelligent 2-hour caching to minimize API consumption
  - Automatic retry and error handling
- **LangGraph Orchestration**: Complex multi-agent workflow management
- **OpenAI GPT-4**: Advanced language understanding and skill analysis
- **FAISS Vector Store**: Efficient semantic search and caching
- **Async Processing**: High-performance concurrent request handling

### Data Sources
- Job market data from Indeed, LinkedIn, Dice, ZipRecruiter, and 15+ other platforms
- Real-time salary information and trend analysis
- Location-specific market insights and skill demand
- Industry growth projections and career pathway recommendations

### Storage & Caching
- File-based storage for CV analysis results in `storage/` directory
- JSON format for structured data persistence
- Intelligent caching strategy with 2-hour TTL for market data
- API usage tracking with monthly reset counters

### Error Handling & Monitoring
- Comprehensive logging throughout the application with structured output
- Graceful fallbacks for external API failures and rate limiting
- Input validation for all endpoints with detailed error messages
- API usage monitoring with automatic warnings before limit breach
- Health check endpoints for system monitoring and status verification

## File Structure

```
backend/
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies (cleaned and optimized)
├── .env.template          # Environment configuration template
├── DEPRECATED_TESTS.md    # Reference for deprecated web scraping tests
└── app/
    ├── __init__.py
    ├── api/
    │   └── routes/        # API endpoint definitions
    ├── core/
    │   └── config.py      # Application configuration
    ├── models/
    │   └── schemas.py     # Pydantic data models
    └── services/
        ├── cv_parser.py            # Document parsing service
        ├── llm_skill_analyzer.py   # OpenAI GPT-4 integration
        ├── jsearch_job_scraper.py  # JSearch API integration
        ├── enhanced_market_intelligence.py  # Market analysis
        ├── report_generator.py     # Report generation
        ├── langgraph_workflow.py   # LangGraph orchestration
        ├── orchestrator.py         # High-level coordination
        └── job_scraper.py          # DEPRECATED - Legacy web scraper
```

## Migration Notes

### Deprecated Components
- **Web Scraping**: Legacy `job_scraper.py` has been deprecated in favor of JSearch API
  - More reliable and comprehensive data source
  - No anti-bot measures or rate limiting issues
  - Better coverage across multiple job platforms
- **Mock Data**: Extensive mock data configurations have been simplified
  - Real-time data now available via JSearch API
  - Minimal mock data retained only for testing fallbacks

### Current Clean State
- All redundant code removed while maintaining full functionality
- API usage tracking prevents exceeding monthly limits
- Streamlined dependencies with web scraping libraries removed
- Comprehensive test suite updated for new architecture
    ├── core/              # Configuration and settings
    ├── api/routes/        # API endpoint definitions
    ├── services/          # Business logic and AI agents
    ├── models/            # Data models and schemas
    └── storage/           # CV analysis results (JSON files)
```

## Performance

- Async FastAPI for concurrent request handling
- In-memory processing (no database required)
- File-based storage for analysis results
- OpenAI API calls are the main bottleneck (~3-5 seconds per analysis)
