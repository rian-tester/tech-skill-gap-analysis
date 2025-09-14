"""
Skill Analyzer Service - Lightweight Facade
Delegates to LLM Skill Analyzer for heavy processing
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

# Import the advanced LLM analyzer
try:
    from .llm_skill_analyzer import LLMSkillAnalyzer
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False
    LLMSkillAnalyzer = None

logger = logging.getLogger(__name__)


class SkillAnalyzer:
    """
    Lightweight skill analyzer that delegates to LLM analyzer
    Falls back to basic pattern matching if LLM unavailable
    """
    
    def __init__(self):
        """Initialize the skill analyzer"""
        # Try to initialize LLM analyzer
        self.llm_analyzer = None
        if LLM_AVAILABLE:
            try:
                self.llm_analyzer = LLMSkillAnalyzer()
                logger.info("LLM Skill Analyzer initialized")
            except Exception as e:
                logger.warning(f"LLM analyzer failed to initialize: {e}")
                
        # Basic skill categories for fallback
        self.basic_skills = {
            "game_development": ["Unity", "Unreal Engine", "C#", "Game Development"],
            "programming": ["Python", "JavaScript", "Java", "C++", "TypeScript"],
            "web_frameworks": ["React", "Angular", "Vue.js", "Django", "Flask"],
            "cloud": ["AWS", "Azure", "GCP", "Docker", "Kubernetes"],
            "databases": ["MySQL", "PostgreSQL", "MongoDB", "Redis"],
            "tools": ["Git", "Jenkins", "Docker", "Linux"]
        }
        
        logger.info("Skill Analyzer initialized")
    
    async def extract_skills(self, cv_content: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract skills from CV content
        Delegates to LLM analyzer or falls back to basic extraction
        """
        try:
            # Try LLM analyzer first
            if self.llm_analyzer:
                logger.info("Using LLM-based skill extraction")
                return await self.llm_analyzer.extract_skills_from_cv(cv_content)
            
            # Fallback to basic extraction
            logger.info("Using basic pattern-based extraction")
            return await self._basic_extraction(cv_content)
            
        except Exception as e:
            logger.error(f"Skill extraction failed: {str(e)}")
            return []
    
    async def analyze_skill_gaps(self, current_skills: List[Dict], required_skills: List[str]) -> List[Dict[str, Any]]:
        """
        Analyze gaps between current and required skills
        """
        try:
            # Try LLM analyzer first
            if self.llm_analyzer:
                return await self.llm_analyzer.analyze_skill_gaps(current_skills, required_skills)
            
            # Basic gap analysis
            return await self._basic_gap_analysis(current_skills, required_skills)
            
        except Exception as e:
            logger.error(f"Skill gap analysis failed: {str(e)}")
            return []
    
    async def _basic_extraction(self, cv_content: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Basic skill extraction using pattern matching"""
        skills = []
        
        # Extract text content
        text_content = ""
        if 'experience' in cv_content:
            for exp in cv_content['experience']:
                text_content += exp.get('description', '') + " "
        if 'skills' in cv_content:
            text_content += str(cv_content['skills']) + " "
        
        text_lower = text_content.lower()
        
        # Find skills using basic pattern matching
        for category, skill_list in self.basic_skills.items():
            for skill in skill_list:
                if skill.lower() in text_lower:
                    skills.append({
                        "name": skill,
                        "level": "intermediate",  # Default level
                        "years_experience": 2.0,  # Default years
                        "category": category.replace("_", " ").title(),
                        "confidence_score": 0.7,  # Basic confidence
                        "extraction_method": "pattern_matching"
                    })
        
        return skills
    
    async def _basic_gap_analysis(self, current_skills: List[Dict], required_skills: List[str]) -> List[Dict[str, Any]]:
        """Basic skill gap analysis"""
        gaps = []
        current_skill_names = {skill.get('name', '').lower() for skill in current_skills}
        
        for required_skill in required_skills:
            if required_skill.lower() not in current_skill_names:
                gaps.append({
                    "skill_name": required_skill,
                    "current_level": None,
                    "required_level": "intermediate",
                    "gap_severity": "medium",
                    "priority": 3,
                    "estimated_learning_time": "3-6 months"
                })
        
        return gaps
