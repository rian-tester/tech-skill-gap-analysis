"""
Pydantic models for skill gap analysis requests and responses
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum


class AnalysisType(str, Enum):
    """Types of analysis available"""
    BASIC = "basic"
    COMPREHENSIVE = "comprehensive"
    DETAILED = "detailed"


class SkillLevel(str, Enum):
    """Skill proficiency levels"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class JobRole(BaseModel):
    """Job role information"""
    title: str = Field(..., description="Job title", example="Senior Full Stack Developer")
    company: Optional[str] = Field(None, description="Company name", example="Tech Corp")
    location: Optional[str] = Field(None, description="Job location", example="San Francisco, CA")
    description: Optional[str] = Field(None, description="Job description")
    required_skills: List[str] = Field(default=[], description="Required skills", example=["Python", "React", "AWS"])
    preferred_skills: List[str] = Field(default=[], description="Preferred skills", example=["Docker", "Kubernetes"])
    experience_years: Optional[int] = Field(None, description="Required years of experience", example=5)


class Skill(BaseModel):
    """Individual skill representation"""
    name: str = Field(..., description="Skill name", example="Python")
    level: SkillLevel = Field(..., description="Proficiency level")
    years_experience: Optional[float] = Field(None, description="Years of experience", example=3.5)
    category: Optional[str] = Field(None, description="Skill category", example="Programming Language")
    confidence_score: Optional[float] = Field(None, ge=0, le=1, description="Confidence score (0-1)")


class CVAnalysisRequest(BaseModel):
    """Request for CV analysis"""
    analysis_type: AnalysisType = Field(default=AnalysisType.COMPREHENSIVE, description="Type of analysis to perform")
    include_recommendations: bool = Field(default=True, description="Include skill improvement recommendations")
    target_role: Optional[JobRole] = Field(None, description="Target job role for gap analysis")


class CVAnalysisResponse(BaseModel):
    """Response from CV analysis"""
    analysis_id: str = Field(..., description="Unique analysis ID")
    extracted_skills: List[Skill] = Field(..., description="Skills extracted from CV")
    personal_info: Dict[str, Any] = Field(..., description="Personal information extracted")
    experience_summary: str = Field(..., description="Summary of work experience")
    education_summary: str = Field(..., description="Summary of education")
    timestamp: datetime = Field(..., description="Analysis timestamp")


class SkillGap(BaseModel):
    """Skill gap information"""
    skill_name: str = Field(..., description="Name of the skill", example="Kubernetes")
    current_level: Optional[SkillLevel] = Field(None, description="Current proficiency level")
    required_level: SkillLevel = Field(..., description="Required proficiency level")
    gap_severity: str = Field(..., description="Gap severity", example="high")
    priority: int = Field(..., ge=1, le=5, description="Learning priority (1-5)")
    estimated_learning_time: Optional[str] = Field(None, description="Estimated time to bridge gap", example="3-6 months")


class LearningRecommendation(BaseModel):
    """Learning recommendation for skill development"""
    skill_name: str = Field(..., description="Skill to develop")
    recommendation_type: str = Field(..., description="Type of recommendation", example="course")
    title: str = Field(..., description="Resource title")
    provider: Optional[str] = Field(None, description="Learning provider", example="Coursera")
    url: Optional[str] = Field(None, description="Resource URL")
    duration: Optional[str] = Field(None, description="Estimated duration", example="4 weeks")
    difficulty: Optional[str] = Field(None, description="Difficulty level", example="intermediate")
    rating: Optional[float] = Field(None, ge=0, le=5, description="Rating (0-5)")
    cost: Optional[str] = Field(None, description="Cost information", example="Free")


class MarketInsight(BaseModel):
    """Market intelligence data"""
    skill_name: str = Field(..., description="Skill name")
    demand_level: str = Field(..., description="Market demand level", example="high")
    average_salary: Optional[float] = Field(None, description="Average salary for this skill")
    growth_trend: str = Field(..., description="Growth trend", example="increasing")
    job_postings_count: Optional[int] = Field(None, description="Number of job postings mentioning this skill")
    geographic_demand: Optional[Dict[str, Any]] = Field(None, description="Geographic demand distribution")


class GapAnalysisRequest(BaseModel):
    """Request for skill gap analysis"""
    cv_analysis_id: Optional[str] = Field(None, description="Previous CV analysis ID to use")
    target_role: JobRole = Field(..., description="Target job role for gap analysis")
    current_skills: Optional[List[Dict[str, Any]]] = Field(None, description="Current skills (optional, will use CV data if not provided)")
    analysis_type: AnalysisType = Field(default=AnalysisType.COMPREHENSIVE, description="Type of analysis")
    include_market_insights: bool = Field(default=True, description="Include market intelligence data")
    include_learning_recommendations: bool = Field(default=True, description="Include learning recommendations")


class GapAnalysisResponse(BaseModel):
    """Response from gap analysis"""
    analysis_id: str = Field(..., description="Unique analysis ID")
    target_role: JobRole = Field(..., description="Target job role")
    skill_gaps: List[SkillGap] = Field(..., description="Identified skill gaps")
    strengths: List[Skill] = Field(..., description="Candidate's strengths")
    learning_recommendations: List[LearningRecommendation] = Field(..., description="Learning recommendations")
    market_insights: List[MarketInsight] = Field(..., description="Market intelligence data")
    overall_match_score: float = Field(..., ge=0, le=1, description="Overall role match score (0-1)")
    readiness_timeline: str = Field(..., description="Estimated timeline to be job-ready", example="6-12 months")
    priority_skills: List[str] = Field(..., description="Top priority skills to develop")
    timestamp: datetime = Field(..., description="Analysis timestamp")


class ReportRequest(BaseModel):
    """Request for report generation"""
    analysis_id: str = Field(..., description="Analysis ID to generate report for")
    report_format: str = Field(default="pdf", description="Report format", example="pdf")
    include_charts: bool = Field(default=True, description="Include charts and visualizations")
    include_recommendations: bool = Field(default=True, description="Include detailed recommendations")


class ReportResponse(BaseModel):
    """Response for report generation"""
    report_id: str = Field(..., description="Unique report ID")
    download_url: str = Field(..., description="URL to download the report")
    file_size: int = Field(..., description="Report file size in bytes")
    generated_at: datetime = Field(..., description="Report generation timestamp")


class HealthCheck(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status", example="healthy")
    timestamp: datetime = Field(..., description="Check timestamp")
    version: str = Field(..., description="API version", example="1.0.0")
    services: Dict[str, str] = Field(..., description="Status of individual services")


class ErrorResponse(BaseModel):
    """Error response model"""
    error_code: str = Field(..., description="Error code", example="VALIDATION_ERROR")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    timestamp: datetime = Field(..., description="Error timestamp")


class SuccessResponse(BaseModel):
    """Generic success response"""
    message: str = Field(..., description="Success message")
    data: Optional[Dict[str, Any]] = Field(None, description="Response data")
    timestamp: datetime = Field(..., description="Response timestamp")


class MarketIntelligenceRequest(BaseModel):
    """Request for real-time market intelligence"""
    technical_role: str = Field(..., description="Technical role to analyze", example="Software Engineer")
    skills: Optional[List[str]] = Field(None, description="Specific skills to analyze", example=["Python", "React", "AWS"])
    location: str = Field(default="Remote", description="Job location", example="San Francisco, CA")
    include_salary_analysis: bool = Field(default=True, description="Include salary analysis")
    include_trends: bool = Field(default=True, description="Include industry trends")


class MarketIntelligenceResponse(BaseModel):
    """Response from market intelligence analysis"""
    role: str = Field(..., description="Analyzed technical role")
    location: str = Field(..., description="Job location")
    total_job_listings: int = Field(..., description="Total job listings found")
    salary_analysis: Dict[str, Any] = Field(..., description="Salary analysis data")
    skill_demand: Dict[str, Any] = Field(..., description="Skill demand analysis")
    location_distribution: Dict[str, Any] = Field(..., description="Geographic distribution")
    ai_insights: Dict[str, Any] = Field(..., description="AI-generated market insights")
    market_trends: Dict[str, Any] = Field(..., description="Current market trends")
    data_freshness: str = Field(..., description="Data freshness indicator", example="real_time")
    last_updated: datetime = Field(..., description="Last update timestamp")
    similar_analyses: Optional[List[Dict[str, Any]]] = Field(None, description="Similar market analyses from vector storage")


class FullTestRequest(BaseModel):
    """Request for full system test including CV upload, gap analysis, and market intelligence"""
    target_role: JobRole = Field(..., description="Target job role for comprehensive analysis")
    analysis_type: AnalysisType = Field(default=AnalysisType.COMPREHENSIVE, description="Type of analysis to perform")
    include_market_insights: bool = Field(default=True, description="Include market intelligence data")
    include_learning_recommendations: bool = Field(default=True, description="Include learning recommendations")


class FullTestResponse(BaseModel):
    """Comprehensive response from full system test"""
    test_id: str = Field(..., description="Unique test execution ID")
    cv_analysis: CVAnalysisResponse = Field(..., description="Complete CV analysis results")
    gap_analysis: GapAnalysisResponse = Field(..., description="Complete gap analysis results")
    market_intelligence: MarketIntelligenceResponse = Field(..., description="Real-time market intelligence")
    report_data: Dict[str, Any] = Field(..., description="Pre-formatted data ready for report generation")
    execution_summary: Dict[str, Any] = Field(..., description="Summary of test execution and timing")
    timestamp: datetime = Field(..., description="Full test completion timestamp")
