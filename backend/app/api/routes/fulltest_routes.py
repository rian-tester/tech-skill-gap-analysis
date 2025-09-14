"""
Full System Test endpoints - Complete end-to-end orchestration
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Form
from typing import Dict, Any
import logging
from datetime import datetime
import uuid

from app.models.schemas import (
    JobRole, AnalysisType, CVAnalysisResponse, GapAnalysisResponse, 
    MarketIntelligenceResponse, GapAnalysisRequest, Skill, SkillLevel, SkillGap,
    LearningRecommendation, MarketInsight, ErrorResponse, FullTestResponse
)
from app.api.routes.dependencies import get_orchestrator

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/fulltest",
    response_model=FullTestResponse,
    summary="Full System Test - CV Upload + Gap Analysis + Market Intelligence",
    description="""
    **Complete end-to-end system test**
    
    This endpoint orchestrates the entire skill gap analysis pipeline:
    1. **CV Upload & Analysis** - Processes uploaded CV and extracts skills, experience, education
    2. **Gap Analysis** - Compares current skills against target role requirements
    3. **Market Intelligence** - Provides real-time job market data and trends
    4. **Report Data Preparation** - Formats all data ready for report generation
    
    Perfect for testing the complete system integration and generating comprehensive data
    for reports. All existing system logic is used with no new processing - pure orchestration.
    
    **Use Cases:**
    - End-to-end system validation
    - Complete data collection for report generation
    - Integration testing across all services
    - Demonstration of full system capabilities
    """,
    responses={
        200: {"description": "Full system test completed successfully"},
        400: {"description": "Invalid input parameters"},
        500: {"description": "System test failed"}
    },
    tags=["Full System Test"]
)
async def full_system_test(
    cv_file: UploadFile = File(..., description="CV/Resume file to upload and analyze"),
    target_role_title: str = Form(..., description="Target role title"),
    target_role_company: str = Form(default="", description="Target company"),
    target_role_location: str = Form(default="Remote", description="Target location"),
    required_skills: str = Form(..., description="Required skills (comma-separated)"),
    preferred_skills: str = Form(default="", description="Preferred skills (comma-separated)"),
    experience_years: int = Form(default=0, description="Required years of experience"),
    analysis_type: AnalysisType = Form(default=AnalysisType.COMPREHENSIVE, description="Analysis type"),
    include_market_insights: bool = Form(default=True, description="Include market insights"),
    include_learning_recommendations: bool = Form(default=True, description="Include learning recommendations"),
    orchestrator = Depends(get_orchestrator)
) -> FullTestResponse:
    """
    Execute complete system test with CV upload, gap analysis, and market intelligence
    
    This endpoint orchestrates all existing system components in sequence:
    - Uploads and analyzes CV using multi-agent system
    - Performs gap analysis against target role
    - Gathers real-time market intelligence
    - Prepares comprehensive data for report generation
    """
    test_id = str(uuid.uuid4())
    start_time = datetime.now()
    
    try:
        logger.info(f"Starting full system test {test_id}")
        execution_log = {
            "test_id": test_id,
            "start_time": start_time.isoformat(),
            "steps_completed": [],
            "timing": {}
        }
        
        # Step 1: CV Upload and Analysis
        step_start = datetime.now()
        logger.info(f"Step 1: CV Upload and Analysis for {cv_file.filename}")
        
        # Read file content
        file_content = await cv_file.read()
        
        # Create target role from form parameters
        target_role = JobRole(
            title=target_role_title,
            company=target_role_company,
            location=target_role_location,
            required_skills=[skill.strip() for skill in required_skills.split(",") if skill.strip()],
            preferred_skills=[skill.strip() for skill in preferred_skills.split(",") if skill.strip()] if preferred_skills else [],
            experience_years=experience_years
        )
        
        # Configure analysis
        analysis_config = {
            "analysis_type": analysis_type.value,
            "include_recommendations": True,
            "include_market_insights": include_market_insights,
            "detailed_analysis": True,
            "extract_soft_skills": True
        }
        
        # Process CV upload
        cv_result = await orchestrator.process_cv_upload(
            file_content=file_content,
            filename=cv_file.filename,
            analysis_config=analysis_config
        )
        
        cv_analysis_time = (datetime.now() - step_start).total_seconds()
        execution_log["timing"]["cv_analysis"] = cv_analysis_time
        execution_log["steps_completed"].append("cv_upload_analysis")
        
        # Create CV Analysis Response
        cv_analysis_response = CVAnalysisResponse(
            analysis_id=cv_result["analysis_id"],
            extracted_skills=[
                Skill(
                    name=skill.get("name", "Unknown") if isinstance(skill, dict) else str(skill),
                    level=SkillLevel(skill.get("level", "intermediate")) if isinstance(skill, dict) and skill.get("level") in SkillLevel else SkillLevel.INTERMEDIATE,
                    years_experience=skill.get("years_experience") if isinstance(skill, dict) else None,
                    category=skill.get("category") if isinstance(skill, dict) else None,
                    confidence_score=skill.get("confidence_score") if isinstance(skill, dict) else None
                ) for skill in cv_result.get("extracted_skills", [])
            ],
            personal_info=cv_result.get("personal_info", {}),
            experience_summary=cv_result.get("experience_summary", ""),
            education_summary=cv_result.get("education_summary", ""),
            timestamp=datetime.now()
        )
        
        logger.info(f"CV Analysis completed in {cv_analysis_time:.2f}s - {len(cv_analysis_response.extracted_skills)} skills extracted")
        
        # Step 2: Gap Analysis
        step_start = datetime.now()
        logger.info(f"Step 2: Gap Analysis against {target_role.title}")
        
        # Prepare gap analysis request
        gap_request = GapAnalysisRequest(
            cv_analysis_id=cv_result["analysis_id"],
            target_role=target_role,
            current_skills=[skill.dict() for skill in cv_analysis_response.extracted_skills],
            analysis_type=analysis_type,
            include_market_insights=include_market_insights,
            include_learning_recommendations=include_learning_recommendations
        )
        
        # Perform gap analysis
        gap_result = await orchestrator.perform_gap_analysis(gap_request.dict())
        
        gap_analysis_time = (datetime.now() - step_start).total_seconds()
        execution_log["timing"]["gap_analysis"] = gap_analysis_time
        execution_log["steps_completed"].append("gap_analysis")
        
        # Create Gap Analysis Response
        gap_analysis_response = GapAnalysisResponse(
            analysis_id=gap_result["analysis_id"],
            target_role=target_role,
            skill_gaps=[
                SkillGap(
                    skill_name=gap.get("skill_name", "Unknown"),
                    current_level=SkillLevel(gap.get("current_level")) if gap.get("current_level") and gap.get("current_level") in SkillLevel else None,
                    required_level=SkillLevel(gap.get("required_level", "intermediate")),
                    gap_severity=gap.get("gap_severity", "medium"),
                    priority=gap.get("priority", 3),
                    estimated_learning_time=gap.get("estimated_learning_time")
                ) for gap in gap_result.get("skill_gaps", [])
            ],
            strengths=cv_analysis_response.extracted_skills,  # Re-use extracted skills as strengths
            learning_recommendations=[
                LearningRecommendation(
                    skill_name=rec.get("skill_name", "Unknown"),
                    recommendation_type=rec.get("type", "course"),
                    title=rec.get("title", "Learning Resource"),
                    provider=rec.get("provider"),
                    url=rec.get("url"),
                    duration=rec.get("duration"),
                    difficulty=rec.get("difficulty"),
                    rating=rec.get("rating"),
                    cost=rec.get("cost")
                ) for rec in gap_result.get("learning_recommendations", [])
            ],
            market_insights=[
                MarketInsight(
                    skill_name=insight.get("skill_name", "Unknown"),
                    demand_level=insight.get("demand_level", "medium"),
                    average_salary=insight.get("average_salary"),
                    growth_trend=insight.get("growth_trend", "stable"),
                    job_postings_count=insight.get("job_postings_count"),
                    geographic_demand=insight.get("geographic_demand")
                ) for insight in gap_result.get("market_insights", [])
            ],
            overall_match_score=gap_result.get("overall_match_score", 0.5),
            readiness_timeline=gap_result.get("readiness_timeline", "6-12 months"),
            priority_skills=gap_result.get("priority_skills", []),
            timestamp=datetime.now()
        )
        
        logger.info(f"Gap Analysis completed in {gap_analysis_time:.2f}s - {len(gap_analysis_response.skill_gaps)} gaps identified")
        
        # Step 3: Market Intelligence
        step_start = datetime.now()
        logger.info(f"Step 3: Market Intelligence for {target_role.title}")
        
        # Get market intelligence agent
        market_agent = orchestrator.agents.get("market_intelligence")
        if not market_agent:
            raise HTTPException(
                status_code=500,
                detail="Market intelligence service not available"
            )
        
        # Get real-time market data
        market_data = await market_agent.get_real_time_job_market_data(
            technical_role=target_role.title,
            skills=[skill.name for skill in cv_analysis_response.extracted_skills[:10]],  # Top 10 skills
            location=target_role.location or "Remote"
        )
        
        market_intelligence_time = (datetime.now() - step_start).total_seconds()
        execution_log["timing"]["market_intelligence"] = market_intelligence_time
        execution_log["steps_completed"].append("market_intelligence")
        
        # Create Market Intelligence Response
        market_intelligence_response = MarketIntelligenceResponse(
            role=target_role.title,
            location=target_role.location or "Remote",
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
        
        logger.info(f"Market Intelligence completed in {market_intelligence_time:.2f}s - {market_intelligence_response.total_job_listings} jobs analyzed")
        
        # Step 4: Report Data Preparation
        step_start = datetime.now()
        logger.info("Step 4: Report Data Preparation")
        
        # Prepare comprehensive report data
        report_data = {
            "executive_summary": {
                "candidate_name": cv_analysis_response.personal_info.get("name", "Unknown"),
                "target_role": target_role.title,
                "overall_match_score": gap_analysis_response.overall_match_score,
                "readiness_timeline": gap_analysis_response.readiness_timeline,
                "total_skills_analyzed": len(cv_analysis_response.extracted_skills),
                "skill_gaps_identified": len(gap_analysis_response.skill_gaps),
                "market_opportunities": market_intelligence_response.total_job_listings
            },
            "skills_analysis": {
                "current_skills": [skill.dict() for skill in cv_analysis_response.extracted_skills],
                "skill_gaps": [gap.dict() for gap in gap_analysis_response.skill_gaps],
                "strengths": [skill.dict() for skill in gap_analysis_response.strengths],
                "priority_skills": gap_analysis_response.priority_skills
            },
            "market_analysis": {
                "job_market_overview": market_intelligence_response.dict(),
                "salary_insights": market_intelligence_response.salary_analysis,
                "demand_trends": market_intelligence_response.market_trends,
                "location_analysis": market_intelligence_response.location_distribution
            },
            "recommendations": {
                "learning_path": [rec.dict() for rec in gap_analysis_response.learning_recommendations],
                "priority_actions": gap_analysis_response.priority_skills[:5],  # Top 5 priorities
                "market_insights": [insight.dict() for insight in gap_analysis_response.market_insights]
            },
            "charts_data": {
                "skills_radar": {
                    "labels": [skill.name for skill in cv_analysis_response.extracted_skills[:10]],
                    "current_levels": [skill.level.value for skill in cv_analysis_response.extracted_skills[:10]],
                    "required_levels": ["advanced"] * len(cv_analysis_response.extracted_skills[:10])
                },
                "gap_severity": {
                    "high": len([g for g in gap_analysis_response.skill_gaps if g.gap_severity == "high"]),
                    "medium": len([g for g in gap_analysis_response.skill_gaps if g.gap_severity == "medium"]),
                    "low": len([g for g in gap_analysis_response.skill_gaps if g.gap_severity == "low"])
                },
                "market_demand": market_intelligence_response.skill_demand
            }
        }
        
        report_prep_time = (datetime.now() - step_start).total_seconds()
        execution_log["timing"]["report_preparation"] = report_prep_time
        execution_log["steps_completed"].append("report_data_preparation")
        
        # Final execution summary
        total_time = (datetime.now() - start_time).total_seconds()
        execution_log["timing"]["total_execution"] = total_time
        execution_log["end_time"] = datetime.now().isoformat()
        execution_log["success"] = True
        
        logger.info(f"Full system test {test_id} completed successfully in {total_time:.2f}s")
        
        return FullTestResponse(
            test_id=test_id,
            cv_analysis=cv_analysis_response,
            gap_analysis=gap_analysis_response,
            market_intelligence=market_intelligence_response,
            report_data=report_data,
            execution_summary=execution_log,
            timestamp=datetime.now()
        )
        
    except Exception as e:
        total_time = (datetime.now() - start_time).total_seconds()
        execution_log["timing"]["total_execution"] = total_time
        execution_log["end_time"] = datetime.now().isoformat()
        execution_log["success"] = False
        execution_log["error"] = str(e)
        
        logger.error(f"Full system test {test_id} failed after {total_time:.2f}s: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Full system test failed: {str(e)}"
        )
