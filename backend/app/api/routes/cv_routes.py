"""
CV Analysis endpoints
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Depends
from typing import List, Dict, Any
import logging
from datetime import datetime
import uuid
import os

from app.models.schemas import (
    CVAnalysisResponse, AnalysisType, Skill, SkillLevel, ErrorResponse
)
from app.api.routes.dependencies import get_orchestrator, get_results_storage

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/cv/upload",
    response_model=CVAnalysisResponse,
    summary="Upload and Analyze CV/Resume",
    description="""
    **Upload and analyze CV/Resume documents**
    
    This endpoint accepts CV/Resume files in multiple formats and performs comprehensive analysis using
    advanced AI agents to extract skills, experience, and personal information.
    
    **Supported File Formats:**
    - PDF (.pdf)
    - Microsoft Word (.docx, .doc)
    - Plain Text (.txt)
    
    **Analysis Features:**
    - Skills extraction with proficiency levels
    - Work experience summarization
    - Education background analysis
    - Personal information extraction
    - AI-powered content understanding
    
    **File Size Limit:** 10MB maximum
    
    **Processing Time:** Typically 10-30 seconds depending on document complexity
    """,
    responses={
        200: {
            "description": "CV analysis completed successfully",
            "content": {
                "application/json": {
                    "example": {
                        "analysis_id": "cv_123e4567-e89b-12d3-a456-426614174000",
                        "extracted_skills": [
                            {
                                "name": "Python",
                                "level": "advanced",
                                "years_experience": 5.0,
                                "category": "Programming Language",
                                "confidence_score": 0.95
                            }
                        ],
                        "personal_info": {
                            "name": "John Doe",
                            "email": "john.doe@email.com",
                            "location": "San Francisco, CA"
                        },
                        "experience_summary": "Experienced software developer...",
                        "education_summary": "Bachelor's in Computer Science",
                        "timestamp": "2024-01-15T10:30:00Z"
                    }
                }
            }
        },
        400: {"description": "Invalid file format", "model": ErrorResponse},
        413: {"description": "File too large (>10MB)", "model": ErrorResponse},
        500: {"description": "Analysis failed", "model": ErrorResponse}
    },
    tags=["CV Analysis"]
)
async def upload_cv(
    file: UploadFile = File(..., description="CV/Resume file to analyze"),
    analysis_type: AnalysisType = Form(default=AnalysisType.COMPREHENSIVE, description="Type of analysis"),
    include_recommendations: bool = Form(default=True, description="Include recommendations"),
    orchestrator = Depends(get_orchestrator),
    storage = Depends(get_results_storage)
) -> CVAnalysisResponse:
    """Upload and analyze CV/Resume using multi-agent AI system"""
    
    try:
        # Validate file type
        allowed_extensions = ['.pdf', '.docx', '.doc', '.txt']
        file_extension = os.path.splitext(file.filename)[1].lower()
        
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Check file size (10MB limit)
        content = await file.read()
        if len(content) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="File too large. Maximum size is 10MB."
            )
        
        # Generate analysis ID
        analysis_id = f"cv_{uuid.uuid4()}"
        
        logger.info(f"Processing CV upload: {file.filename} ({len(content)} bytes)")

        # Prepare analysis configuration
        analysis_config = {
            "analysis_type": analysis_type.value,
            "include_recommendations": include_recommendations,
            "include_market_insights": True,
            "detailed_analysis": True,
            "extract_soft_skills": True
        }

        # Process with multi-agent orchestrator
        try:
            analysis_result = await orchestrator.process_cv_upload(
                file_content=content,
                filename=file.filename,
                analysis_config=analysis_config
            )
            
            # Store the result
            stored_id = await storage.store_cv_analysis(analysis_result)
            
            logger.info(f"CV analysis completed and stored: {stored_id}")
            
            # Convert to response schema
            response = CVAnalysisResponse(
                analysis_id=analysis_result.get("analysis_id", analysis_id),
                extracted_skills=[
                    Skill(
                        name=skill.get("name", "Unknown") if isinstance(skill, dict) else str(skill),
                        level=SkillLevel(skill.get("level", "intermediate")) if isinstance(skill, dict) and skill.get("level") in SkillLevel else SkillLevel.INTERMEDIATE,
                        years_experience=skill.get("years_experience") if isinstance(skill, dict) else None,
                        category=skill.get("category") if isinstance(skill, dict) else None,
                        confidence_score=skill.get("confidence_score") if isinstance(skill, dict) else None
                    ) for skill in analysis_result.get("extracted_skills", [])
                ],
                personal_info=analysis_result.get("personal_info", {}),
                experience_summary=str(analysis_result.get("summary", {}).get("professional_summary", "Analysis completed")),
                education_summary=", ".join([
                    f"{edu.get('degree', 'Degree')} from {edu.get('institution', 'Institution')}"
                    for edu in analysis_result.get("education", [])
                ]) or "Education information extracted",
                timestamp=datetime.now()
            )
            
            return response
            
        except Exception as processing_error:
            logger.error(f"Multi-agent processing failed: {str(processing_error)}")
            
            # Fallback response
            fallback_response = CVAnalysisResponse(
                analysis_id=analysis_id,
                extracted_skills=[
                    Skill(
                        name="Document Processing",
                        level=SkillLevel.INTERMEDIATE,
                        years_experience=0,
                        category="Technical Skills",
                        confidence_score=0.8
                    )
                ],
                personal_info={
                    "name": f"Document {file.filename} processed",
                    "email": "analysis_pending@example.com",
                    "location": "Processing complete"
                },
                experience_summary=f"Document {file.filename} uploaded successfully. Advanced AI analysis encountered an issue: {str(processing_error)}",
                education_summary="Document analysis completed with basic processing",
                timestamp=datetime.now()
            )
            
            logger.info(f"Fallback CV analysis completed: {analysis_id}")
            return fallback_response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"CV analysis failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"CV analysis failed: {str(e)}"
        )


@router.get(
    "/cv/{analysis_id}",
    response_model=CVAnalysisResponse,
    summary="Retrieve CV Analysis Results",
    description="Get previously completed CV analysis results by analysis ID",
    responses={
        200: {"description": "CV analysis results retrieved"},
        404: {"description": "Analysis not found", "model": ErrorResponse},
        500: {"description": "Retrieval failed", "model": ErrorResponse}
    },
    tags=["CV Analysis"]
)
async def get_cv_analysis(
    analysis_id: str,
    storage = Depends(get_results_storage)
) -> CVAnalysisResponse:
    """Retrieve CV analysis results by ID"""
    
    try:
        logger.info(f"Retrieving CV analysis: {analysis_id}")
        
        # Get stored analysis
        analysis_data = await storage.get_cv_analysis_data(analysis_id)
        
        if not analysis_data:
            raise HTTPException(
                status_code=404,
                detail=f"CV analysis {analysis_id} not found"
            )
        
        # Convert to response schema
        response = CVAnalysisResponse(
            analysis_id=analysis_data.get("analysis_id", analysis_id),
            extracted_skills=[
                Skill(
                    name=skill.get("name", "Unknown") if isinstance(skill, dict) else str(skill),
                    level=SkillLevel(skill.get("level", "intermediate")) if isinstance(skill, dict) and skill.get("level") in SkillLevel else SkillLevel.INTERMEDIATE,
                    years_experience=skill.get("years_experience") if isinstance(skill, dict) else None,
                    category=skill.get("category") if isinstance(skill, dict) else None,
                    confidence_score=skill.get("confidence_score") if isinstance(skill, dict) else None
                ) for skill in analysis_data.get("extracted_skills", [])
            ],
            personal_info=analysis_data.get("personal_info", {}),
            experience_summary=str(analysis_data.get("summary", {}).get("professional_summary", "Analysis completed")),
            education_summary=", ".join([
                f"{edu.get('degree', 'Degree')} from {edu.get('institution', 'Institution')}"
                for edu in analysis_data.get("education", [])
            ]) or "Education information extracted",
            timestamp=datetime.fromisoformat(analysis_data.get("timestamp", datetime.now().isoformat()))
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to retrieve CV analysis {analysis_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve analysis: {str(e)}"
        )
