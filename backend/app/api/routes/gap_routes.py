"""
Gap Analysis endpoints
"""

from fastapi import APIRouter, HTTPException, Depends, Path
from typing import List, Dict, Any
import logging
from datetime import datetime
import uuid

from app.models.schemas import (
    GapAnalysisRequest, GapAnalysisResponse, Skill, SkillLevel, ErrorResponse
)
from app.api.routes.dependencies import get_orchestrator, get_results_storage

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/analyze", 
    summary="Simple Gap Analysis (Test Endpoint)",
    description="Simplified gap analysis endpoint for testing"
)
async def analyze_gap(
    request: Dict[str, Any],
    orchestrator = Depends(get_orchestrator)
):
    """Simple gap analysis for testing"""
    try:
        return {
            "status": "success",
            "analysis_id": request.get("analysis_id", "test_123"),
            "target_role": request.get("target_role", "Unknown"),
            "message": "Gap analysis completed successfully",
            "skill_gaps": [],
            "overall_match_score": 0.8
        }
    except Exception as e:
        logger.error(f"Gap analysis failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/gap-analysis",
    response_model=GapAnalysisResponse,
    summary="Perform Skill Gap Analysis",
    description="""
    **Comprehensive skill gap analysis against target role**
    
    This endpoint analyzes the gap between current skills and target role requirements,
    providing detailed insights, learning recommendations, and market intelligence.
    
    **Analysis Features:**
    - Skill gap identification with severity levels
    - Learning path recommendations
    - Market demand analysis
    - Priority skill ranking
    - Timeline estimation for skill development
    
    **Input Options:**
    - Use previous CV analysis results (via cv_analysis_id)
    - Provide current skills directly
    - Combination of both approaches
    """,
    responses={
        200: {
            "description": "Gap analysis completed successfully",
            "content": {
                "application/json": {
                    "example": {
                        "analysis_id": "gap_123e4567-e89b-12d3-a456-426614174000",
                        "target_role": {
                            "title": "Senior Full Stack Developer",
                            "required_skills": ["Python", "React", "AWS"]
                        },
                        "skill_gaps": [
                            {
                                "skill_name": "AWS",
                                "current_level": "beginner",
                                "required_level": "intermediate",
                                "gap_severity": "high",
                                "priority": 1,
                                "estimated_learning_time": "3-6 months"
                            }
                        ],
                        "overall_match_score": 0.75,
                        "readiness_timeline": "6-9 months",
                        "priority_skills": ["AWS", "Docker", "Kubernetes"]
                    }
                }
            }
        },
        400: {"description": "Invalid request parameters", "model": ErrorResponse},
        404: {"description": "Referenced CV analysis not found", "model": ErrorResponse},
        500: {"description": "Gap analysis failed", "model": ErrorResponse}
    },
    tags=["Gap Analysis"]
)
async def perform_gap_analysis(
    request: GapAnalysisRequest,
    orchestrator = Depends(get_orchestrator),
    storage = Depends(get_results_storage)
) -> GapAnalysisResponse:
    """
    Perform comprehensive skill gap analysis against target role requirements
    """
    
    try:
        analysis_id = f"gap_{uuid.uuid4()}"
        
        logger.info(f"Starting gap analysis for role: {request.target_role.title}")
        
        # Prepare analysis data
        gap_request_data = {
            "analysis_id": analysis_id,
            "cv_analysis_id": request.cv_analysis_id,
            "target_role": request.target_role.dict(),
            "current_skills": None,  # Will be populated below
            "analysis_type": request.analysis_type.value,
            "include_learning_recommendations": request.include_learning_recommendations,
            "include_market_insights": request.include_market_insights
        }
        
        # Get CV analysis data if referenced
        if gap_request_data["cv_analysis_id"]:
            cv_data = await storage.get_cv_analysis_data(gap_request_data["cv_analysis_id"])
            if cv_data:
                # Use skills from CV analysis (priority over request.current_skills)
                gap_request_data["current_skills"] = cv_data.get("extracted_skills", [])
                gap_request_data["cv_data"] = cv_data
                logger.info(f"Using CV data from analysis: {gap_request_data['cv_analysis_id']}")
            else:
                logger.warning(f"CV analysis not found: {gap_request_data['cv_analysis_id']}")
        
        # Fallback to request.current_skills if no CV data available
        if not gap_request_data["current_skills"] and request.current_skills:
            gap_request_data["current_skills"] = request.current_skills
            logger.info("Using current_skills from request")
        
        # Validate we have skills to analyze
        if not gap_request_data["current_skills"]:
            raise HTTPException(
                status_code=400,
                detail="No current skills provided. Either specify cv_analysis_id or current_skills."
            )
        
        # Use the orchestrator for real gap analysis
        gap_result = await orchestrator.perform_gap_analysis(gap_request_data)
        
        # Store the gap analysis result
        stored_id = await storage.store_gap_analysis(gap_result)
        
        # Convert to response format
        response = GapAnalysisResponse(
            analysis_id=gap_result.get("analysis_id", analysis_id),
            target_role=request.target_role,
            skill_gaps=gap_result.get("skill_gaps", []),
            strengths=[
                Skill(
                    name=strength.get("name", "Unknown"),
                    level=SkillLevel(strength.get("level", "intermediate")),
                    years_experience=strength.get("years_experience", 0),
                    category=strength.get("category", "General"),
                    confidence_score=strength.get("confidence_score", 0.5)
                ) for strength in gap_result.get("strengths", [])
            ],
            learning_recommendations=gap_result.get("learning_recommendations", []),
            market_insights=[],  # Handled by market intelligence endpoints
            overall_match_score=gap_result.get("overall_match_score", 0.0),
            readiness_timeline=gap_result.get("readiness_timeline", "Assessment pending"),
            priority_skills=gap_result.get("priority_skills", []),
            timestamp=datetime.now()
        )
        
        logger.info(f"Gap analysis completed successfully: {analysis_id}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Gap analysis failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Gap analysis failed: {str(e)}"
        )


@router.get(
    "/gap-analysis/{analysis_id}",
    response_model=GapAnalysisResponse,
    summary="Retrieve Gap Analysis Results",
    description="Get previously completed gap analysis results by analysis ID",
    responses={
        200: {"description": "Gap analysis results retrieved"},
        404: {"description": "Analysis not found", "model": ErrorResponse},
        500: {"description": "Retrieval failed", "model": ErrorResponse}
    },
    tags=["Gap Analysis"]
)
async def get_gap_analysis(
    analysis_id: str = Path(..., description="Gap analysis ID to retrieve"),
    storage = Depends(get_results_storage)
) -> GapAnalysisResponse:
    """Retrieve gap analysis results by ID"""
    
    try:
        logger.info(f"Retrieving gap analysis: {analysis_id}")
        
        # Get stored analysis
        analysis_data = await storage.get_gap_analysis(analysis_id)
        
        if not analysis_data:
            raise HTTPException(
                status_code=404,
                detail=f"Gap analysis {analysis_id} not found"
            )
        
        # Convert to response schema
        response = GapAnalysisResponse(
            analysis_id=analysis_data.get("analysis_id", analysis_id),
            target_role=analysis_data.get("target_role", {}),
            skill_gaps=analysis_data.get("skill_gaps", []),
            strengths=[
                Skill(
                    name=strength.get("name", "Unknown"),
                    level=SkillLevel(strength.get("level", "intermediate")),
                    years_experience=strength.get("years_experience", 0),
                    category=strength.get("category", "General"),
                    confidence_score=strength.get("confidence_score", 0.5)
                ) for strength in analysis_data.get("strengths", [])
            ],
            learning_recommendations=analysis_data.get("learning_recommendations", []),
            market_insights=[],
            overall_match_score=analysis_data.get("overall_match_score", 0.0),
            readiness_timeline=analysis_data.get("readiness_timeline", "Assessment pending"),
            priority_skills=analysis_data.get("priority_skills", []),
            timestamp=datetime.fromisoformat(analysis_data.get("timestamp", datetime.now().isoformat()))
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to retrieve gap analysis {analysis_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve analysis: {str(e)}"
        )
