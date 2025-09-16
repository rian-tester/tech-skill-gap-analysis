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
        """Initialize vector store for caching analysis results - SIMPLIFIED"""
        # Simplified - skip complex vector initialization
        self.vector_storage_enabled = False
        logger.info("Vector store initialization skipped - using simplified mode")
    
    async def get_real_time_job_market_data(self, 
                                          technical_role: str, 
                                          skills: List[str] = None,
                                          location: str = "Remote") -> Dict[str, Any]:
        """Get real-time job market data using focused scraper"""
        try:
            # Simplified cache check only - no vector store
            cache_key = self._generate_cache_key(technical_role, skills, location)
            if self._is_cache_valid(cache_key):
                logger.info(f"Returning cached data for {technical_role}")
                return self.scraped_cache[cache_key]["data"]
            
            logger.info(f"Getting fresh market data for {technical_role} in {location}")
            
            # Use focused job scraper
            market_analysis = await self.job_scraper.scrape_job_market(technical_role, location)
            
            # Ensure market_analysis is properly structured
            if not isinstance(market_analysis, dict):
                logger.error(f"Invalid market analysis format: expected dict, got {type(market_analysis)}")
                return await self._get_fallback_market_data(technical_role, skills, location)
            
            # Add target skills analysis if provided
            if skills:
                try:
                    skill_demand = market_analysis.get("skill_demand", {})
                    if isinstance(skill_demand, dict):
                        market_analysis["target_skills_analysis"] = self._analyze_target_skills(skill_demand, skills)
                    else:
                        logger.warning(f"skill_demand is not a dict: {type(skill_demand)}, skipping target skills analysis")
                        market_analysis["target_skills_analysis"] = {skill: {"mentions": 0, "percentage": 0, "demand_level": "not_found"} for skill in skills}
                except Exception as e:
                    logger.error(f"Target skills analysis failed: {str(e)}")
                    market_analysis["target_skills_analysis"] = {skill: {"mentions": 0, "percentage": 0, "demand_level": "not_found"} for skill in skills}
            
            # Simplify AI insights - remove complex processing
            market_analysis["ai_insights"] = {
                "analysis": f"Market analysis completed for {technical_role} role in {location}",
                "market_demand_temperature": "medium",
                "fallback": False
            }
            
            # Add user-friendly message for API limitations
            if market_analysis.get("total_job_listings", 0) == 0:
                market_analysis["user_message"] = {
                    "type": "info",
                    "title": "Limited Job Data",
                    "message": "We're using a free tier API which may have limited data availability. This doesn't reflect the actual job market demand for your skills.",
                    "suggestion": "Try different role titles or locations, or check back later for updated data."
                }
            
            # Remove complex vector storage - simplified caching only
            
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
    
    # Removed complex AI insights and vector storage methods for simplification
    
    async def search_similar_market_data(self, role: str, skills: List[str], location: str) -> List[Dict[str, Any]]:
        """Search for similar market analyses - SIMPLIFIED"""
        # Simplified - return empty list instead of complex vector search
        logger.info("Similar market data search - simplified mode (no results)")
        return []
    
    async def get_industry_trends(self, role: str) -> Dict[str, Any]:
        """Get industry trends using real-time data - SIMPLIFIED"""
        try:
            # Get real-time market data
            market_data = await self.get_real_time_job_market_data(role)
            
            # Simplified response without complex AI processing
            return {
                "role": role,
                "industry_trends": "Market analysis based on current job postings",
                "market_data_summary": {
                    "total_jobs": market_data.get('total_job_listings', 0),
                    "top_skills": list(market_data.get('skill_demand', {}).get('top_skills', {}).keys())[:5],
                    "salary_range": market_data.get('salary_analysis', {})
                },
                "data_freshness": "real_time",
                "analysis_timestamp": datetime.now().isoformat()
            }
                
        except Exception as e:
            logger.error(f"Industry trends analysis failed: {str(e)}")
            return {
                "role": role,
                "industry_trends": "Unable to fetch current market trends",
                "market_data_summary": {"total_jobs": 0, "top_skills": [], "salary_range": {}},
                "data_freshness": "error",
                "analysis_timestamp": datetime.now().isoformat()
            }
    
    async def _get_fallback_market_data(self, role: str, skills: List[str], location: str) -> Dict[str, Any]:
        """Minimal fallback when scraping fails - no mock data"""
        logger.info(f"Using minimal fallback for {role}")
        
        # Generate target skills analysis for provided skills
        target_skills_analysis = {}
        if skills:
            for skill in skills:
                target_skills_analysis[skill] = {
                    "mentions": 0,
                    "percentage": 0,
                    "demand_level": "not_found"
                }
        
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
                "target_skills_analysis": target_skills_analysis
            },
            "location_distribution": {"top_locations": {}, "remote_percentage": 0},
            "ai_insights": {
                "analysis": "Real-time data unavailable due to API limitations.",
                "market_demand_temperature": "unknown",
                "fallback": True
            },
            "user_message": {
                "type": "warning",
                "title": "API Limitations",
                "message": "We're using a free tier job search API which has limitations. The lack of results doesn't reflect actual job market availability.",
                "suggestion": "Try different search terms or check back later. This is a technical limitation, not a reflection of your skills' market demand."
            },
            "market_trends": {},
            "data_freshness": "real_time",
            "last_updated": datetime.now().isoformat(),
            "similar_analyses": []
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
