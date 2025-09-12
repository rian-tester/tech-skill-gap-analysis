"""
Skill Analyzer Service for AI-powered skill extraction and analysis
"""

import logging
from typing import Dict, Any, List
import re

logger = logging.getLogger(__name__)


class SkillAnalyzer:
    """
    AI-powered service for analyzing and extracting skills from CV content
    """
    
    def __init__(self):
        """Initialize the skill analyzer"""
        self.skill_categories = {
            "programming_languages": ["Python", "JavaScript", "Java", "C++", "C#", "Go", "Rust"],
            "frameworks": ["React", "Angular", "Vue.js", "Django", "Flask", "Spring", "Express"],
            "databases": ["MySQL", "PostgreSQL", "MongoDB", "Redis", "Elasticsearch"],
            "cloud_platforms": ["AWS", "Azure", "GCP", "Docker", "Kubernetes"],
            "tools": ["Git", "Jenkins", "Terraform", "Ansible"]
        }
        logger.info("Skill Analyzer initialized")
    
    async def extract_skills(self, cv_content: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract skills from CV content using AI analysis
        """
        try:
            raw_text = cv_content.get("raw_text", "")
            skills_section = cv_content.get("sections", {}).get("skills", "")
            
            # In a real implementation, you would use:
            # - OpenAI API for advanced skill extraction
            # - NLP models for skill classification
            # - Machine learning for proficiency level estimation
            
            extracted_skills = []
            
            # Simple pattern matching for demo (replace with AI in production)
            all_skills = []
            for category, skills in self.skill_categories.items():
                all_skills.extend(skills)
            
            for skill in all_skills:
                if skill.lower() in raw_text.lower() or skill.lower() in skills_section.lower():
                    # Estimate proficiency level (mock implementation)
                    years_exp = self._estimate_experience_years(raw_text, skill)
                    level = self._determine_skill_level(years_exp)
                    confidence = self._calculate_confidence(raw_text, skill)
                    
                    extracted_skills.append({
                        "name": skill,
                        "level": level,
                        "years_experience": years_exp,
                        "category": self._get_skill_category(skill),
                        "confidence_score": confidence
                    })
            
            return extracted_skills
            
        except Exception as e:
            logger.error(f"Skill extraction failed: {str(e)}")
            raise
    
    def _estimate_experience_years(self, text: str, skill: str) -> float:
        """
        Estimate years of experience with a skill (mock implementation)
        """
        # In production, use AI to analyze context and extract experience
        # Mock: return random value between 1-7 years
        import random
        return round(random.uniform(1.0, 7.0), 1)
    
    def _determine_skill_level(self, years_exp: float) -> str:
        """
        Determine skill level based on years of experience
        """
        if years_exp < 1:
            return "beginner"
        elif years_exp < 3:
            return "intermediate"
        elif years_exp < 5:
            return "advanced"
        else:
            return "expert"
    
    def _calculate_confidence(self, text: str, skill: str) -> float:
        """
        Calculate confidence score for skill extraction
        """
        # Mock implementation - in production, use NLP confidence scores
        import random
        return round(random.uniform(0.7, 0.99), 2)
    
    def _get_skill_category(self, skill: str) -> str:
        """
        Get the category for a specific skill
        """
        for category, skills in self.skill_categories.items():
            if skill in skills:
                return category.replace("_", " ").title()
        return "Other"
    
    async def analyze_skill_gaps(self, current_skills: List[Dict], required_skills: List[str]) -> List[Dict[str, Any]]:
        """
        Analyze gaps between current and required skills
        """
        try:
            current_skill_names = [skill["name"].lower() for skill in current_skills]
            gaps = []
            
            for required_skill in required_skills:
                if required_skill.lower() not in current_skill_names:
                    # This is a missing skill
                    gaps.append({
                        "skill_name": required_skill,
                        "current_level": None,
                        "required_level": "intermediate",  # Default assumption
                        "gap_severity": "high",
                        "priority": self._calculate_priority(required_skill),
                        "estimated_learning_time": self._estimate_learning_time(required_skill)
                    })
                else:
                    # Check if current level meets requirements
                    current_skill = next(s for s in current_skills if s["name"].lower() == required_skill.lower())
                    if self._needs_improvement(current_skill):
                        gaps.append({
                            "skill_name": required_skill,
                            "current_level": current_skill["level"],
                            "required_level": "advanced",
                            "gap_severity": "medium",
                            "priority": self._calculate_priority(required_skill),
                            "estimated_learning_time": self._estimate_improvement_time(current_skill)
                        })
            
            return gaps
            
        except Exception as e:
            logger.error(f"Skill gap analysis failed: {str(e)}")
            raise
    
    def _calculate_priority(self, skill: str) -> int:
        """
        Calculate learning priority for a skill (1-5 scale)
        """
        # In production, base this on market demand, job requirements, etc.
        high_priority_skills = ["Python", "JavaScript", "React", "AWS", "Docker"]
        if skill in high_priority_skills:
            return 1
        return 3
    
    def _estimate_learning_time(self, skill: str) -> str:
        """
        Estimate time to learn a new skill
        """
        # Mock implementation - in production, use ML models
        time_estimates = {
            "Python": "3-6 months",
            "JavaScript": "2-4 months",
            "React": "2-3 months",
            "AWS": "4-8 months",
            "Docker": "1-3 months"
        }
        return time_estimates.get(skill, "3-6 months")
    
    def _needs_improvement(self, skill: Dict[str, Any]) -> bool:
        """
        Determine if a skill needs improvement
        """
        # Simple rule: if skill level is beginner or intermediate, suggest improvement
        return skill["level"] in ["beginner", "intermediate"]
    
    def _estimate_improvement_time(self, skill: Dict[str, Any]) -> str:
        """
        Estimate time to improve an existing skill
        """
        if skill["level"] == "beginner":
            return "2-4 months"
        elif skill["level"] == "intermediate":
            return "1-3 months"
        return "1-2 months"
