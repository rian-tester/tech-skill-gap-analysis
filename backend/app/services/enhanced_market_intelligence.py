"""
Enhanced Market Intelligence Service - Clean Final Version
Focused on real-time job scraping with AI enhancement and vector storage
Keeps under 400 lines following file management guidelines
"""

import logging
import json
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import hashlib

# Vector storage and AI with fallback handling
try:
    from langchain_community.vectorstores import FAISS
    from langchain_openai import OpenAIEmbeddings, ChatOpenAI
    from langchain.docstore.document import Document
    VECTOR_STORAGE_AVAILABLE = True
except ImportError:
    FAISS = OpenAIEmbeddings = ChatOpenAI = Document = None
    VECTOR_STORAGE_AVAILABLE = False

# Base services
from .jsearch_job_scraper import JSearchJobScraper

logger = logging.getLogger(__name__)


class EnhancedMarketIntelligence:
    """
    Standalone enhanced market intelligence with real-time scraping and AI analysis
    No longer depends on base MarketIntelligence class - self-contained
    """
    
    def __init__(self, openai_api_key: str = None):
        """Initialize enhanced market intelligence"""
        # Initialize core properties directly
        self.cache = {}
        self.cache_ttl = timedelta(hours=6)
        
        # Check feature availability
        self.vector_storage_enabled = VECTOR_STORAGE_AVAILABLE
        self.job_scraper = JSearchJobScraper()
        
        # Initialize AI components if available
        if VECTOR_STORAGE_AVAILABLE:
            self.embeddings = OpenAIEmbeddings()
            self.chat_model = ChatOpenAI(model="gpt-4", temperature=0.1)
        else:
            self.embeddings = None
            self.chat_model = None
            logger.warning("Vector storage not available - using basic functionality")
        
        self.vector_store = None
        self.scraped_cache = {}
        self.cache_ttl = timedelta(hours=6)
        
        logger.info("Enhanced Market Intelligence initialized")
    
    async def initialize_vector_store(self):
        """Initialize vector store for caching analysis results"""
        try:
            if not self.vector_storage_enabled:
                logger.warning("Vector storage not available - skipping initialization")
                return
                
            initial_docs = [Document(page_content="Market intelligence initialized", metadata={"type": "system"})]
            self.vector_store = FAISS.from_documents(initial_docs, self.embeddings)
            logger.info("Vector store initialized")
        except Exception as e:
            logger.error(f"Vector store initialization failed: {str(e)}")
            self.vector_storage_enabled = False
    
    async def get_real_time_job_market_data(self, 
                                          technical_role: str, 
                                          skills: List[str] = None,
                                          location: str = "Remote") -> Dict[str, Any]:
        """Get real-time job market data using focused scraper"""
        try:
            # Initialize vector store if needed
            if not self.vector_store and self.vector_storage_enabled:
                await self.initialize_vector_store()
            
            # Check cache first
            cache_key = self._generate_cache_key(technical_role, skills, location)
            if self._is_cache_valid(cache_key):
                logger.info(f"Returning cached data for {technical_role}")
                return self.scraped_cache[cache_key]["data"]
            
            logger.info(f"Getting fresh market data for {technical_role} in {location}")
            
            # Use focused job scraper
            market_analysis = await self.job_scraper.scrape_job_market(technical_role, location)
            
            # Add target skills analysis if provided
            if skills:
                market_analysis["target_skills_analysis"] = self._analyze_target_skills(
                    market_analysis.get("skill_demand", {}), skills
                )
            
            # Enhance with AI insights if available
            if self.vector_storage_enabled and self.chat_model and market_analysis.get("total_job_listings", 0) > 0:
                try:
                    ai_insights = await self._get_ai_insights(market_analysis, technical_role, skills)
                    market_analysis["ai_insights"] = ai_insights
                except Exception as e:
                    logger.warning(f"AI insights failed: {str(e)}")
                    market_analysis["ai_insights"] = {"error": "AI analysis unavailable"}
            else:
                market_analysis["ai_insights"] = {
                    "analysis": "Enhanced AI analysis not available",
                    "market_demand_temperature": "medium",
                    "fallback": True
                }
            
            # Store in vector database if available
            if self.vector_storage_enabled and self.vector_store:
                await self._store_analysis_in_vector_db(market_analysis, technical_role, skills, location)
            
            # Cache the results
            self.scraped_cache[cache_key] = {
                "data": market_analysis,
                "timestamp": datetime.now(),
                "expires_at": datetime.now() + self.cache_ttl
            }
            
            return market_analysis
            
        except Exception as e:
            logger.error(f"Real-time market data failed: {str(e)}")
            return await self._get_fallback_market_data(technical_role, skills, location)
    
    def _analyze_target_skills(self, skill_demand: Dict[str, Any], target_skills: List[str]) -> Dict[str, Any]:
        """Analyze how target skills perform in the market"""
        target_analysis = {}
        top_skills = skill_demand.get("top_skills", {})
        
        for skill in target_skills:
            if skill in top_skills:
                target_analysis[skill] = top_skills[skill]
            else:
                target_analysis[skill] = {
                    "mentions": 0,
                    "percentage": 0,
                    "demand_level": "not_found"
                }
        
        return target_analysis
    
    async def _get_ai_insights(self, analysis: Dict[str, Any], role: str, target_skills: List[str] = None) -> Dict[str, Any]:
        """Generate AI insights from market analysis"""
        try:
            total_jobs = analysis.get('total_job_listings', 0)
            top_skills = list(analysis.get('skill_demand', {}).get('top_skills', {}).keys())[:5]
            salary_info = analysis.get('salary_analysis', {})
            
            prompt = f"""
            Analyze this job market data for {role} positions:
            
            Market Summary:
            - Total jobs found: {total_jobs}
            - Top demanded skills: {', '.join(top_skills)}
            - Salary range: {salary_info.get('min_salary', 'N/A')} - {salary_info.get('max_salary', 'N/A')}
            - Target skills: {', '.join(target_skills) if target_skills else 'N/A'}
            
            Provide brief insights on:
            1. Market demand (hot/warm/cool)
            2. Skill recommendations
            3. Salary competitiveness
            4. Career advice
            
            Keep response concise and actionable.
            """
            
            response = await self.chat_model.ainvoke([{"role": "user", "content": prompt}])
            
            return {
                "analysis": response.content,
                "market_demand_temperature": "hot" if total_jobs > 10 else "warm" if total_jobs > 5 else "cool",
                "total_jobs_analyzed": total_jobs,
                "format": "text"
            }
            
        except Exception as e:
            logger.error(f"AI insights generation failed: {str(e)}")
            return {"error": "AI analysis failed", "fallback": "Static analysis used"}
    
    async def _store_analysis_in_vector_db(self, analysis: Dict[str, Any], role: str, skills: List[str], location: str):
        """Store market analysis in vector database"""
        try:
            if not self.vector_store:
                return
            
            content = f"""
            Market Analysis: {role} in {location}
            Skills: {', '.join(skills) if skills else 'General'}
            Jobs Found: {analysis.get('total_job_listings', 0)}
            Top Skills: {', '.join(list(analysis.get('skill_demand', {}).get('top_skills', {}).keys())[:5])}
            Salary Range: {analysis.get('salary_analysis', {}).get('average_salary', 'N/A')}
            AI Insights: {analysis.get('ai_insights', {}).get('analysis', 'N/A')[:200]}
            """
            
            metadata = {
                "type": "market_analysis",
                "role": role,
                "location": location,
                "skills": skills or [],
                "timestamp": datetime.now().isoformat(),
                "total_jobs": analysis.get('total_job_listings', 0)
            }
            
            doc = Document(page_content=content, metadata=metadata)
            self.vector_store.add_documents([doc])
            
            logger.info(f"Stored analysis for {role} in vector database")
            
        except Exception as e:
            logger.error(f"Failed to store in vector database: {str(e)}")
    
    async def search_similar_market_data(self, role: str, skills: List[str], location: str) -> List[Dict[str, Any]]:
        """Search for similar market analyses in vector database"""
        try:
            if not self.vector_storage_enabled or not self.vector_store:
                logger.warning("Vector search not available")
                return []
            
            query = f"Market analysis {role} {location} {' '.join(skills) if skills else ''}"
            similar_docs = self.vector_store.similarity_search(query, k=3)
            
            results = []
            for doc in similar_docs:
                results.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "relevance": "high"
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Vector search failed: {str(e)}")
            return []
    
    async def get_industry_trends(self, role: str) -> Dict[str, Any]:
        """Get industry trends using real-time data and AI analysis"""
        try:
            # Get real-time market data
            market_data = await self.get_real_time_job_market_data(role)
            
            # Generate AI-powered trends analysis if available
            if self.vector_storage_enabled and self.chat_model:
                trends_prompt = f"""
                Based on current job market data for {role}, analyze industry trends:
                
                Current Data:
                - Active job listings: {market_data.get('total_job_listings', 0)}
                - Top skills: {list(market_data.get('skill_demand', {}).get('top_skills', {}).keys())[:5]}
                
                Provide analysis on:
                1. Industry growth trajectory
                2. Technology adoption trends
                3. Remote work impact
                4. Future skill requirements
                
                Focus on actionable insights for professionals.
                """
                
                trends_response = await self.chat_model.ainvoke([{"role": "user", "content": trends_prompt}])
                
                return {
                    "role": role,
                    "industry_trends": trends_response.content,
                    "market_data_summary": {
                        "total_jobs": market_data.get('total_job_listings', 0),
                        "top_skills": list(market_data.get('skill_demand', {}).get('top_skills', {}).keys())[:5],
                        "salary_range": market_data.get('salary_analysis', {})
                    },
                    "data_freshness": "real_time",
                    "analysis_timestamp": datetime.now().isoformat()
                }
            else:
                # Fallback when no AI available
                return {
                    "role": role,
                    "industry_trends": "AI analysis unavailable. Real-time market data is the primary source for insights.",
                    "market_data_summary": {
                        "total_jobs": market_data.get('total_job_listings', 0),
                        "top_skills": list(market_data.get('skill_demand', {}).get('top_skills', {}).keys())[:5],
                        "salary_range": market_data.get('salary_analysis', {})
                    },
                    "data_freshness": "real_time_only",
                    "analysis_timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Industry trends analysis failed: {str(e)}")
            return await super().get_learning_trends()
    
    async def _get_fallback_market_data(self, role: str, skills: List[str], location: str) -> Dict[str, Any]:
        """Minimal fallback when scraping fails - no mock data"""
        logger.info(f"Using minimal fallback for {role}")
        
        return {
            "role": role,
            "location": location,
            "total_job_listings": 0,
            "salary_analysis": {
                "min_salary": None,
                "max_salary": None,
                "average_salary": None,
                "median_salary": None,
                "sample_size": 0,
                "note": "No salary data available"
            },
            "skill_demand": {
                "top_skills": {},
                "total_unique_skills": 0,
                "target_skills_analysis": self._analyze_target_skills({}, skills) if skills else {}
            },
            "location_distribution": {"top_locations": {}, "remote_percentage": 0},
            "ai_insights": {
                "analysis": "Real-time scraping unavailable. Please check your connection and try again.",
                "market_demand_temperature": "unknown",
                "fallback": True
            },
            "data_freshness": "no_data",
            "last_updated": datetime.now().isoformat(),
            "note": "No market data available - scraping failed"
        }
    
    def _generate_cache_key(self, role: str, skills: List[str], location: str) -> str:
        """Generate cache key for market data"""
        key_data = f"{role}_{location}_{','.join(sorted(skills) if skills else [])}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cached data is still valid"""
        if cache_key not in self.scraped_cache:
            return False
        
        cache_entry = self.scraped_cache[cache_key]
        return datetime.now() < cache_entry["expires_at"]
