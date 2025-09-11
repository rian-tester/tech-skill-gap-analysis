# AI-Powered Skill Gap Analyst - Backend

A sophisticated Python backend featuring multi-agent AI orchestration for comprehensive skill gap analysis.

## 🤖 Multi-Agent Architecture

### Agent System Overview
1. **CV Parsing Agent** - Document processing and data extraction
2. **Skill Analysis Agent** - Deep skill identification and categorization  
3. **Market Intelligence Agent** - Real-time job market data gathering
4. **Report Generation Agent** - Comprehensive analysis synthesis

### LangGraph Orchestration
- **Parallel Processing**: Multiple agents work simultaneously
- **State Management**: Shared context across agents
- **Error Handling**: Robust failure recovery
- **Progress Tracking**: Real-time workflow monitoring

## 🚀 Features

- **Advanced CV Processing**: Support for PDF, DOCX, and TXT files
- **AI-Powered Analysis**: OpenAI GPT-4 integration for deep insights
- **Market Intelligence**: Real-time job market data integration
- **Skill Frameworks**: Industry-specific skill taxonomies
- **Learning Recommendations**: Personalized upskilling paths
- **Career Advisory**: Professional development insights
- **Export Capabilities**: Multiple report formats

## 🛠️ Tech Stack

- **Framework**: FastAPI with async support
- **AI/ML**: OpenAI API, LangChain, LangGraph
- **Document Processing**: PyPDF2, pdfplumber, python-docx
- **Data Analysis**: pandas, numpy, scikit-learn
- **NLP**: spaCy, NLTK, sentence-transformers
- **Database**: SQLAlchemy with PostgreSQL/SQLite
- **Caching**: Redis for performance optimization
- **Web Scraping**: BeautifulSoup, Selenium for market data

## 📁 Project Structure

```
backend/
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── .env.example           # Environment configuration template
├── app/
│   ├── core/              # Core configuration and settings
│   │   ├── config.py      # App configuration
│   │   └── security.py    # Security utilities
│   ├── api/               # API routes and endpoints
│   │   ├── routes/        # Route modules
│   │   │   ├── analysis.py    # Main analysis endpoints
│   │   │   ├── health.py      # Health check endpoints
│   │   │   └── upload.py      # File upload endpoints
│   │   └── dependencies.py   # Dependency injection
│   ├── services/          # Business logic services
│   │   ├── multi_agent_system.py    # LangGraph orchestrator
│   │   ├── cv_parser.py              # Document parsing service
│   │   ├── skill_analyzer.py         # Skill analysis service
│   │   ├── market_intelligence.py    # Market data service
│   │   ├── report_generator.py       # Report generation service
│   │   └── career_advisor.py         # Career advisory service
│   ├── models/            # Data models and schemas
│   │   ├── analysis.py    # Analysis-related models
│   │   ├── skills.py      # Skill taxonomy models
│   │   └── reports.py     # Report models
│   ├── utils/             # Utility functions
│   │   ├── file_utils.py  # File processing utilities
│   │   ├── text_utils.py  # Text processing utilities
│   │   └── validators.py  # Input validation
│   └── data/              # Static data and configurations
│       ├── skill_frameworks/     # Industry skill taxonomies
│       ├── job_roles/            # Role definitions
│       └── market_data/          # Historical market data
```

## 🚦 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip or poetry
- OpenAI API key

### Installation

1. **Install dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Environment setup**:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and configure:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   DATABASE_URL=sqlite:///./skill_gap_analyst.db
   ```

3. **Start the server**:
   ```bash
   python main.py
   ```

4. **API Documentation**:
   - Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
   - ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## 🔧 API Endpoints

### Analysis Endpoints
- `POST /api/analysis/upload` - Upload CV file
- `POST /api/analysis/analyze` - Start skill gap analysis
- `GET /api/analysis/status/{analysis_id}` - Check analysis progress
- `GET /api/analysis/results/{analysis_id}` - Get analysis results

### Health Endpoints
- `GET /api/health/` - Basic health check
- `GET /api/health/detailed` - Detailed system status

## 🤖 Multi-Agent System Details

### 1. CV Parsing Agent
**Capabilities**:
- Extract text from PDF, DOCX, TXT files
- Parse structured information (contact, education, experience)
- Normalize data formats
- Handle multiple CV layouts

**Technologies**:
- PyPDF2 for PDF processing
- python-docx for Word documents
- spaCy for named entity recognition
- Custom parsing algorithms

### 2. Skill Analysis Agent
**Capabilities**:
- Identify explicit and implicit skills
- Map skills to industry frameworks
- Assess skill proficiency levels
- Generate skill confidence scores

**Technologies**:
- OpenAI GPT-4 for skill identification
- sentence-transformers for semantic matching
- Custom skill taxonomies
- Fuzzy matching algorithms

### 3. Market Intelligence Agent
**Capabilities**:
- Gather real-time job market data
- Analyze salary trends
- Identify skill demand patterns
- Generate market insights

**Data Sources**:
- Job board APIs (LinkedIn, Indeed, Glassdoor)
- Government labor statistics
- Industry reports
- Web scraping for additional data

### 4. Report Generation Agent
**Capabilities**:
- Synthesize multi-agent findings
- Generate comprehensive reports
- Create visualizations
- Provide actionable recommendations

**Output Formats**:
- JSON for API responses
- Markdown for readable reports
- PDF for formal documents
- HTML for web display

## 🎯 Advanced Features

### Career Advisory System
Provides personalized insights from a career advisor perspective:

- **Gap Analysis**: Detailed skill gap identification with priority scoring
- **Learning Paths**: Customized upskilling recommendations
- **Market Positioning**: Industry-specific career advice
- **Interview Prep**: Role-specific preparation guidance

### Industry-Specific Frameworks
Support for multiple industry skill frameworks:

- **AI/ML**: Machine learning, deep learning, LLM expertise
- **Game Development**: Engine proficiency, graphics programming
- **Web Development**: Frontend, backend, DevOps skills
- **Robotics**: Hardware, software, control systems
- **Blockchain**: Smart contracts, DeFi, cryptography

### Real-Time Market Data
Integration with multiple data sources:

- **Job Postings**: Real-time job requirements analysis
- **Salary Data**: Compensation benchmarking
- **Skill Trends**: Emerging technology tracking
- **Company Insights**: Hiring patterns and preferences

## 🔐 Security & Performance

### Security Features
- Input validation and sanitization
- File type and size restrictions
- Rate limiting
- CORS configuration
- Environment variable protection

### Performance Optimizations
- Async processing for I/O operations
- Redis caching for frequent queries
- Background task processing
- Connection pooling
- Request/response compression

## 📊 Monitoring & Logging

- Structured logging with loguru
- Performance metrics collection
- Error tracking and alerting
- Health check endpoints
- Resource usage monitoring

## 🚀 Deployment

### Development
```bash
python main.py
```

### Production with Docker
```bash
docker build -t skill-gap-analyst-backend .
docker run -p 8000:8000 skill-gap-analyst-backend
```

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | OpenAI API key | Yes |
| `DATABASE_URL` | Database connection string | Yes |
| `REDIS_URL` | Redis cache URL | No |
| `SECRET_KEY` | Application secret key | Yes |
| `LOG_LEVEL` | Logging level | No |

## 📈 Scalability Considerations

- **Horizontal Scaling**: Stateless design for multiple instances
- **Database Optimization**: Proper indexing and query optimization
- **Caching Strategy**: Multi-layer caching implementation
- **Queue System**: Background job processing for long-running tasks
- **API Rate Limiting**: Prevent abuse and ensure fair usage

## 📄 License

MIT License - see LICENSE file for details
