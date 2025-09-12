"""
Skill Analyzer Service for AI-powered skill extraction and analysis
"""

import logging
from typing import Dict, Any, List, Optional
import re
import json
from datetime import datetime
import asyncio

# AI and NLP libraries
try:
    import openai
except ImportError:
    openai = None

# Import LLM analyzer
try:
    from .llm_skill_analyzer import LLMSkillAnalyzer
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False

logger = logging.getLogger(__name__)


class SkillAnalyzer:
    """
    AI-powered service for analyzing and extracting skills from CV content
    """
    
    def __init__(self):
        """Initialize the skill analyzer"""
        # Initialize LLM analyzer if available
        self.llm_analyzer = None
        if LLM_AVAILABLE:
            try:
                self.llm_analyzer = LLMSkillAnalyzer()
                logger.info("LLM Skill Analyzer initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize LLM analyzer: {e}")
                
        self.skill_categories = {
            "game_development": [
                "Unreal Engine", "Unity Engine", "Unity 3D", "Godot", "CryEngine", 
                "Source Engine", "Game Development", "3D Graphics Programming",
                "Shader Programming", "Gameplay Programming", "Game AI", "Physics Simulation",
                "Animation Systems", "Audio Programming", "VR Development", "AR Development",
                "Unreal Blueprint", "DirectX", "OpenGL", "Vulkan", "Metal", "WebGL",
                "Niagara VFX", "Unity Animation", "Unity Physics", "Unreal Animation Blueprint"
            ],
            "programming_languages": [
                "Python", "JavaScript", "Java", "C++", "C#", "Go", "Rust", "TypeScript",
                "PHP", "Ruby", "Swift", "Kotlin", "Scala", "R", "MATLAB", "Perl",
                "Objective-C", "Dart", "C", "Assembly", "COBOL", "Fortran", "Lua", "GDScript"
            ],
            "web_frameworks": [
                "React", "Angular", "Vue.js", "Django", "Flask", "Spring", "Express",
                "Next.js", "Nuxt.js", "Laravel", "Ruby on Rails", "ASP.NET", "FastAPI",
                "Svelte", "Ember.js", "Backbone.js", "jQuery", "Node.js"
            ],
            "mobile_development": [
                "React Native", "Flutter", "iOS", "Android", "Xamarin",
                "Ionic", "Cordova", "Unity", "Swift UI", "Jetpack Compose",
                "ARKit", "ARCore", "Core ML", "ML Kit", "Unity Mobile", "Unreal Mobile"
            ],
            "networking_integration": [
                "WebSocket", "Socket.io", "HTTP", "HTTPS", "REST API", "GraphQL",
                "TCP/UDP", "Network Programming", "Real-time Communication",
                "Server Integration", "API Integration", "Microservices"
            ],
            "databases": [
                "MySQL", "PostgreSQL", "MongoDB", "Redis", "Elasticsearch",
                "SQLite", "Oracle", "SQL Server", "MariaDB", "Cassandra",
                "DynamoDB", "Neo4j", "InfluxDB", "CouchDB"
            ],
            "cloud_platforms": [
                "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Terraform",
                "CloudFormation", "Ansible", "Jenkins", "GitLab CI", "GitHub Actions",
                "Heroku", "Vercel", "Netlify", "DigitalOcean"
            ],
            "data_science": [
                "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch",
                "Scikit-learn", "Pandas", "NumPy", "Jupyter", "Apache Spark",
                "Hadoop", "Tableau", "Power BI", "Apache Kafka", "Airflow"
            ],
            "devops_tools": [
                "Git", "Jenkins", "Docker", "Kubernetes", "Terraform", "Ansible",
                "Prometheus", "Grafana", "ELK Stack", "Nagios", "Splunk", "Perforce"
            ],
            "design_tools": [
                "Figma", "Adobe XD", "Sketch", "Photoshop", "Illustrator",
                "InVision", "Principle", "Framer", "Zeplin", "Blender", "Maya", "3ds Max"
            ],
            "soft_skills": [
                "Leadership", "Team Management", "Project Management", "Communication",
                "Problem Solving", "Critical Thinking", "Agile", "Scrum", "Kanban",
                "Mentoring", "Technical Writing", "Cross-functional Collaboration"
            ]
        }
        
        # Experience level mapping
        self.experience_keywords = {
            "expert": ["expert", "senior", "lead", "architect", "principal", "staff", "10+ years", "15+ years"],
            "advanced": ["advanced", "senior", "experienced", "5+ years", "7+ years", "8+ years"],
            "intermediate": ["intermediate", "mid-level", "3+ years", "4+ years", "5 years"],
            "beginner": ["beginner", "junior", "entry", "1 year", "2 years", "new to"]
        }
        
        logger.info("Skill Analyzer initialized")
    
    async def extract_skills(self, cv_content: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract skills from CV content using AI analysis
        """
        try:
            # Try LLM-powered extraction first
            if self.llm_analyzer:
                logger.info("Using LLM-powered skill extraction")
                try:
                    llm_skills = await self.llm_analyzer.extract_skills_llm(cv_content)
                    if llm_skills:
                        logger.info(f"LLM extracted {len(llm_skills)} skills")
                        return llm_skills
                except Exception as e:
                    logger.warning(f"LLM extraction failed, falling back to pattern matching: {e}")
            
            # Fallback to pattern-based extraction
            logger.info("Using pattern-based skill extraction")
            raw_text = cv_content.get("raw_text", "")
            skills_section = cv_content.get("sections", {}).get("skills", "")
            experience_section = cv_content.get("sections", {}).get("experience", "")
            
            # Combine AI extraction with pattern matching
            ai_skills = await self._ai_skill_extraction(raw_text)
            pattern_skills = await self._pattern_based_extraction(raw_text, skills_section)
            
            # Merge and deduplicate skills
            all_skills = self._merge_skill_lists(ai_skills, pattern_skills)
            
            # Enhance with experience analysis
            enhanced_skills = await self._enhance_skills_with_experience(all_skills, experience_section, raw_text)
            
            return enhanced_skills
            
        except Exception as e:
            logger.error(f"Skill extraction failed: {str(e)}")
            raise
    
    async def _ai_skill_extraction(self, text: str) -> List[Dict[str, Any]]:
        """Use AI to extract skills from CV text"""
        if not openai or not hasattr(openai, 'ChatCompletion'):
            logger.warning("OpenAI not available, using pattern-based extraction")
            return []
        
        try:
            prompt = f"""
            Analyze the following CV/Resume text and extract ALL technical and professional skills.
            
            For each skill found, provide:
            1. Skill name (standardized)
            2. Proficiency level (beginner/intermediate/advanced/expert)
            3. Years of experience (estimate based on context)
            4. Category (programming, framework, database, cloud, etc.)
            5. Confidence score (0.0-1.0)
            
            Return ONLY a valid JSON array of skill objects.
            
            CV Text:
            {text[:3000]}  # Limit text to avoid token limits
            
            Response format:
            [
                {{
                    "name": "Python",
                    "level": "advanced",
                    "years_experience": 5.0,
                    "category": "Programming Language", 
                    "confidence_score": 0.95,
                    "evidence": "5+ years Python development experience"
                }}
            ]
            """
            
            # Use OpenAI API (mock for now since we don't have API key)
            # In production, replace with actual OpenAI call
            response = await self._mock_openai_response(text)
            return response
            
        except Exception as e:
            logger.error(f"AI skill extraction failed: {str(e)}")
            return []
    
    async def _mock_openai_response(self, text: str) -> List[Dict[str, Any]]:
        """Mock OpenAI response for development"""
        await asyncio.sleep(0.1)  # Simulate API call
        
        # Extract skills using pattern matching as fallback
        skills = []
        text_lower = text.lower()
        
        for category, skill_list in self.skill_categories.items():
            for skill in skill_list:
                if skill.lower() in text_lower:
                    years_exp = self._estimate_experience_years(text, skill)
                    level = self._determine_skill_level(years_exp)
                    confidence = self._calculate_confidence(text, skill)
                    
                    skills.append({
                        "name": skill,
                        "level": level,
                        "years_experience": years_exp,
                        "category": category.replace("_", " ").title(),
                        "confidence_score": confidence,
                        "evidence": f"Mentioned in CV content"
                    })
        
        return skills
    
    async def _pattern_based_extraction(self, text: str, skills_section: str) -> List[Dict[str, Any]]:
        """Extract skills using pattern matching"""
        skills = []
        combined_text = text + " " + skills_section
        text_lower = combined_text.lower()
        
        for category, skill_list in self.skill_categories.items():
            for skill in skill_list:
                if self._skill_mentioned(skill, text_lower):
                    years_exp = self._estimate_experience_years(combined_text, skill)
                    level = self._determine_skill_level(years_exp)
                    confidence = self._calculate_confidence(combined_text, skill)
                    
                    skills.append({
                        "name": skill,
                        "level": level,
                        "years_experience": years_exp,
                        "category": category.replace("_", " ").title(),
                        "confidence_score": confidence,
                        "extraction_method": "pattern_matching"
                    })
        
        return skills
    
    def _skill_mentioned(self, skill: str, text: str) -> bool:
        """Check if skill is mentioned in text with improved pattern matching"""
        import re
        
        skill_lower = skill.lower()
        
        # For very short skills (1-2 characters), require word boundaries
        if len(skill_lower) <= 2:
            pattern = r'\b' + re.escape(skill_lower) + r'\b'
            return bool(re.search(pattern, text, re.IGNORECASE))
        
        # For compound skills like "Unreal Engine", match the full phrase
        if ' ' in skill_lower:
            # Allow some flexibility in spacing and punctuation
            skill_pattern = re.escape(skill_lower).replace(r'\ ', r'[\s\-_]*')
            pattern = r'\b' + skill_pattern + r'\b'
            return bool(re.search(pattern, text, re.IGNORECASE))
        
        # For single words, use word boundaries but allow variations
        pattern = r'\b' + re.escape(skill_lower) + r's?\b'  # Allow plural forms
        if re.search(pattern, text, re.IGNORECASE):
            return True
        
        # Handle common variations (e.g., "react.js" vs "react")
        skill_variations = [
            skill_lower.replace(".", ""),
            skill_lower.replace(".js", ""),
            skill_lower.replace(" ", ""),
            skill_lower.replace("-", "")
        ]
        
        for variation in skill_variations:
            if len(variation) > 2:  # Avoid very short variations
                pattern = r'\b' + re.escape(variation) + r's?\b'
                if re.search(pattern, text, re.IGNORECASE):
                    return True
        
        return False
    
    def _merge_skill_lists(self, ai_skills: List[Dict], pattern_skills: List[Dict]) -> List[Dict[str, Any]]:
        """Merge skills from different extraction methods"""
        merged_skills = {}
        
        # Add AI skills first (higher priority)
        for skill in ai_skills:
            key = skill["name"].lower()
            merged_skills[key] = skill
        
        # Add pattern skills if not already present
        for skill in pattern_skills:
            key = skill["name"].lower()
            if key not in merged_skills:
                merged_skills[key] = skill
            else:
                # Merge confidence scores
                existing = merged_skills[key]
                existing["confidence_score"] = max(
                    existing.get("confidence_score", 0),
                    skill.get("confidence_score", 0)
                )
        
        return list(merged_skills.values())
    
    async def _enhance_skills_with_experience(self, skills: List[Dict], experience_text: str, full_text: str) -> List[Dict[str, Any]]:
        """Enhance skills with experience analysis"""
        enhanced_skills = []
        
        for skill in skills:
            enhanced_skill = skill.copy()
            
            # Analyze experience context
            context = self._find_skill_context(skill["name"], experience_text + " " + full_text)
            if context:
                enhanced_skill["context"] = context
                
                # Re-evaluate experience based on context
                context_years = self._extract_years_from_context(context)
                if context_years > enhanced_skill.get("years_experience", 0):
                    enhanced_skill["years_experience"] = context_years
                    enhanced_skill["level"] = self._determine_skill_level(context_years)
            
            enhanced_skills.append(enhanced_skill)
        
        return enhanced_skills
    
    def _find_skill_context(self, skill_name: str, text: str) -> Optional[str]:
        """Find context around skill mentions"""
        skill_lower = skill_name.lower()
        text_lower = text.lower()
        
        # Find skill mention and extract surrounding context
        skill_index = text_lower.find(skill_lower)
        if skill_index != -1:
            start = max(0, skill_index - 100)
            end = min(len(text), skill_index + len(skill_lower) + 100)
            return text[start:end].strip()
        
        return None
    
    def _extract_years_from_context(self, context: str) -> float:
        """Extract years of experience from context"""
        # Look for patterns like "5 years", "3+ years", etc.
        year_patterns = [
            r'(\d+)\+?\s*years?',
            r'(\d+)\+?\s*yrs?',
            r'over\s+(\d+)\s*years?',
            r'more than\s+(\d+)\s*years?'
        ]
        
        for pattern in year_patterns:
            match = re.search(pattern, context, re.IGNORECASE)
            if match:
                return float(match.group(1))
        
        return 0.0
    
    def _estimate_experience_years(self, text: str, skill: str) -> float:
        """Estimate years of experience with a skill"""
        skill_context = self._find_skill_context(skill, text)
        
        if skill_context:
            context_years = self._extract_years_from_context(skill_context)
            if context_years > 0:
                return context_years
        
        # Check for experience level keywords
        text_lower = text.lower()
        for level, keywords in self.experience_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    if level == "expert":
                        return 8.0
                    elif level == "advanced":
                        return 5.0
                    elif level == "intermediate":
                        return 3.0
                    elif level == "beginner":
                        return 1.0
        
        # Default estimation based on CV length and skill mentions
        skill_mentions = text_lower.count(skill.lower())
        if skill_mentions >= 5:
            return 4.0
        elif skill_mentions >= 3:
            return 2.5
        else:
            return 1.5
    
    def _determine_skill_level(self, years_exp: float) -> str:
        """Determine skill level based on years of experience"""
        if years_exp >= 7:
            return "expert"
        elif years_exp >= 4:
            return "advanced"
        elif years_exp >= 2:
            return "intermediate"
        else:
            return "beginner"
    
    def _calculate_confidence(self, text: str, skill: str) -> float:
        """Calculate confidence score for skill extraction"""
        text_lower = text.lower()
        skill_lower = skill.lower()
        
        confidence = 0.5  # Base confidence
        
        # Increase confidence based on various factors
        skill_mentions = text_lower.count(skill_lower)
        confidence += min(skill_mentions * 0.1, 0.3)  # More mentions = higher confidence
        
        # Check if skill appears in skills section
        if "skill" in text_lower and skill_lower in text_lower:
            confidence += 0.2
        
        # Check for experience context
        context = self._find_skill_context(skill, text)
        if context and any(word in context.lower() for word in ["experience", "years", "project", "developed"]):
            confidence += 0.15
        
        # Cap at 0.99
        return min(confidence, 0.99)
    
    def _get_skill_category(self, skill: str) -> str:
        """Get the category for a specific skill"""
        for category, skills in self.skill_categories.items():
            if skill in skills:
                return category.replace("_", " ").title()
        return "Other"
    
    async def analyze_skill_gaps(self, current_skills: List[Dict], required_skills: List[str]) -> List[Dict[str, Any]]:
        """Analyze gaps between current and required skills"""
        try:
            current_skill_names = {skill["name"].lower(): skill for skill in current_skills}
            gaps = []
            
            for required_skill in required_skills:
                required_lower = required_skill.lower()
                
                if required_lower not in current_skill_names:
                    # Missing skill completely
                    gaps.append({
                        "skill_name": required_skill,
                        "current_level": None,
                        "required_level": "intermediate",
                        "gap_severity": self._calculate_gap_severity(None, "intermediate"),
                        "priority": self._calculate_priority(required_skill),
                        "estimated_learning_time": self._estimate_learning_time(required_skill),
                        "gap_type": "missing"
                    })
                else:
                    # Check if current level meets requirements
                    current_skill = current_skill_names[required_lower]
                    required_level = self._determine_required_level(required_skill)
                    
                    if self._needs_improvement(current_skill, required_level):
                        gaps.append({
                            "skill_name": required_skill,
                            "current_level": current_skill["level"],
                            "required_level": required_level,
                            "gap_severity": self._calculate_gap_severity(current_skill["level"], required_level),
                            "priority": self._calculate_priority(required_skill),
                            "estimated_learning_time": self._estimate_improvement_time(current_skill, required_level),
                            "gap_type": "improvement_needed"
                        })
            
            return sorted(gaps, key=lambda x: x["priority"])
            
        except Exception as e:
            logger.error(f"Skill gap analysis failed: {str(e)}")
            raise
    
    def _determine_required_level(self, skill: str) -> str:
        """Determine required skill level based on skill type"""
        # Core technical skills usually require higher proficiency
        high_priority_skills = ["Python", "JavaScript", "React", "AWS", "Docker", "Kubernetes"]
        
        if skill in high_priority_skills:
            return "advanced"
        else:
            return "intermediate"
    
    def _calculate_gap_severity(self, current_level: Optional[str], required_level: str) -> str:
        """Calculate gap severity"""
        level_order = ["beginner", "intermediate", "advanced", "expert"]
        
        if current_level is None:
            return "high"
        
        current_index = level_order.index(current_level) if current_level in level_order else 0
        required_index = level_order.index(required_level) if required_level in level_order else 1
        
        gap = required_index - current_index
        
        if gap >= 2:
            return "high"
        elif gap == 1:
            return "medium"
        else:
            return "low"
    
    def _calculate_priority(self, skill: str) -> int:
        """Calculate learning priority for a skill (1-5 scale, 1 = highest priority)"""
        high_priority_skills = [
            "Python", "JavaScript", "React", "AWS", "Docker", "Kubernetes",
            "Machine Learning", "Data Science", "Cloud Computing"
        ]
        
        medium_priority_skills = [
            "SQL", "Git", "Linux", "API Development", "Testing",
            "Node.js", "Angular", "Vue.js"
        ]
        
        if skill in high_priority_skills:
            return 1
        elif skill in medium_priority_skills:
            return 2
        else:
            return 3
    
    def _estimate_learning_time(self, skill: str) -> str:
        """Estimate time to learn a new skill"""
        learning_time_map = {
            "Python": "3-6 months",
            "JavaScript": "2-4 months", 
            "React": "2-3 months",
            "Angular": "3-4 months",
            "AWS": "4-8 months",
            "Docker": "1-3 months",
            "Kubernetes": "4-6 months",
            "Machine Learning": "6-12 months",
            "Data Science": "6-12 months",
            "SQL": "1-2 months",
            "Git": "1-2 weeks",
            "Linux": "2-4 months"
        }
        
        return learning_time_map.get(skill, "3-6 months")
    
    def _needs_improvement(self, skill: Dict[str, Any], required_level: str) -> bool:
        """Determine if a skill needs improvement"""
        level_order = ["beginner", "intermediate", "advanced", "expert"]
        
        current_level = skill.get("level", "beginner")
        current_index = level_order.index(current_level) if current_level in level_order else 0
        required_index = level_order.index(required_level) if required_level in level_order else 1
        
        return current_index < required_index
    
    def _estimate_improvement_time(self, skill: Dict[str, Any], required_level: str) -> str:
        """Estimate time to improve an existing skill"""
        current_level = skill.get("level", "beginner")
        
        if current_level == "beginner" and required_level in ["advanced", "expert"]:
            return "4-8 months"
        elif current_level == "beginner" and required_level == "intermediate":
            return "2-4 months"
        elif current_level == "intermediate" and required_level in ["advanced", "expert"]:
            return "2-6 months"
        elif current_level == "advanced" and required_level == "expert":
            return "3-12 months"
        else:
            return "1-3 months"
