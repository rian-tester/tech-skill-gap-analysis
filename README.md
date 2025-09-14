# AI-Powered Skill Gap Analyst

Full-stack application that analyzes CVs using multi-agent AI system to provide skill gap analysis and career recommendations.

## Overview

This application uses OpenAI GPT-4 with multiple specialized AI agents to analyze resumes, extract skills, assess market demand, and generate personalized career development recommendations.

## Architecture

```
Frontend (Next.js) ←→ Backend (FastAPI) ←→ OpenAI GPT-4
     │                       │
     │                   Multi-Agent System:
     │                   • CV Parser Agent
     │                   • Skill Analyzer Agent  
     │                   • Market Intelligence Agent
     │                   • Report Generator Agent
     │
  File Upload UI        JSON Storage & Processing
  Progress Tracking     
  Results Display       
```

## What It Does

**CV Analysis Pipeline:**
1. Upload CV (PDF, DOCX, TXT) through web interface
2. Parse document and extract text content
3. AI analyzes text to identify skills, experience, education
4. Generate market intelligence and salary insights
5. Create comprehensive reports with career recommendations

**Key Features:**
- Skill extraction with confidence scoring
- Experience duration calculation from text descriptions
- Market demand analysis for identified skills
- Personalized learning recommendations
- Multiple report formats (JSON, HTML, PDF)

## Backend Capabilities

The FastAPI backend provides:

**CV Processing:**
- Multi-format document parsing (PDF, DOCX, TXT)
- Text extraction and normalization
- Structured data conversion

**AI Analysis:**
- OpenAI GPT-4 integration for skill identification
- Industry-specific skill categorization
- Proficiency level assessment
- Market intelligence generation

**Data Management:**
- File-based storage for analysis results
- JSON format for structured data
- Async processing for performance

**API Services:**
- RESTful endpoints for frontend integration
- Real-time progress tracking
- Multiple output formats
- Health monitoring

For detailed backend setup and API documentation, see [backend/README.md](backend/README.md)

## Frontend Features

**User Interface:**
- Modern dark theme design
- Real-time workflow progress tracking
- Interactive file upload with drag & drop
- Responsive design for all devices

**User Experience:**
- Live agent status updates during processing
- Progress indicators for each analysis stage
- Detailed results presentation
- Export capabilities for reports

## Quick Start

### Prerequisites
- Node.js 18.0+
- Python 3.8+
- OpenAI API key

### Setup

1. **Clone and configure:**
```bash
git clone <repository-url>
cd "Gap Analysis"

# Backend setup
cd backend
cp .env.template .env
# Edit .env and set OPENAI_API_KEY

# Frontend setup  
cd ../frontend
cp .env.local.example .env.local
```

2. **Install dependencies:**
```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```

3. **Run the application:**
```bash
# Terminal 1 - Backend
cd backend
python main.py

# Terminal 2 - Frontend  
cd frontend
npm run dev
```

4. **Access:**
- Application: http://localhost:3000
- API Documentation: http://localhost:8000/docs

## Technical Stack

**Frontend:**
- Next.js 14 with App Router
- Tailwind CSS for styling
- React hooks for state management
- Framer Motion for animations

**Backend:**
- FastAPI with async support
- OpenAI GPT-4 for AI processing
- PyPDF2/python-docx for document parsing
- Pydantic for data validation

**AI Processing:**
- Multi-agent orchestration
- Structured prompt engineering
- Confidence scoring algorithms
- Fallback mock data for market intelligence

## Project Structure

```
Gap Analysis/
├── frontend/           # Next.js web application
│   ├── src/app/       # App Router pages
│   ├── src/components/ # Reusable UI components
│   └── package.json   # Frontend dependencies
├── backend/           # FastAPI application  
│   ├── app/api/       # API route definitions
│   ├── app/services/  # AI agents and business logic
│   ├── app/storage/   # Analysis results storage
│   └── main.py        # Application entry point
└── references/        # Design references and samples
```

## Development Notes

**Current Status:**
- Core CV analysis functionality complete
- Market intelligence uses mock data (scraping logic exists but disabled)
- All major features working end-to-end
- Ready for development and testing

**Known Limitations:**
- Market data is currently mocked due to anti-bot measures on job sites
- No database persistence (uses file storage)
- Single-user design (no authentication)

**Future Enhancements:**
- Real market data integration with proxy management
- Database storage for scalability
- User authentication and session management
- Advanced visualization features
