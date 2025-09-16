"""
Advanced LLM-Powered Skill Analyzer using LangChain + FAISS
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
import json
import os
import pickle
from datetime import datetime
import asyncio

# LangChain imports
try:
    from langchain_openai import OpenAIEmbeddings, ChatOpenAI
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from langchain_community.vectorstores import FAISS
    from langchain.schema import Document
    from langchain.prompts import ChatPromptTemplate
    from langchain.output_parsers import PydanticOutputParser
    from langchain.chains import LLMChain
    from pydantic import BaseModel, Field
except ImportError as e:
    logging.warning(f"LangChain dependencies not available: {e}")
    # Fallback imports
    OpenAIEmbeddings = None
    ChatOpenAI = None

from ..core.config import settings

logger = logging.getLogger(__name__)


class SkillExtraction(BaseModel):
    """Pydantic model for skill extraction output"""
    skills: List[Dict[str, Any]] = Field(description="List of extracted skills with metadata")
    confidence_score: float = Field(description="Overall confidence in extraction quality")
    extraction_notes: str = Field(description="Notes about the extraction process")


class LLMSkillAnalyzer:
    """
    Advanced skill analyzer using LangChain, OpenAI, and FAISS vector store
    """
    
    def __init__(self):
        """Initialize the LLM skill analyzer"""
        self.embeddings = None
        self.llm = None
        self.skill_vectorstore = None
        self.cv_vectorstore = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", ".", "!", "?", ",", " ", ""]
        )
        self.skill_database = self._load_comprehensive_skill_database()
        self._initialize_models()
        logger.info("LLM Skill Analyzer initialized")
    
    def _initialize_models(self):
        """Initialize LangChain models"""
        try:
            if not settings.openai_api_key:
                logger.warning("OpenAI API key not found, using fallback methods")
                return
            
            self.embeddings = OpenAIEmbeddings(
                openai_api_key=settings.openai_api_key,
                model="text-embedding-3-small"
            )
            
            self.llm = ChatOpenAI(
                openai_api_key=settings.openai_api_key,
                model="gpt-4o-mini",  # Cost-effective model
                temperature=0.1,
                max_tokens=2000
            )
            
            # Initialize skill vector store
            self._setup_skill_vectorstore()
            
        except Exception as e:
            logger.error(f"Failed to initialize LangChain models: {e}")
    
    def _load_comprehensive_skill_database(self) -> Dict[str, List[str]]:
        """Load comprehensive skill database with categories"""
        return {
            "game_development": [
                "Unreal Engine", "Unity Engine", "Godot", "CryEngine", "Source Engine",
                "Game Development", "3D Graphics Programming", "Shader Programming",
                "Gameplay Programming", "Game AI", "Physics Simulation",
                "Animation Systems", "Audio Programming", "VR Development", "AR Development",
                "Unity 3D", "Unreal Blueprint", "C++ Game Development", "C# Game Development",
                "DirectX", "OpenGL", "Vulkan", "Metal", "WebGL"
            ],
            "programming_languages": [
                "C++", "C#", "Python", "JavaScript", "TypeScript", "Java", "Go", "Rust",
                "C", "Swift", "Kotlin", "Scala", "R", "MATLAB", "Lua", "GDScript",
                "HLSL", "GLSL", "Assembly", "Objective-C", "Dart", "PHP", "Ruby"
            ],
            "mobile_development": [
                "iOS Development", "Android Development", "React Native", "Flutter",
                "Xamarin", "Swift UI", "UIKit", "Jetpack Compose", "ARKit", "ARCore",
                "Core ML", "ML Kit", "Unity Mobile", "Unreal Mobile", "Ionic", "Cordova"
            ],
            "web_technologies": [
                "React", "Angular", "Vue.js", "Next.js", "Nuxt.js", "Svelte",
                "Express.js", "Node.js", "Django", "Flask", "FastAPI", "Spring Boot",
                "Laravel", "Ruby on Rails", "ASP.NET", "GraphQL", "REST API",
                "WebSocket", "Socket.io", "WebRTC"
            ],
            "ar_vr_technologies": [
                "ARKit", "ARCore", "Vuforia", "8th Wall", "Spark AR", "Lens Studio",
                "OpenXR", "WebXR", "Oculus SDK", "SteamVR", "Mixed Reality Toolkit",
                "Unity XR", "Unreal VR", "Hand Tracking", "Eye Tracking"
            ],
            "ai_ml": [
                "Machine Learning", "Deep Learning", "Computer Vision", "Natural Language Processing",
                "TensorFlow", "PyTorch", "Scikit-learn", "OpenCV", "YOLO", "GPT",
                "LangChain", "LlamaIndex", "Hugging Face", "MLOps", "ONNX"
            ],
            "cloud_devops": [
                "AWS", "Azure", "Google Cloud", "Docker", "Kubernetes", "Terraform",
                "Jenkins", "GitLab CI", "GitHub Actions", "Ansible", "Chef", "Puppet"
            ],
            "databases": [
                "PostgreSQL", "MySQL", "MongoDB", "Redis", "Elasticsearch",
                "SQLite", "DynamoDB", "Cassandra", "Neo4j", "InfluxDB"
            ],
            "networking_protocols": [
                "WebSocket", "HTTP/HTTPS", "TCP/UDP", "REST", "GraphQL", "gRPC",
                "MQTT", "Socket Programming", "Network Security", "VPN"
            ],
            "development_tools": [
                "Git", "GitHub", "GitLab", "Perforce", "Visual Studio", "VS Code",
                "JetBrains", "Xcode", "Android Studio", "Blender", "Maya", "3ds Max"
            ],
            "project_management": [
                "Agile", "Scrum", "Kanban", "Jira", "Trello", "Asana", "Notion",
                "Project Management", "Team Leadership", "Technical Writing"
            ],
            "soft_skills": [
                "Leadership", "Communication", "Problem Solving", "Critical Thinking",
                "Team Collaboration", "Mentoring", "Public Speaking", "Technical Writing",
                "Cross-functional Collaboration", "Stakeholder Management"
            ]
        }
    
    def _setup_skill_vectorstore(self):
        """Setup FAISS vector store with skill database"""
        try:
            if not self.embeddings:
                return
            
            # Flatten skill database into documents
            skill_docs = []
            for category, skills in self.skill_database.items():
                for skill in skills:
                    # Create rich context for each skill
                    context = f"Skill: {skill}\nCategory: {category}\nDomain: {category.replace('_', ' ').title()}"
                    skill_docs.append(Document(
                        page_content=context,
                        metadata={
                            "skill_name": skill,
                            "category": category,
                            "normalized_name": skill.lower().replace(" ", "_")
                        }
                    ))
            
            # Create FAISS vector store
            self.skill_vectorstore = FAISS.from_documents(skill_docs, self.embeddings)
            logger.info(f"Skill vector store created with {len(skill_docs)} skills")
            
        except Exception as e:
            logger.error(f"Failed to setup skill vector store: {e}")
    
    async def extract_skills_llm(self, cv_content: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract skills using advanced LLM analysis with vector similarity
        """
        try:
            if not self.llm or not self.embeddings:
                logger.warning("LLM not available, falling back to pattern matching")
                return await self._fallback_skill_extraction(cv_content)
            
            raw_text = cv_content.get("raw_text", "")
            
            # Step 1: Create CV vector store for semantic search
            cv_vectorstore = await self._create_cv_vectorstore(raw_text)
            
            # Step 2: Use vector similarity to find relevant skills
            relevant_skills = await self._find_relevant_skills_vector(raw_text)
            
            # Step 3: Use LLM for detailed skill extraction
            extracted_skills = await self._llm_skill_extraction(raw_text, relevant_skills)
            
            # Step 4: Post-process and validate
            validated_skills = await self._validate_and_enhance_skills(extracted_skills, raw_text)
            
            return validated_skills
            
        except Exception as e:
            logger.error(f"LLM skill extraction failed: {str(e)}")
            return await self._fallback_skill_extraction(cv_content)
    
    async def _create_cv_vectorstore(self, text: str) -> Optional[FAISS]:
        """Create vector store from CV text for semantic search"""
        try:
            # Split CV text into chunks
            chunks = self.text_splitter.split_text(text)
            documents = [Document(page_content=chunk) for chunk in chunks]
            
            # Create vector store
            cv_vectorstore = FAISS.from_documents(documents, self.embeddings)
            return cv_vectorstore
            
        except Exception as e:
            logger.error(f"Failed to create CV vector store: {e}")
            return None
    
    async def _find_relevant_skills_vector(self, cv_text: str) -> List[str]:
        """Use vector similarity to find potentially relevant skills"""
        try:
            if not self.skill_vectorstore:
                return []
            
            # Search for skills similar to CV content
            search_results = self.skill_vectorstore.similarity_search(
                cv_text[:2000],  # Limit text length
                k=50  # Get top 50 potentially relevant skills
            )
            
            # Extract skill names from results
            relevant_skills = []
            for doc in search_results:
                skill_name = doc.metadata.get("skill_name")
                if skill_name and skill_name not in relevant_skills:
                    relevant_skills.append(skill_name)
            
            logger.info(f"Found {len(relevant_skills)} potentially relevant skills via vector search")
            return relevant_skills
            
        except Exception as e:
            logger.error(f"Vector skill search failed: {e}")
            return []
    
    async def _llm_skill_extraction(self, cv_text: str, candidate_skills: List[str]) -> List[Dict[str, Any]]:
        """Use LLM to extract and analyze skills from CV"""
        try:
            # Create output parser
            parser = PydanticOutputParser(pydantic_object=SkillExtraction)
            
            # Create prompt template
            prompt = ChatPromptTemplate.from_template("""
You are an expert technical recruiter analyzing a CV/Resume. Your task is to extract ALL relevant technical and professional skills from the CV text.

CV TEXT:
{cv_text}

CANDIDATE SKILLS TO CONSIDER (from vector similarity search):
{candidate_skills}

INSTRUCTIONS:
1. Carefully read the CV text and identify ALL technical skills, tools, frameworks, languages, and technologies mentioned
2. For each skill found, provide:
   - name: Exact skill name (standardized)
   - level: proficiency level (beginner/intermediate/advanced/expert) based on context
   - years_experience: estimated years of experience with this skill
   - category: technical category (e.g., "Game Development", "Programming Languages", "Mobile Development")
   - confidence_score: confidence in detection (0.0-1.0)
   - evidence: specific text from CV that mentions this skill
   - context: how the skill was used or mentioned

3. Be very precise - only include skills that are explicitly mentioned or clearly implied
4. Pay special attention to:
   - Programming languages (C++, C#, Python, etc.)
   - Game engines (Unreal Engine, Unity)
   - Frameworks and libraries
   - Development tools and platforms
   - Project management methodologies
   - Soft skills demonstrated through experience

5. Estimate experience levels based on:
   - Job titles and seniority level
   - Project complexity and scope
   - Years in positions using those skills
   - Specific achievements or responsibilities

IMPORTANT: Only extract skills that are actually present in the CV. Do not hallucinate or infer skills not mentioned.

{format_instructions}
""")
            
            # Format the prompt
            formatted_prompt = prompt.format(
                cv_text=cv_text[:4000],  # Limit to avoid token limits
                candidate_skills=candidate_skills[:30],  # Limit candidate skills
                format_instructions=parser.get_format_instructions()
            )
            
            # Call LLM
            response = await self.llm.ainvoke([{"role": "user", "content": formatted_prompt}])
            
            # Parse response
            skill_extraction = parser.parse(response.content)
            
            return skill_extraction.skills
            
        except Exception as e:
            logger.error(f"LLM skill extraction failed: {e}")
            return []
    
    async def _validate_and_enhance_skills(self, skills: List[Dict[str, Any]], cv_text: str) -> List[Dict[str, Any]]:
        """Validate and enhance extracted skills"""
        validated_skills = []
        
        for skill in skills:
            try:
                # Validate required fields
                if not skill.get("name") or not skill.get("category"):
                    continue
                
                # Ensure proper data types
                skill["confidence_score"] = float(skill.get("confidence_score", 0.5))
                skill["years_experience"] = float(skill.get("years_experience", 1.0))
                skill["level"] = skill.get("level", "intermediate").lower()
                
                # Add timestamp
                skill["extracted_at"] = datetime.now().isoformat()
                skill["extraction_method"] = "llm_vector_search"
                
                # Validate confidence score
                if skill["confidence_score"] < 0.3:
                    logger.debug(f"Skipping low-confidence skill: {skill['name']}")
                    continue
                
                validated_skills.append(skill)
                
            except Exception as e:
                logger.warning(f"Failed to validate skill {skill}: {e}")
                continue
        
        return validated_skills
    
    async def _fallback_skill_extraction(self, cv_content: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Fallback method when LLM is not available"""
        logger.info("Using fallback skill extraction method")
        
        raw_text = cv_content.get("raw_text", "").lower()
        fallback_skills = []
        
        # Use simple but accurate pattern matching
        for category, skills in self.skill_database.items():
            for skill in skills:
                skill_lower = skill.lower()
                
                # More precise matching - avoid false positives
                if self._precise_skill_match(skill_lower, raw_text):
                    confidence = self._calculate_match_confidence(skill_lower, raw_text)
                    
                    if confidence > 0.5:  # Only high-confidence matches
                        fallback_skills.append({
                            "name": skill,
                            "level": "intermediate",  # Conservative default
                            "years_experience": 2.0,  # Conservative default
                            "category": category.replace("_", " ").title(),
                            "confidence_score": confidence,
                            "extraction_method": "pattern_matching_enhanced"
                        })
        
        return fallback_skills
    
    def _precise_skill_match(self, skill: str, text: str) -> bool:
        """More precise skill matching to avoid false positives"""
        import re
        
        # For single character skills, require word boundaries
        if len(skill) <= 2:
            pattern = r'\b' + re.escape(skill) + r'\b'
            return bool(re.search(pattern, text, re.IGNORECASE))
        
        # For longer skills, use word boundaries but allow some flexibility
        skill_escaped = re.escape(skill)
        pattern = r'\b' + skill_escaped.replace(r'\ ', r'[\s\-_]*') + r'\b'
        
        return bool(re.search(pattern, text, re.IGNORECASE))
    
    def _calculate_match_confidence(self, skill: str, text: str) -> float:
        """Calculate confidence score for skill match"""
        mentions = text.count(skill)
        base_confidence = 0.6
        
        # Increase confidence based on mentions
        mention_bonus = min(mentions * 0.1, 0.3)
        
        # Check for context words that increase confidence
        context_words = ["experience", "developed", "using", "with", "in", "expertise", "skilled"]
        context_bonus = 0.0
        
        for word in context_words:
            if word in text and skill in text:
                context_bonus += 0.05
        
        return min(base_confidence + mention_bonus + context_bonus, 0.95)
    
    async def analyze_skill_gaps_llm(self, current_skills: List[Dict], target_role: str, required_skills: List[str]) -> Dict[str, Any]:
        """Use LLM for intelligent skill gap analysis"""
        try:
            if not self.llm:
                return await self._fallback_gap_analysis(current_skills, required_skills)
            
            # Create prompt for gap analysis
            prompt = ChatPromptTemplate.from_template("""
You are a senior technical recruiter conducting a skill gap analysis.

CURRENT SKILLS:
{current_skills}

TARGET ROLE: {target_role}

REQUIRED SKILLS FOR ROLE:
{required_skills}

Analyze the skill gaps and provide:

1. MISSING SKILLS: Skills completely absent from current skillset
2. SKILLS NEEDING IMPROVEMENT: Current skills below required level
3. TRANSFERABLE SKILLS: Current skills that transfer well to the target role
4. LEARNING RECOMMENDATIONS: Prioritized list of skills to develop
5. ESTIMATED TIMELINE: Realistic timeline to bridge the gaps

Provide practical, actionable recommendations based on the candidate's background.

Format your response as JSON with the following structure:
{{
    "gaps_analysis": {{
        "missing_skills": [list of missing skills with priority as integer 1-5 where 1=high, 3=medium, 5=low],
        "improvement_needed": [skills needing level improvement],
        "transferable_skills": [skills that transfer well],
        "learning_path": [prioritized learning recommendations],
        "timeline_estimate": "realistic timeframe",
        "readiness_score": "percentage ready for role",
        "recommendations": [specific actionable advice]
    }}
}}
""")
            
            # Format and call LLM
            formatted_prompt = prompt.format(
                current_skills=json.dumps(current_skills[:20], indent=2),
                target_role=target_role,
                required_skills=required_skills
            )
            
            response = await self.llm.ainvoke([{"role": "user", "content": formatted_prompt}])
            
            # Parse JSON response with robust error handling
            try:
                # Clean the response content
                content = response.content.strip()
                
                # Try to extract JSON if wrapped in markdown
                if "```json" in content:
                    start = content.find("```json") + 7
                    end = content.find("```", start)
                    if end != -1:
                        content = content[start:end].strip()
                elif "```" in content:
                    start = content.find("```") + 3
                    end = content.find("```", start)
                    if end != -1:
                        content = content[start:end].strip()
                
                # Parse JSON
                gap_analysis = json.loads(content)
                return gap_analysis
                
            except (json.JSONDecodeError, KeyError) as parse_error:
                logger.error(f"JSON parsing failed: {parse_error}. Raw content: {response.content[:200]}")
                # Fall back to basic analysis
                return await self._fallback_gap_analysis(current_skills, required_skills)
            
        except Exception as e:
            logger.error(f"LLM gap analysis failed: {e}")
            return await self._fallback_gap_analysis(current_skills, required_skills)
    
    async def _fallback_gap_analysis(self, current_skills: List[Dict], required_skills: List[str]) -> Dict[str, Any]:
        """Fallback gap analysis method"""
        current_skill_names = {skill["name"].lower() for skill in current_skills}
        missing_skills = [skill for skill in required_skills if skill.lower() not in current_skill_names]
        
        return {
            "gaps_analysis": {
                "missing_skills": missing_skills,
                "improvement_needed": [],
                "transferable_skills": [skill["name"] for skill in current_skills[:5]],
                "learning_path": missing_skills[:5],
                "timeline_estimate": "6-12 months",
                "readiness_score": "60%",
                "recommendations": ["Focus on missing core skills", "Build portfolio projects"]
            }
        }
