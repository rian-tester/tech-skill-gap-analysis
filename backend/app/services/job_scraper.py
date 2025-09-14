"""
Job Scraper - Streamlined Version
Focused Indonesian job scraping with clean separation of concerns
"""

import logging
import asyncio
import re
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from urllib.parse import quote_plus
import hashlib

# Import configuration
from .job_scraper_config import (
    INDEED_CONFIG, GLASSDOOR_CONFIG, SESSION_CONFIG, 
    SKILL_PATTERNS, CACHE_CONFIG, MOCK_DATA_TEMPLATE
)

# HTTP and web scraping with fallback handling
try:
    import aiohttp
    from bs4 import BeautifulSoup
    WEB_SCRAPING_AVAILABLE = True
except ImportError:
    aiohttp = None
    BeautifulSoup = None
    WEB_SCRAPING_AVAILABLE = False

logger = logging.getLogger(__name__)


class JobScraper:
    """Focused job scraper for Indonesian Indeed and Glassdoor"""
    
    def __init__(self):
        self.session_config = {
            "timeout": aiohttp.ClientTimeout(total=SESSION_CONFIG["timeout"]) if aiohttp else None,
            "headers": SESSION_CONFIG["headers"]
        }
        
        self.cache = {}
        self.cache_ttl = timedelta(hours=CACHE_CONFIG["ttl_hours"])
        
        logger.info("Job scraper initialized")
    
    async def scrape_job_market(self, role: str, location: str = "Remote") -> Dict[str, Any]:
        """Main scraping method for Indonesian job market"""
        if not WEB_SCRAPING_AVAILABLE:
            logger.warning("Web scraping not available - using mock data")
            return self._get_mock_data(role, location)
        
        # Check cache first
        cache_key = f"{role}_{location}".lower().replace(" ", "_")
        if self._is_cached(cache_key):
            logger.info(f"Returning cached data for {role} in {location}")
            return self.cache[cache_key]["data"]
        
        all_jobs = []
        
        try:
            async with aiohttp.ClientSession(**self.session_config) as session:
                # Scrape Indeed Indonesia
                indeed_jobs = await self._scrape_indeed_id(session, role, location)
                all_jobs.extend(indeed_jobs)
                
                # Brief delay between requests
                await asyncio.sleep(1)
                
                # Scrape Glassdoor Indonesia  
                glassdoor_jobs = await self._scrape_glassdoor_id(session, role, location)
                all_jobs.extend(glassdoor_jobs)
            
            # Analyze the scraped data
            analysis = self._analyze_job_data(all_jobs, role, location)
            
            # Cache the results
            self.cache[cache_key] = {
                "data": analysis,
                "timestamp": datetime.now()
            }
            
            logger.info(f"Scraped {len(all_jobs)} jobs for {role}")
            return analysis
            
        except Exception as e:
            logger.error(f"Scraping failed: {str(e)}")
            return self._get_mock_data(role, location)
    
    async def _scrape_indeed_id(self, session, role: str, location: str) -> List[Dict[str, Any]]:
        """Scrape Indonesian Indeed site"""
        jobs = []
        
        try:
            query = quote_plus(role.lower().replace(" ", "+"))
            if location.lower() == "remote":
                url = f"{INDEED_CONFIG['base_url']}?q={query}&l=remote&limit=50"
            else:
                loc_query = quote_plus(location)
                url = f"{INDEED_CONFIG['base_url']}?q={query}&l={loc_query}&limit=50"
            
            logger.info(f"Scraping Indeed ID: {url}")
            
            async with session.get(url) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html5lib')
                    
                    job_cards = soup.select(INDEED_CONFIG['selectors']['job_cards'])
                    
                    for card in job_cards[:20]:  # Limit to first 20 results
                        job_data = self._extract_indeed_data(card, soup)
                        if job_data:
                            jobs.append(job_data)
                else:
                    logger.warning(f"Indeed request failed with status: {response.status}")
        
        except Exception as e:
            logger.error(f"Indeed scraping error: {str(e)}")
        
        return jobs
    
    async def _scrape_glassdoor_id(self, session, role: str, location: str) -> List[Dict[str, Any]]:
        """Scrape Glassdoor Indonesia"""
        jobs = []
        
        try:
            query = quote_plus(role.replace(" ", "-"))
            if location.lower() == "remote":
                url = f"{GLASSDOOR_CONFIG['base_url']}&sc.keyword={query}"
            else:
                url = f"https://www.glassdoor.com/Job/{location.lower()}-{query}-jobs-SRCH_IL.0,9_IN113_KO10,23.htm"
            
            logger.info(f"Scraping Glassdoor: {url}")
            
            async with session.get(url) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html5lib')
                    
                    job_cards = soup.select(GLASSDOOR_CONFIG['selectors']['job_cards'])
                    
                    for card in job_cards[:15]:  # Limit to first 15 results
                        job_data = self._extract_glassdoor_data(card)
                        if job_data:
                            jobs.append(job_data)
                else:
                    logger.warning(f"Glassdoor request failed with status: {response.status}")
        
        except Exception as e:
            logger.error(f"Glassdoor scraping error: {str(e)}")
        
        return jobs
    
    def _extract_indeed_data(self, card, soup) -> Optional[Dict[str, Any]]:
        """Extract job data from Indeed card"""
        try:
            # Extract title using multiple selectors
            title = None
            for selector in INDEED_CONFIG['selectors']['title'].split(', '):
                title_elem = card.select_one(selector)
                if title_elem:
                    title = title_elem.get('title') or title_elem.get_text(strip=True)
                    break
            
            if not title:
                return None
            
            # Extract other fields
            company_elem = card.select_one(INDEED_CONFIG['selectors']['company'])
            location_elem = card.select_one(INDEED_CONFIG['selectors']['location'])
            salary_elem = card.select_one(INDEED_CONFIG['selectors']['salary'])
            desc_elem = card.select_one(INDEED_CONFIG['selectors']['description'])
            
            company = company_elem.get_text(strip=True) if company_elem else "Unknown"
            location = location_elem.get_text(strip=True) if location_elem else "Unknown"
            salary = salary_elem.get_text(strip=True) if salary_elem else None
            description = desc_elem.get_text(strip=True) if desc_elem else ""
            
            # Extract skills from description
            skills = self._extract_skills(description + " " + title)
            
            return {
                "title": title,
                "company": company,
                "location": location,
                "salary": salary,
                "description": description,
                "skills": skills,
                "source": "indeed_id"
            }
            
        except Exception as e:
            logger.error(f"Error extracting Indeed data: {str(e)}")
            return None
    
    def _extract_glassdoor_data(self, card) -> Optional[Dict[str, Any]]:
        """Extract job data from Glassdoor card"""
        try:
            title_elem = card.select_one(GLASSDOOR_CONFIG['selectors']['title'])
            if not title_elem:
                return None
            
            title = title_elem.get_text(strip=True)
            
            company_elem = card.select_one(GLASSDOOR_CONFIG['selectors']['company'])
            location_elem = card.select_one(GLASSDOOR_CONFIG['selectors']['location'])
            salary_elem = card.select_one(GLASSDOOR_CONFIG['selectors']['salary'])
            desc_elem = card.select_one(GLASSDOOR_CONFIG['selectors']['description'])
            
            company = company_elem.get_text(strip=True) if company_elem else "Unknown"
            location = location_elem.get_text(strip=True) if location_elem else "Unknown"
            salary = salary_elem.get_text(strip=True) if salary_elem else None
            description = desc_elem.get_text(strip=True) if desc_elem else ""
            
            skills = self._extract_skills(description + " " + title)
            
            return {
                "title": title,
                "company": company,
                "location": location,
                "salary": salary,
                "description": description,
                "skills": skills,
                "source": "glassdoor_id"
            }
            
        except Exception as e:
            logger.error(f"Error extracting Glassdoor data: {str(e)}")
            return None
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract skills using configured patterns"""
        found_skills = []
        text_lower = text.lower()
        
        for skill, pattern in SKILL_PATTERNS.items():
            if re.search(pattern, text, re.IGNORECASE):
                found_skills.append(skill)
        
        return found_skills
    
    def _analyze_job_data(self, jobs: List[Dict[str, Any]], role: str, location: str) -> Dict[str, Any]:
        """Analyze scraped job data"""
        total_jobs = len(jobs)
        
        if total_jobs == 0:
            return self._get_mock_data(role, location)
        
        # Analyze skills demand, salaries, locations
        skill_counts = {}
        salaries = []
        location_counts = {}
        
        for job in jobs:
            # Count skills
            for skill in job.get('skills', []):
                skill_counts[skill] = skill_counts.get(skill, 0) + 1
            
            # Extract salary numbers
            if job.get('salary'):
                salary = self._parse_indonesian_salary(job['salary'])
                if salary:
                    salaries.append(salary)
            
            # Count locations
            job_location = job.get('location', 'Unknown')
            location_counts[job_location] = location_counts.get(job_location, 0) + 1
        
        return {
            "role": role,
            "location": location,
            "total_job_listings": total_jobs,
            "salary_analysis": self._analyze_salaries(salaries),
            "skill_demand": self._analyze_skills(skill_counts, total_jobs),
            "location_distribution": self._analyze_locations(location_counts, total_jobs),
            "data_freshness": "real_time",
            "last_updated": datetime.now().isoformat(),
            "source": "web_scraping"
        }
    
    def _parse_indonesian_salary(self, salary_text: str) -> Optional[int]:
        """Parse Indonesian salary from text"""
        # Look for IDR amounts
        idr_patterns = [
            r'rp\s*(\d+(?:\.\d+)*(?:,\d+)?)\s*(?:juta|million)',
            r'(\d+(?:\.\d+)*)\s*(?:jt|juta)',
            r'rp\s*(\d+(?:,\d+)*)',
            r'(\d+)\s*(?:million|juta)'
        ]
        
        for pattern in idr_patterns:
            match = re.search(pattern, salary_text.lower())
            if match:
                amount_str = match.group(1).replace(',', '').replace('.', '')
                try:
                    amount = int(amount_str)
                    # Convert to full IDR if abbreviated
                    if 'juta' in salary_text.lower() or 'million' in salary_text.lower():
                        amount *= 1000000
                    return amount
                except ValueError:
                    continue
        
        return None
    
    def _analyze_salaries(self, salaries: List[int]) -> Dict[str, Any]:
        """Analyze salary data"""
        if not salaries:
            return {
                "min_salary": None,
                "max_salary": None,
                "average_salary": None,
                "median_salary": None,
                "sample_size": 0
            }
        
        return {
            "min_salary": min(salaries),
            "max_salary": max(salaries),
            "average_salary": int(sum(salaries) / len(salaries)),
            "median_salary": sorted(salaries)[len(salaries) // 2],
            "sample_size": len(salaries)
        }
    
    def _analyze_skills(self, skill_counts: Dict[str, int], total_jobs: int) -> Dict[str, Any]:
        """Analyze skill demand"""
        if not skill_counts:
            return {"top_skills": {}, "total_unique_skills": 0}
        
        skill_analysis = {}
        for skill, count in skill_counts.items():
            percentage = (count / total_jobs) * 100
            skill_analysis[skill] = {
                "mentions": count,
                "percentage": round(percentage, 1),
                "demand_level": "high" if percentage > 50 else "medium" if percentage > 25 else "low"
            }
        
        sorted_skills = dict(sorted(skill_analysis.items(), key=lambda x: x[1]["mentions"], reverse=True))
        
        return {
            "top_skills": dict(list(sorted_skills.items())[:10]),
            "total_unique_skills": len(skill_counts)
        }
    
    def _analyze_locations(self, location_counts: Dict[str, int], total_jobs: int) -> Dict[str, Any]:
        """Analyze location distribution"""
        location_analysis = {}
        for loc, count in location_counts.items():
            percentage = (count / total_jobs) * 100
            location_analysis[loc] = {
                "job_count": count,
                "percentage": round(percentage, 1)
            }
        
        sorted_locations = dict(sorted(location_analysis.items(), key=lambda x: x[1]["job_count"], reverse=True))
        
        return {
            "top_locations": dict(list(sorted_locations.items())[:5]),
            "remote_percentage": location_analysis.get("Remote", {}).get("percentage", 0)
        }
    
    def _get_mock_data(self, role: str, location: str) -> Dict[str, Any]:
        """Get mock data template with role/location"""
        mock_data = MOCK_DATA_TEMPLATE.copy()
        mock_data["role"] = role
        mock_data["location"] = location
        mock_data["last_updated"] = datetime.now().isoformat()
        return mock_data
    
    def _is_cached(self, key: str) -> bool:
        """Check if data is cached and valid"""
        if key not in self.cache:
            return False
        return datetime.now() - self.cache[key]["timestamp"] < self.cache_ttl
