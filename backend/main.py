"""
AI-Powered Skill Gap Analyst Backend
Main FastAPI application with multi-agent orchestration
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from contextlib import asynccontextmanager
import logging
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import our modules (will create these)
from app.core.config import settings
from app.api.routes import analysis_main, health
from app.services.orchestrator import MultiAgentOrchestrator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management"""
    # Startup
    logger.info("🚀 Starting AI Skill Gap Analyst Backend...")
    
    # Clean up storage directory
    cleanup_storage_directory()
    
    # Initialize orchestrator (which manages all services)
    app.state.orchestrator = MultiAgentOrchestrator()
    await app.state.orchestrator.initialize()
    
    logger.info("✅ All services initialized successfully")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down AI Skill Gap Analyst Backend...")
    if hasattr(app.state, 'orchestrator'):
        await app.state.orchestrator.cleanup()

def cleanup_storage_directory():
    """Clean up all files in storage directory at startup"""
    try:
        # Storage is at backend/storage, not backend/app/storage
        storage_path = os.path.join(os.path.dirname(__file__), "storage")
        logger.info(f"Looking for storage directory at: {storage_path}")
        
        if os.path.exists(storage_path):
            files_removed = 0
            for filename in os.listdir(storage_path):
                if filename.endswith('.json'):
                    file_path = os.path.join(storage_path, filename)
                    os.remove(file_path)
                    files_removed += 1
                    logger.info(f"Removed storage file: {filename}")
            logger.info(f"Storage directory cleaned up - {files_removed} files removed")
        else:
            logger.info("Storage directory doesn't exist yet")
    except Exception as e:
        logger.error(f"Failed to cleanup storage directory: {str(e)}")

# Create FastAPI app
app = FastAPI(
    title="🤖 AI-Powered Skill Gap Analyst",
    description="""
    **Advanced Multi-Agent System for Comprehensive Skill Gap Analysis**
    
    ## Overview
    
    The AI-Powered Skill Gap Analyst is a sophisticated platform that uses multiple AI agents to provide comprehensive skill gap analysis, market intelligence, and personalized learning recommendations.
    
    ## Key Features
    
    ### 🎯 **Comprehensive CV Analysis**
    - **Multi-format Support**: PDF, DOCX, DOC, TXT files
    - **AI-Powered Extraction**: Advanced skill identification and proficiency assessment  
    - **Smart Categorization**: Automatic skill categorization and experience estimation
    - **Confidence Scoring**: ML-based confidence scores for extracted information
    
    ### 📊 **Advanced Gap Analysis**
    - **Multi-Agent Processing**: Specialized AI agents for different analysis aspects
    - **Real-time Market Data**: Live job market intelligence and salary insights
    - **Personalized Recommendations**: Curated learning paths and resources
    - **Timeline Estimation**: Realistic skill development timelines
    
    ### 🎨 **Professional Reporting**
    - **Multiple Formats**: PDF, HTML, DOCX, JSON reports
    - **Rich Visualizations**: Charts, graphs, and interactive elements
    - **Executive Summaries**: High-level insights for stakeholders
    - **Actionable Plans**: Step-by-step development roadmaps
    
    ## API Architecture
    
    ### Multi-Agent System
    Our platform employs specialized AI agents:
    - **CV Parser Agent**: Document processing and content extraction
    - **Skill Analyzer Agent**: AI-powered skill identification and assessment
    - **Market Intelligence Agent**: Real-time job market data and trends
    - **Report Generator Agent**: Professional document generation
    
    ### Supported Analysis Types
    - **Basic**: Core skill gaps and basic recommendations
    - **Comprehensive**: Full analysis with market insights (Recommended)
    - **Detailed**: Advanced analysis with detailed visualizations
    
    ## Getting Started
    
    1. **Upload CV**: Use `/api/v1/analysis/cv/upload` to analyze a resume
    2. **Gap Analysis**: Use `/api/v1/analysis/gap-analysis` to compare skills against target roles
    3. **Generate Report**: Use `/api/v1/analysis/report/generate` to create professional reports
    
    ## API Versioning
    
    Current version: **v1.0.0**
    - All endpoints are prefixed with `/api/v1/`
    - Backward compatibility guaranteed within major versions
    
    ## Rate Limiting
    
    - **CV Analysis**: 10 requests per minute
    - **Gap Analysis**: 20 requests per minute  
    - **Report Generation**: 5 requests per minute
    
    ## Support
    
    For technical support or API questions, contact our development team.
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=[
        {
            "name": "Health Check",
            "description": "API health monitoring and status endpoints"
        },
        {
            "name": "CV Analysis", 
            "description": "Upload and analyze CV/Resume documents using AI"
        },
        {
            "name": "Gap Analysis",
            "description": "Comprehensive skill gap analysis and recommendations"
        },
        {
            "name": "Reports",
            "description": "Professional report generation and download"
        }
    ],
    contact={
        "name": "AI Skill Gap Analyst Team",
        "email": "support@skillgapanalyst.ai"
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT"
    },
    servers=[
        {
            "url": "http://localhost:8000",
            "description": "Development server"
        },
        {
            "url": "https://api.skillgapanalyst.ai",
            "description": "Production server"
        }
    ],
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api/v1/health", tags=["Health Check"])
app.include_router(analysis_main.router, prefix="/api/v1/analysis")

@app.get(
    "/",
    summary="API Root Endpoint",
    description="""
    **Welcome to the AI-Powered Skill Gap Analyst API**
    
    This endpoint provides basic information about the API and its current status.
    Use this to verify API connectivity and get basic service information.
    
    **Returns:**
    - Service name and version
    - Current timestamp
    - Operational status
    - Links to documentation
    """,
    responses={
        200: {
            "description": "API information and status",
            "content": {
                "application/json": {
                    "example": {
                        "message": "AI-Powered Skill Gap Analyst API",
                        "version": "1.0.0",
                        "timestamp": "2024-01-15T10:30:00Z",
                        "status": "operational",
                        "documentation": {
                            "swagger_ui": "/docs",
                            "redoc": "/redoc"
                        },
                        "endpoints": {
                            "health": "/api/v1/health/",
                            "cv_analysis": "/api/v1/analysis/cv/upload",
                            "gap_analysis": "/api/v1/analysis/gap-analysis"
                        }
                    }
                }
            }
        }
    },
    tags=["Root"]
)
async def root():
    """Root endpoint with API information and navigation"""
    return {
        "message": "🤖 AI-Powered Skill Gap Analyst API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "status": "operational",
        "description": "Advanced multi-agent system for comprehensive skill gap analysis",
        "documentation": {
            "swagger_ui": "/docs",
            "redoc": "/redoc",
            "openapi_spec": "/openapi.json"
        },
        "endpoints": {
            "health_check": "/api/v1/health/",
            "cv_upload": "/api/v1/analysis/cv/upload",
            "gap_analysis": "/api/v1/analysis/gap-analysis",
            "analysis_results": "/api/v1/analysis/results/{analysis_id}",
            "report_generation": "/api/v1/analysis/report/generate"
        },
        "features": [
            "Multi-format CV analysis (PDF, DOCX, TXT)",
            "AI-powered skill extraction",
            "Real-time market intelligence",
            "Personalized learning recommendations",
            "Professional report generation"
        ]
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )
