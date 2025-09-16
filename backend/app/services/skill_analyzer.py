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
                return await self.llm_analyzer.extract_skills_llm(cv_content)
            
            # Fallback to basic extraction
            logger.info("Using basic pattern-based extraction")
            return await self._basic_extraction(cv_content)
            
        except Exception as e:
            logger.error(f"Skill extraction failed: {str(e)}")
            return []
    
    async def analyze_skill_gaps(self, current_skills: List[Dict], required_skills: List[str], target_role: str = "Software Engineer") -> List[Dict[str, Any]]:
        """
        Analyze gaps between current and required skills
        """
        try:
            # Try LLM analyzer first
            if self.llm_analyzer:
                logger.info("Using LLM-based skill gap analysis")
                llm_result = await self.llm_analyzer.analyze_skill_gaps_llm(current_skills, target_role, required_skills)
                
                # Extract gaps from LLM result
                if 'gaps_analysis' in llm_result:
                    gaps_data = llm_result['gaps_analysis']
                    skill_gaps = []
                    
                    # Process missing skills
                    missing_skills = gaps_data.get('missing_skills', [])
                    for skill in missing_skills:
                        if isinstance(skill, str):
                            skill_name = skill
                            priority = 3
                        else:
                            skill_name = skill.get('skill', skill.get('name', str(skill)))
                            priority = skill.get('priority', 3)
                        
                        # Convert string priority to integer
                        priority = self._convert_priority_to_int(priority)
                        
                        skill_gaps.append({
                            "skill_name": skill_name,
                            "current_level": None,
                            "required_level": "intermediate",
                            "gap_severity": "high",
                            "priority": priority,
                            "estimated_learning_time": "3-6 months",
                            "gap_type": "missing"
                        })
                    
                    # Process skills needing improvement
                    improvement_needed = gaps_data.get('improvement_needed', [])
                    for skill in improvement_needed:
                        if isinstance(skill, str):
                            skill_name = skill
                            current_level = "beginner"
                        else:
                            skill_name = skill.get('skill', skill.get('name', str(skill)))
                            current_level = skill.get('current_level', 'beginner')
                        
                        skill_gaps.append({
                            "skill_name": skill_name,
                            "current_level": current_level,
                            "required_level": "advanced",
                            "gap_severity": "medium",
                            "priority": 2,
                            "estimated_learning_time": "2-4 months",
                            "gap_type": "improvement"
                        })
                    
                    logger.info(f"LLM gap analysis found {len(skill_gaps)} gaps")
                    return skill_gaps
                
                # If LLM result doesn't have expected structure, fall back
                logger.warning("LLM result missing gaps_analysis structure, falling back to basic analysis")
            
            # Basic gap analysis
            logger.info("Using basic gap analysis")
            return await self._basic_gap_analysis(current_skills, required_skills)
            
        except Exception as e:
            logger.error(f"Skill gap analysis failed: {str(e)}")
            # Return basic analysis as fallback
            return await self._basic_gap_analysis(current_skills, required_skills)
    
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
        """Enhanced basic skill gap analysis"""
        gaps = []
        
        # Create lowercase mapping of current skills for better matching
        current_skill_map = {}
        for skill in current_skills:
            skill_name = skill.get('name', '').lower().strip()
            if skill_name:
                current_skill_map[skill_name] = skill
        
        # Also check for partial matches (e.g., "Python" vs "Python (PyQt/PySide)")
        def find_skill_match(required_skill):
            required_lower = required_skill.lower().strip()
            
            # Exact match
            if required_lower in current_skill_map:
                return current_skill_map[required_lower]
            
            # Partial match - check if required skill is contained in any current skill
            for current_name, current_skill in current_skill_map.items():
                if required_lower in current_name or current_name in required_lower:
                    return current_skill
            
            return None
        
        for required_skill in required_skills:
            required_clean = required_skill.strip().strip('"\'')  # Remove quotes
            if not required_clean:
                continue
                
            matched_skill = find_skill_match(required_clean)
            
            if matched_skill is None:
                # Skill completely missing
                severity = "high" if required_clean.lower() in ['python', 'javascript', 'react', 'aws', 'docker', 'kubernetes'] else "medium"
                gaps.append({
                    "skill_name": required_clean,
                    "current_level": None,
                    "required_level": "intermediate",
                    "gap_severity": severity,
                    "priority": 4 if severity == "high" else 3,
                    "estimated_learning_time": "4-8 months" if severity == "high" else "2-4 months",
                    "gap_type": "missing",
                    "recommendation": f"Learn {required_clean} from scratch"
                })
            else:
                # Skill exists but may need improvement
                current_level = matched_skill.get('level', 'beginner')
                years_exp = matched_skill.get('years_experience', 0)
                
                # Determine if improvement is needed
                needs_improvement = False
                gap_severity = "low"
                required_level = "intermediate"
                
                if current_level == "beginner" or years_exp < 2:
                    needs_improvement = True
                    gap_severity = "medium"
                    required_level = "intermediate"
                elif current_level == "intermediate" and years_exp < 3:
                    needs_improvement = True
                    gap_severity = "low"
                    required_level = "advanced"
                
                if needs_improvement:
                    gaps.append({
                        "skill_name": required_clean,
                        "current_level": current_level,
                        "required_level": required_level,
                        "gap_severity": gap_severity,
                        "priority": 2 if gap_severity == "medium" else 1,
                        "estimated_learning_time": "2-3 months" if gap_severity == "medium" else "1-2 months",
                        "gap_type": "improvement",
                        "recommendation": f"Advance {required_clean} from {current_level} to {required_level} level"
                    })
        
        logger.info(f"Basic gap analysis identified {len(gaps)} skill gaps")
        return gaps
    
    def _convert_priority_to_int(self, priority) -> int:
        """
        Convert priority from string or other types to integer (1-5 scale)
        """
        if isinstance(priority, int):
            # Ensure it's within valid range
            return max(1, min(5, priority))
        
        if isinstance(priority, str):
            priority_lower = priority.lower().strip()
            if priority_lower in ['high', 'critical', 'urgent']:
                return 1
            elif priority_lower in ['medium', 'moderate', 'normal']:
                return 3
            elif priority_lower in ['low', 'minor', 'optional']:
                return 5
            else:
                # Try to parse as integer
                try:
                    return max(1, min(5, int(priority_lower)))
                except ValueError:
                    return 3  # Default to medium priority
        
        # Default fallback
        return 3
