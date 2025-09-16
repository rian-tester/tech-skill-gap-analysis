"""
JSearch API Job Scraper
Reliable job data collection using JSearch API from RapidAPI
Replaces web scraping with structured API calls for better reliability
"""

import logging
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
import re
import os

# HTTP client
try:
    import aiohttp
    API_CLIENT_AVAILABLE = True
except ImportError:
    aiohttp = None
    API_CLIENT_AVAILABLE = False

logger = logging.getLogger(__name__)


class JSearchJobScraper:
    """JSearch API-based job scraper for reliable job market data"""
    
    # Role generalization mapping - use broader terms for better search results
    ROLE_MAPPING = {
        # Technical roles
        "node js developer": "developer",
        "react developer": "developer", 
        "python developer": "developer",
        "full stack developer": "developer",
        "frontend developer": "developer",
        "backend developer": "developer",
        "web developer": "developer",
        "software engineer": "developer",
        "mobile developer": "developer",
        "ios developer": "developer",
        "android developer": "developer",
        "devops engineer": "developer",
        "data scientist": "data analyst",
        "machine learning engineer": "data analyst",
        "ai engineer": "data analyst",
        "business analyst": "analyst",
        "system analyst": "analyst",
        "qa engineer": "tester",
        "test engineer": "tester",
        
        # Creative roles
        "ui designer": "designer",
        "ux designer": "designer",
        "graphic designer": "designer",
        "web designer": "designer",
        "product designer": "designer",
        "animator": "artist",
        "3d artist": "artist",
        "digital artist": "artist",
        "video editor": "artist",
        
        # Business roles
        "product manager": "manager",
        "project manager": "manager",
        "team lead": "manager",
        "scrum master": "manager",
        "marketing manager": "marketing",
        "digital marketing": "marketing",
        "social media manager": "marketing",
        "content creator": "marketing",
        "sales manager": "sales",
        "account manager": "sales",
        
        # Operations
        "system administrator": "administrator",
        "network administrator": "administrator",
        "database administrator": "administrator",
        "customer support": "support",
        "technical support": "support",
    }
    
    # Country mapping for JSearch API - Indonesia by default
    COUNTRY_MAPPING = {
        "indonesia": "id",
        "singapore": "sg", 
        "malaysia": "my",
        "thailand": "th",
        "philippines": "ph",
        "vietnam": "vn",
        "united states": "us",
        "usa": "us",
        "remote": "id",  # Default to Indonesia for remote jobs
    }
    
    def __init__(self):
        # JSearch API configuration
        self.api_base_url = "https://jsearch.p.rapidapi.com"
        self.api_key = os.getenv("JSEARCH_API_KEY", "2659920141msh079751015be571ep175903jsn12a9d148973d")
        self.api_host = "jsearch.p.rapidapi.com"
        
        self.headers = {
            "X-RapidAPI-Key": self.api_key,
            "X-RapidAPI-Host": self.api_host,
            "User-Agent": "SkillGapAnalyzer/1.0"
        }
        
        # Request configuration
        self.timeout = aiohttp.ClientTimeout(total=30) if aiohttp else None
        self.max_retries = 3
        self.retry_delay = 2
        
        # API usage tracking to respect 250/month limit (in-memory only)
        self.monthly_limit = 250
        self.api_usage = {"month": datetime.now().strftime("%Y-%m"), "requests": 0}
        
        # Cache for API responses (extended duration to reduce API calls)
        self.cache = {}
        self.cache_duration = 7200  # 2 hours (increased from 1 hour)
        
    def _generalize_role(self, role: str) -> str:
        """Convert specific roles to generalized terms for better search results"""
        role_lower = role.lower().strip()
        
        # Direct mapping
        if role_lower in self.ROLE_MAPPING:
            generalized = self.ROLE_MAPPING[role_lower]
            logger.info(f"Mapped role '{role}' to '{generalized}' for better search results")
            return generalized
            
        # Partial matching for compound roles
        for specific_role, general_role in self.ROLE_MAPPING.items():
            if specific_role in role_lower:
                logger.info(f"Partial match: mapped role '{role}' to '{general_role}'")
                return general_role
                
        # Return original if no mapping found
        logger.info(f"No mapping found for role '{role}', using original")
        return role
        
    def _get_country_code(self, location: str) -> str:
        """Convert location to country code for JSearch API"""
        if not location:
            return "id"  # Default to Indonesia if no location provided
            
        location_lower = location.lower().strip()
        
        # Direct mapping
        if location_lower in self.COUNTRY_MAPPING:
            return self.COUNTRY_MAPPING[location_lower]
            
        # Partial matching
        for country_name, country_code in self.COUNTRY_MAPPING.items():
            if country_name in location_lower:
                return country_code
                
        # Default to Indonesia for Indonesian cities
        indonesian_cities = ["jakarta", "surabaya", "bandung", "medan", "bekasi", 
                           "tangerang", "depok", "semarang", "palembang", "makassar",
                           "batam", "bogor", "pekanbaru", "bandar lampung", "malang"]
        
        if any(city in location_lower for city in indonesian_cities):
            return "id"
            
        # Default to Indonesia
        return "id"
        
    def _build_search_query(self, role: str, location: str) -> str:
        """Build optimized search query for JSearch API"""
        # Generalize the role for better results
        generalized_role = self._generalize_role(role)
        
        # Handle missing location
        if not location:
            location = "Remote"
        
        # Include location in query for local jobs
        if location.lower() != "remote":
            query = f"{generalized_role} jobs in {location}"
        else:
            query = f"{generalized_role} remote jobs"
            
        return query
        
    def _can_make_api_request(self) -> bool:
        """Check if we can make an API request without exceeding limit"""
        current_month = datetime.now().strftime("%Y-%m")
        
        # Reset counter if new month
        if self.api_usage.get("month") != current_month:
            self.api_usage = {"month": current_month, "requests": 0}
            
        return self.api_usage.get("requests", 0) < self.monthly_limit
        
    def _increment_usage(self):
        """Increment API usage counter (in-memory only)"""
        self.api_usage["requests"] = self.api_usage.get("requests", 0) + 1
        logger.info(f"API usage: {self.api_usage['requests']}/{self.monthly_limit} for {self.api_usage['month']}")
        
    def get_remaining_requests(self) -> int:
        """Get number of remaining API requests for current month"""
        current_usage = self.api_usage.get("requests", 0)
        return max(0, self.monthly_limit - current_usage)
        
    async def scrape_job_market(self, role: str, location: str = "Indonesia") -> Dict[str, Any]:
        """Main method to fetch job market data using JSearch API"""
        if not API_CLIENT_AVAILABLE:
            logger.warning("aiohttp not available - using mock data")
            return self._get_mock_data(role, location)
            
        # Check cache first (prioritize cached data to save API calls)
        cache_key = f"{role}_{location}".lower().replace(" ", "_")
        if self._is_cached(cache_key):
            logger.info(f"Returning cached data for {role} in {location}")
            return self.cache[cache_key]["data"]
            
        # Check API usage limit
        if not self._can_make_api_request():
            remaining = self.get_remaining_requests()
            logger.warning(f"API limit reached ({remaining} requests remaining). Using cached or mock data.")
            return self._get_mock_data(role, location)
            
        try:
            # Fetch jobs from JSearch API
            jobs = await self._fetch_jobs_from_api(role, location)
            
            # If no jobs found, try with generalized role (only if we have API requests left)
            if not jobs and self._can_make_api_request():
                generalized_role = self._generalize_role(role)
                if generalized_role != role:
                    logger.info(f"No jobs found for '{role}', trying with generalized role '{generalized_role}'")
                    jobs = await self._fetch_jobs_from_api(generalized_role, location)
            
            # If still no jobs, generate mock data
            if not jobs:
                logger.info(f"No jobs found via API for {role}, generating mock data")
                return self._get_mock_data(role, location)
                
            # Analyze the job data
            analysis = self._analyze_job_data(jobs, role, location)
            
            # Cache the results (longer duration to reduce API usage)
            self.cache[cache_key] = {
                "data": analysis,
                "timestamp": datetime.now()
            }
            
            logger.info(f"Successfully analyzed {len(jobs)} jobs for {role} in {location}")
            return analysis
            
        except Exception as e:
            logger.error(f"JSearch API request failed: {str(e)}")
            return self._get_mock_data(role, location)
            
    async def _fetch_jobs_from_api(self, role: str, location: str) -> List[Dict[str, Any]]:
        """Fetch jobs from JSearch API with error handling and retries"""
        jobs = []
        
        # Build search parameters
        query = self._build_search_query(role, location)
        country_code = self._get_country_code(location)
        
        search_params = {
            "query": query,
            "page": "1",
            "num_pages": "1",
            "country": country_code,
            "date_posted": "month"  # Jobs from last month
        }
        
        url = f"{self.api_base_url}/search"
        
        logger.info(f"JSearch API request: {query} (country: {country_code})")
        
        for attempt in range(self.max_retries):
            try:
                async with aiohttp.ClientSession(timeout=self.timeout) as session:
                    async with session.get(url, params=search_params, headers=self.headers) as response:
                        # Increment usage counter for successful API call
                        self._increment_usage()
                        
                        if response.status == 200:
                            data = await response.json()
                            
                            # Extract jobs from API response
                            api_jobs = data.get("data", [])
                            logger.info(f"JSearch API returned {len(api_jobs)} jobs")
                            
                            # Convert API format to our internal format
                            jobs = [self._convert_api_job(job) for job in api_jobs]
                            break
                            
                        elif response.status == 429:
                            # Rate limit - wait and retry
                            wait_time = self.retry_delay * (attempt + 1)
                            logger.warning(f"Rate limited, waiting {wait_time}s before retry {attempt + 1}")
                            await asyncio.sleep(wait_time)
                            
                        else:
                            logger.warning(f"JSearch API error: {response.status}")
                            await asyncio.sleep(self.retry_delay)
                            
            except Exception as e:
                logger.error(f"JSearch API request attempt {attempt + 1} failed: {str(e)}")
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.retry_delay)
                    
        return jobs
        
    def _convert_api_job(self, api_job: Dict[str, Any]) -> Dict[str, Any]:
        """Convert JSearch API job format to our internal format"""
        # Extract job details
        job_title = api_job.get("job_title", "")
        employer_name = api_job.get("employer_name", "")
        job_description = api_job.get("job_description", "")
        
        # Extract location
        job_city = api_job.get("job_city", "")
        job_state = api_job.get("job_state", "")
        job_country = api_job.get("job_country", "")
        location = f"{job_city}, {job_state}, {job_country}".strip(", ")
        
        # Extract salary information
        salary_info = ""
        if api_job.get("job_min_salary") and api_job.get("job_max_salary"):
            min_sal = api_job["job_min_salary"]
            max_sal = api_job["job_max_salary"]
            salary_period = api_job.get("job_salary_period", "year")
            salary_currency = api_job.get("job_salary_currency", "USD")
            salary_info = f"{salary_currency} {min_sal:,} - {max_sal:,} per {salary_period}"
            
        # Extract job highlights (skills)
        skills = []
        job_highlights = api_job.get("job_highlights", {})
        
        # Extract from qualifications
        qualifications = job_highlights.get("Qualifications", [])
        responsibilities = job_highlights.get("Responsibilities", [])
        
        # Analyze description and highlights for skills
        full_text = f"{job_description} {' '.join(qualifications)} {' '.join(responsibilities)}"
        skills = self._extract_skills_from_text(full_text)
        
        # Extract employment type
        job_type = api_job.get("job_employment_type", "Full-time")
        
        return {
            "title": job_title,
            "company": employer_name,
            "location": location,
            "salary": salary_info,
            "job_type": job_type,
            "description": job_description,
            "skills": skills,
            "source": "JSearch API",
            "job_id": api_job.get("job_id", ""),
            "apply_link": api_job.get("job_apply_link", ""),
            "posted_date": api_job.get("job_posted_at_datetime_utc", ""),
            "highlights": job_highlights
        }
        
    def _extract_skills_from_text(self, text: str) -> List[str]:
        """Extract skills from job description and highlights"""
        if not text:
            return []
            
        text_lower = text.lower()
        skills = []
        
        # Common technical skills to look for
        skill_patterns = {
            # Programming languages
            r'\b(python|java|javascript|typescript|c\+\+|c#|php|ruby|go|rust|kotlin|swift)\b': 'programming',
            
            # Web technologies
            r'\b(react|angular|vue|node\.?js|express|django|flask|spring|laravel)\b': 'web_framework',
            r'\b(html|css|sass|scss|bootstrap|tailwind)\b': 'frontend',
            
            # Databases
            r'\b(mysql|postgresql|mongodb|redis|elasticsearch|sql server|oracle)\b': 'database',
            
            # Cloud & DevOps
            r'\b(aws|azure|gcp|google cloud|docker|kubernetes|jenkins|git|github|gitlab)\b': 'devops',
            
            # Data & Analytics
            r'\b(pandas|numpy|tensorflow|pytorch|scikit-learn|tableau|power bi|excel)\b': 'data_science',
            
            # Soft skills
            r'\b(leadership|communication|teamwork|problem solving|project management|agile|scrum)\b': 'soft_skills'
        }
        
        for pattern, category in skill_patterns.items():
            matches = re.findall(pattern, text_lower)
            skills.extend(matches)
            
        # Remove duplicates and return first 10 most relevant
        return list(set(skills))[:10]
        
    def _get_location_distribution(self, location_counts: Dict[str, int]) -> Dict[str, Dict[str, Any]]:
        """Convert location counts to proper distribution format"""
        total_jobs = sum(location_counts.values()) if location_counts else 1
        location_dist = {}
        
        for location, count in sorted(location_counts.items(), key=lambda x: x[1], reverse=True)[:5]:
            percentage = (count / total_jobs) * 100
            location_dist[location] = {
                "job_count": count,
                "percentage": round(percentage, 1)
            }
        
        return location_dist
    
    def _calculate_remote_percentage(self, location_counts: Dict[str, int], total_jobs: int) -> float:
        """Calculate percentage of remote jobs"""
        if total_jobs == 0:
            return 0.0
            
        remote_keywords = ['remote', 'anywhere', 'work from home', 'wfh']
        remote_count = 0
        
        for location, count in location_counts.items():
            if any(keyword in location.lower() for keyword in remote_keywords):
                remote_count += count
        
        return round((remote_count / total_jobs) * 100, 1)
    
    def _get_top_items(self, item_counts: Dict[str, int], limit: int) -> List[Dict[str, Any]]:
        """Get top items with counts"""
        sorted_items = sorted(item_counts.items(), key=lambda x: x[1], reverse=True)
        return [{"name": name, "count": count} for name, count in sorted_items[:limit]]
        
    def _analyze_job_data(self, jobs: List[Dict[str, Any]], role: str, location: str) -> Dict[str, Any]:
        """Analyze job data and generate market insights"""
        total_jobs = len(jobs)
        
        if total_jobs == 0:
            return self._get_mock_data(role, location)
            
        # Analyze skills demand
        skill_counts = {}
        salaries = []
        location_counts = {}
        company_counts = {}
        job_type_counts = {}
        
        for job in jobs:
            # Extract skills from job description
            job_description = job.get('job_description', '')
            job_title = job.get('job_title', '')
            combined_text = f"{job_title} {job_description}"
            extracted_skills = self._extract_skills_from_text(combined_text)
            
            # Count skills
            for skill in extracted_skills:
                skill_counts[skill] = skill_counts.get(skill, 0) + 1
                
            # Extract salary data
            salary_info = job.get('job_salary') or job.get('job_min_salary') or job.get('job_max_salary')
            if salary_info:
                if isinstance(salary_info, (int, float)):
                    salaries.append(int(salary_info))
                else:
                    salary = self._parse_salary(str(salary_info))
                    if salary:
                        salaries.append(salary)
                        
            # Count locations  
            job_location = job.get('job_location') or job.get('job_city', 'Unknown')
            location_counts[job_location] = location_counts.get(job_location, 0) + 1
            
            # Count companies
            company = job.get('employer_name', 'Unknown')
            company_counts[company] = company_counts.get(company, 0) + 1
            
            # Count job types
            job_type = job.get('job_employment_type_text', 'Full-time')
            job_type_counts[job_type] = job_type_counts.get(job_type, 0) + 1
        
        # Convert skill_counts to proper format
        top_skills_dict = {}
        total_jobs_for_percentage = max(total_jobs, 1)  # Avoid division by zero
        
        for skill, count in sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
            percentage = (count / total_jobs_for_percentage) * 100
            demand_level = "high" if percentage > 50 else "medium" if percentage > 25 else "low"
            top_skills_dict[skill] = {
                "mentions": count,
                "percentage": round(percentage, 1),
                "demand_level": demand_level
            }
            
        return {
            "role": role,
            "location": location,
            "total_job_listings": total_jobs,
            "salary_analysis": self._analyze_salaries(salaries),
            "skill_demand": {
                "top_skills": top_skills_dict,
                "total_unique_skills": len(skill_counts)
            },
            "location_distribution": {
                "top_locations": self._get_location_distribution(location_counts),
                "remote_percentage": self._calculate_remote_percentage(location_counts, total_jobs)
            },
            "top_companies": self._get_top_items(company_counts, 10),
            "job_type_distribution": job_type_counts,
            "data_freshness": "real_time",
            "last_updated": datetime.now().isoformat(),
            "source": "JSearch API",
            "api_coverage": "Multiple job boards (Indeed, LinkedIn, Dice, etc.)"
        }
        
    def _parse_salary(self, salary_text: str) -> Optional[int]:
        """Parse salary from various formats"""
        if not salary_text:
            return None
            
        # Remove currency symbols and clean text
        clean_text = re.sub(r'[,$]', '', salary_text.lower())
        
        # Look for salary ranges and amounts
        patterns = [
            r'(\d+(?:,\d+)*)\s*-\s*(\d+(?:,\d+)*)',  # Range: 50,000 - 80,000
            r'(\d+(?:,\d+)*)\s*per\s*year',  # 70,000 per year
            r'(\d+(?:,\d+)*)\s*annually',    # 70,000 annually
            r'(\d+(?:,\d+)*)'                # Just number
        ]
        
        for pattern in patterns:
            match = re.search(pattern, clean_text)
            if match:
                try:
                    if len(match.groups()) == 2:  # Range
                        min_sal = int(match.group(1).replace(',', ''))
                        max_sal = int(match.group(2).replace(',', ''))
                        return (min_sal + max_sal) // 2
                    else:  # Single number
                        return int(match.group(1).replace(',', ''))
                except ValueError:
                    continue
                    
        return None
        
    def _analyze_salaries(self, salaries: List[int]) -> Dict[str, Any]:
        """Analyze salary data"""
        if not salaries:
            return {
                "average": "No salary data available",
                "median": "No salary data available", 
                "range": "No salary data available",
                "sample_size": 0
            }
            
        salaries.sort()
        avg_salary = sum(salaries) // len(salaries)
        median_salary = salaries[len(salaries) // 2]
        min_salary = min(salaries)
        max_salary = max(salaries)
        
        return {
            "average": f"${avg_salary:,}",
            "median": f"${median_salary:,}",
            "range": f"${min_salary:,} - ${max_salary:,}",
            "sample_size": len(salaries)
        }
        
    def _get_top_skills(self, skill_counts: Dict[str, int], total_jobs: int) -> List[Dict[str, Any]]:
        """Get top skills with demand percentage"""
        sorted_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)
        
        return [
            {
                "skill": skill,
                "demand_count": count,
                "demand_percentage": round((count / total_jobs) * 100, 1)
            }
            for skill, count in sorted_skills[:15]  # Top 15 skills
        ]
        
    def _get_top_items(self, item_counts: Dict[str, int], limit: int) -> List[Dict[str, Any]]:
        """Get top items with counts"""
        sorted_items = sorted(item_counts.items(), key=lambda x: x[1], reverse=True)
        
        return [
            {"name": item, "count": count}
            for item, count in sorted_items[:limit]
        ]
        
    def _is_cached(self, cache_key: str) -> bool:
        """Check if data is cached and still valid"""
        if cache_key not in self.cache:
            return False
            
        cache_time = self.cache[cache_key]["timestamp"]
        age = (datetime.now() - cache_time).total_seconds()
        
        return age < self.cache_duration
        
    def _get_mock_data(self, role: str, location: str) -> Dict[str, Any]:
        """Generate minimal mock data when API is unavailable"""
        logger.info(f"Generating minimal mock data for {role} in {location}")
        
        # Simple mock skills based on role
        mock_skills = self._get_mock_skills_for_role(role)
        
        return {
            "role": role,
            "location": location,
            "total_job_listings": 15,  # Reduced from 25
            "salary_analysis": {
                "average": "Not available",
                "median": "Not available", 
                "range": "Contact employers for details",
                "sample_size": 0
            },
            "skill_demand": {
                "top_skills": {skill["skill"]: {"mentions": skill["demand_count"], "percentage": skill["demand_percentage"], "demand_level": "medium"} for skill in mock_skills[:5]},
                "total_unique_skills": len(mock_skills)
            },
            "location_distribution": {
                "top_locations": {
                    "Jakarta": {"job_count": 8, "percentage": 53.3},
                    "Remote": {"job_count": 4, "percentage": 26.7},
                    "Surabaya": {"job_count": 2, "percentage": 13.3},
                    "Bandung": {"job_count": 1, "percentage": 6.7}
                },
                "remote_percentage": 26.7
            },
            "top_companies": [
                {"name": "Indonesian Tech Company", "count": 4},
                {"name": "Local Startup", "count": 3},
                {"name": "Regional Enterprise", "count": 3}
            ],
            "job_type_distribution": {
                "Full-time": 12,
                "Contract": 2,
                "Part-time": 1
            },
            "data_freshness": "mock_data",
            "last_updated": datetime.now().isoformat(),
            "source": "Mock Data Generator",
            "api_coverage": "Simulated market data",
            "note": "Real data unavailable - API limit may be reached"
        }
        
    def _get_mock_skills_for_role(self, role: str) -> List[Dict[str, Any]]:
        """Generate mock skills based on role"""
        role_lower = role.lower()
        
        if "developer" in role_lower or "engineer" in role_lower:
            skills = ["python", "javascript", "react", "git", "sql", "api", "agile", "problem solving"]
        elif "designer" in role_lower:
            skills = ["photoshop", "figma", "ui/ux", "illustrator", "creative thinking", "typography"]
        elif "analyst" in role_lower:
            skills = ["excel", "sql", "python", "tableau", "data analysis", "statistics"]
        elif "manager" in role_lower:
            skills = ["leadership", "project management", "communication", "strategic planning"]
        else:
            skills = ["communication", "teamwork", "problem solving", "analytical thinking"]
            
        return [
            {
                "skill": skill,
                "demand_count": max(1, 25 - i * 2),
                "demand_percentage": max(5, 95 - i * 8)
            }
            for i, skill in enumerate(skills[:8])
        ]
