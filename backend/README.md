# AI-Powered Skill Gap Analyst - Backend

FastAPI backend with multi-agent AI system for CV analysis and skill gap assessment.

## What it does

- Parses CVs (PDF, DOCX, TXT) and extracts skills, experience, education
- Uses OpenAI GPT-4 to analyze skills and generate market insights
- Provides REST API for frontend consumption
- Generates reports in multiple formats (JSON, HTML, PDF)

## Features

### CV Analysis
- Document parsing with python-docx, PyPDF2, pdfplumber
- AI-powered skill extraction and categorization
- Experience duration calculation from text
- Confidence scoring for extracted skills

### Market Intelligence  
- Mock job market data (scraping logic exists but uses fallback)
- Salary analysis based on extracted skills
- Skill demand assessment
- Industry-specific insights

### Report Generation
- JSON format for API responses
- HTML reports with styling
- PDF generation for formal documents
- Career recommendations with priority scoring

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
```

Optional settings (defaults work fine):
```env
SECRET_KEY=your_secret_key_here
LOG_LEVEL=INFO
ALLOWED_ORIGINS=http://localhost:3000
MAX_FILE_SIZE=10485760
ALLOWED_FILE_TYPES=.pdf,.docx,.doc,.txt
```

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

### Multi-Agent System
- **CV Parser**: Document processing and data extraction
- **Skill Analyzer**: AI-powered skill identification using GPT-4
- **Market Intelligence**: Job market analysis (currently uses mock data)
- **Report Generator**: Synthesis and document generation

### Key Services
- `cv_parser.py`: Handles document parsing and text extraction
- `llm_skill_analyzer.py`: OpenAI integration for skill analysis
- `enhanced_market_intelligence.py`: Market data processing
- `report_generator.py`: Multi-format report generation
- `orchestrator.py`: Coordinates the workflow between agents

### Data Flow
1. File upload → CV parsing → text extraction
2. Text → GPT-4 analysis → structured skill data
3. Skills → market analysis → demand insights
4. All data → report generation → formatted output

## Development Notes

### Mock Data
Market intelligence currently uses fallback mock data because:
- Job scraping requires handling anti-bot measures
- Rate limiting and proxy management needed for production
- Mock data provides consistent testing environment

### File Storage
- Parsed CV data stored in `storage/` directory as JSON
- Files auto-expire (not implemented but structure exists)
- Analysis results cached for quick retrieval

### Error Handling
- Comprehensive logging throughout the application
- Graceful fallbacks for external API failures
- Input validation for all endpoints

## File Structure

```
backend/
├── main.py                 # FastAPI application entry
├── requirements.txt        # Python dependencies
├── .env.template          # Environment configuration template
└── app/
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
