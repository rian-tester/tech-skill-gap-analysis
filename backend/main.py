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
from app.api.routes import analysis, health
from app.services.multi_agent_system import MultiAgentOrchestrator
from app.services.cv_parser import CVParser
from app.services.skill_analyzer import SkillAnalyzer
from app.services.market_intelligence import MarketIntelligence
from app.services.report_generator import ReportGenerator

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
    
    # Initialize services
    app.state.cv_parser = CVParser()
    app.state.skill_analyzer = SkillAnalyzer()
    app.state.market_intelligence = MarketIntelligence()
    app.state.report_generator = ReportGenerator()
    app.state.orchestrator = MultiAgentOrchestrator()
    
    logger.info("✅ All services initialized successfully")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down AI Skill Gap Analyst Backend...")

# Create FastAPI app
app = FastAPI(
    title="AI-Powered Skill Gap Analyst",
    description="Advanced multi-agent system for comprehensive skill gap analysis",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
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
app.include_router(health.router, prefix="/api/health", tags=["Health"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["Analysis"])

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AI-Powered Skill Gap Analyst API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "status": "operational"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
