"""
Job Scraper Configuration
Contains scraping configuration and site-specific settings
"""

# Job site configurations for Indonesian market
INDEED_CONFIG = {
    "base_url": "https://id.indeed.com/jobs",
    "search_params": {
        "q": "{role}",
        "l": "{location}",
        "limit": "50",
        "sort": "date"
    },
    "selectors": {
        "job_cards": "div[data-jk]",
        "title": "h2 a span[title], a[data-jk] span, .jobTitle a span",
        "company": ".companyName a, .companyName span",
        "location": ".companyLocation",
        "salary": ".salary-snippet, .estimated-salary",
        "description": ".job-snippet"
    }
}

GLASSDOOR_CONFIG = {
    "base_url": "https://www.glassdoor.com/Job/indonesia-jobs-SRCH_IL.0,9_IN113.htm",
    "search_params": {
        "q": "{role}",
        "l": "{location}"
    },
    "selectors": {
        "job_cards": ".react-job-listing",
        "title": ".jobTitle, [data-test='job-title']",
        "company": ".employerName, [data-test='employer-name']",
        "location": ".location, [data-test='job-location']",
        "salary": ".salaryEstimate, [data-test='salary-estimate']",
        "description": ".jobDescription, [data-test='job-description']"
    }
}

# HTTP session configuration
SESSION_CONFIG = {
    "timeout": 30,
    "headers": {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate, br",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }
}

# Skill patterns for extraction
SKILL_PATTERNS = {
    'Unity': r'\bUnity\b',
    'Unreal': r'\bUnreal\b',
    'AWS': r'\bAWS\b',
    'Python': r'\bPython\b',
    'JavaScript': r'\bJavaScript\b',
    'Java': r'\bJava\b',
    'C#': r'\bC#\b',
    'C++': r'\bC\+\+\b',
    'React': r'\bReact\b',
    'Angular': r'\bAngular\b',
    'Vue': r'\bVue\b',
    'Node.js': r'\bNode\.js\b',
    'Docker': r'\bDocker\b',
    'Kubernetes': r'\bKubernetes\b',
    'Git': r'\bGit\b',
    'SQL': r'\bSQL\b',
    'MongoDB': r'\bMongoDB\b',
    'PostgreSQL': r'\bPostgreSQL\b',
    'Azure': r'\bAzure\b',
    'GCP': r'\bGCP\b',
    'Machine Learning': r'\b(Machine Learning|ML)\b',
    'AI': r'\b(AI|Artificial Intelligence)\b',
    'DevOps': r'\bDevOps\b',
    'Android': r'\bAndroid\b',
    'iOS': r'\biOS\b',
    'Flutter': r'\bFlutter\b',
    'Dart': r'\bDart\b',
    'Swift': r'\bSwift\b',
    'Kotlin': r'\bKotlin\b'
}

# Cache configuration
CACHE_CONFIG = {
    "ttl_hours": 2,
    "max_entries": 100
}

# Mock data for fallback (realistic Indonesian job market data)
MOCK_DATA_TEMPLATE = {
    "total_job_listings": 15,
    "salary_analysis": {
        "min_salary": 8000000,  # 8M IDR
        "max_salary": 25000000,  # 25M IDR  
        "average_salary": 15000000,  # 15M IDR
        "median_salary": 14000000,  # 14M IDR
        "sample_size": 8
    },
    "skill_demand": {
        "top_skills": {
            "Unity": {"mentions": 12, "percentage": 80.0, "demand_level": "high"},
            "C#": {"mentions": 10, "percentage": 66.7, "demand_level": "high"},
            "Unreal": {"mentions": 8, "percentage": 53.3, "demand_level": "high"},
            "JavaScript": {"mentions": 6, "percentage": 40.0, "demand_level": "medium"},
            "AWS": {"mentions": 4, "percentage": 26.7, "demand_level": "medium"}
        },
        "total_unique_skills": 8
    },
    "location_distribution": {
        "top_locations": {
            "Jakarta": {"job_count": 8, "percentage": 53.3},
            "Remote": {"job_count": 4, "percentage": 26.7},
            "Bandung": {"job_count": 2, "percentage": 13.3},
            "Surabaya": {"job_count": 1, "percentage": 6.7}
        },
        "remote_percentage": 26.7
    },
    "data_freshness": "mock_data",
    "source": "fallback_mock",
    "note": "Mock data provided due to scraping issues"
}
