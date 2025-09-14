"""
Market Intelligence endpoints
"""

from fastapi import APIRouter, HTTPException, Depends, Path
from typing import Dict, Any
import logging
from datetime import datetime

from app.models.schemas import (
    MarketIntelligenceRequest, MarketIntelligenceResponse, ErrorResponse
)
from app.api.routes.dependencies import get_orchestrator

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/market-intelligence",
    response_model=MarketIntelligenceResponse,
    summary="Get Real-Time Market Intelligence",
    description="""
    **Real-time job market analysis and intelligence**
    
    This endpoint provides comprehensive market analysis including:
    - Real-time job posting analysis
    - Salary benchmarking and trends
    - Skill demand assessment
    - Geographic distribution insights
    - AI-powered market recommendations
    
    **Data Sources:**
    - Live job posting aggregation
    - Industry salary databases
    - Skills demand tracking
    - Market trend analysis
    """,
    responses={
        200: {
            "description": "Market intelligence analysis completed",
            "content": {
                "application/json": {
                    "example": {
                        "role": "Software Engineer",
                        "location": "San Francisco, CA",
                        "total_job_listings": 1250,
                        "salary_analysis": {
                            "average": 140000,
                            "range": {"min": 90000, "max": 200000}
                        },
                        "skill_demand": {
                            "Python": {"demand": "high", "count": 890},
                            "React": {"demand": "high", "count": 720}
                        },
                        "data_freshness": "real_time",
                        "last_updated": "2024-01-15T10:30:00Z"
                    }
                }
            }
        },
        400: {"description": "Invalid request parameters", "model": ErrorResponse},
        500: {"description": "Market analysis failed", "model": ErrorResponse}
    },
    tags=["Market Intelligence"]
)
async def get_market_intelligence(
    request: MarketIntelligenceRequest,
    orchestrator = Depends(get_orchestrator)
) -> MarketIntelligenceResponse:
    """Get real-time market intelligence for specified role and skills"""
    
    try:
        logger.info(f"Market intelligence request for {request.technical_role} in {request.location}")
        
        # Get the enhanced market intelligence agent
        market_agent = orchestrator.agents.get("market_intelligence")
        if not market_agent:
            raise HTTPException(
                status_code=500,
                detail="Market intelligence service not available"
            )
        
        # Get real-time market data
        market_data = await market_agent.get_real_time_job_market_data(
            technical_role=request.technical_role,
            skills=request.skills or [],
            location=request.location
        )
        
        # Create response
        response = MarketIntelligenceResponse(
            role=request.technical_role,
            location=request.location,
            total_job_listings=market_data.get("total_job_listings", 0),
            salary_analysis=market_data.get("salary_analysis", {}),
            skill_demand=market_data.get("skill_demand", {}),
            location_distribution=market_data.get("location_distribution", {}),
            ai_insights=market_data.get("ai_insights", {}),
            market_trends=market_data.get("market_trends", {}),
            data_freshness="real_time",
            last_updated=datetime.now(),
            similar_analyses=market_data.get("similar_analyses", [])
        )
        
        logger.info(f"Market intelligence completed: {response.total_job_listings} jobs analyzed")
        return response
        
    except Exception as e:
        logger.error(f"Market intelligence failed for {request.technical_role}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Market intelligence analysis failed: {str(e)}"
        )


@router.get(
    "/market-intelligence/{role}",
    response_model=Dict[str, Any],
    summary="Get Market Intelligence by Role",
    description="""
    **Quick market intelligence lookup by role**
    
    Get cached or real-time market intelligence data for a specific technical role.
    Includes job demand, salary insights, and skill requirements.
    """,
    responses={
        200: {"description": "Market intelligence data retrieved"},
        404: {"description": "Role not found"},
        500: {"description": "Analysis failed"}
    },
    tags=["Market Intelligence"]
)
async def get_market_intelligence_by_role(
    role: str = Path(..., description="Technical role to analyze", example="Software Engineer"),
    location: str = "Remote",
    orchestrator = Depends(get_orchestrator)
) -> Dict[str, Any]:
    """Get market intelligence for specified technical role"""
    
    try:
        logger.info(f"Market intelligence request for {role} in {location}")
        
        # Get the enhanced market intelligence agent
        market_agent = orchestrator.agents.get("market_intelligence")
        if not market_agent:
            raise HTTPException(
                status_code=500,
                detail="Market intelligence service not available"
            )
        
        # Get real-time market data
        market_data = await market_agent.get_real_time_job_market_data(
            technical_role=role,
            skills=[],
            location=location
        )
        
        return {
            "role": role,
            "location": location,
            "market_data": market_data,
            "generated_at": datetime.now().isoformat(),
            "data_source": "enhanced_market_intelligence"
        }
        
    except Exception as e:
        logger.error(f"Market intelligence failed for {role}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Market intelligence analysis failed: {str(e)}"
        )


@router.get(
    "/industry-trends/{role}",
    response_model=Dict[str, Any],
    summary="Get Industry Trends Analysis",
    description="""
    **Industry trends and market forecasting**
    
    Provides comprehensive industry trend analysis including:
    - Skill evolution patterns
    - Technology adoption rates
    - Market growth projections
    - Historical market data comparison
    """,
    responses={
        200: {"description": "Industry trends analysis completed"},
        404: {"description": "Role not found"},
        500: {"description": "Analysis failed"}
    },
    tags=["Market Intelligence"]
)
async def get_industry_trends(
    role: str = Path(..., description="Technical role to analyze", example="Software Engineer"),
    orchestrator = Depends(get_orchestrator)
) -> Dict[str, Any]:
    """Get industry trends for specified technical role"""
    
    try:
        logger.info(f"Industry trends request for {role}")
        
        # Get the enhanced market intelligence agent
        market_agent = orchestrator.agents.get("market_intelligence")
        if not market_agent:
            raise HTTPException(
                status_code=500,
                detail="Market intelligence service not available"
            )
        
        # Get industry trends
        trends_data = await market_agent.get_industry_trends(role)
        
        return {
            "role": role,
            "trends": trends_data,
            "generated_at": datetime.now().isoformat(),
            "data_source": "enhanced_market_intelligence"
        }
        
    except Exception as e:
        logger.error(f"Industry trends analysis failed for {role}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Industry trends analysis failed: {str(e)}"
        )
