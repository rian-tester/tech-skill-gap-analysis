"""
Configuration settings for the AI Skill Gap Analyst
"""

from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List, Union, Optional
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # App Info
    app_name: str = "AI-Powered Skill Gap Analyst"
    app_version: str = "1.0.0"
    app_description: str = "Advanced multi-agent system for comprehensive skill gap analysis"
    
    # API Configuration
    api_v1_prefix: str = "/api/v1"
    
    # Application Environment
    app_env: str = "development"
    
    # CORS - can be set from env as comma-separated string or JSON array
    allowed_origins: Union[List[str], str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000"
    ]
    
    @field_validator('allowed_origins', mode='before')
    @classmethod
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            # Handle both comma-separated and JSON array formats
            if v.startswith('[') and v.endswith(']'):
                import json
                return json.loads(v)
            return [origin.strip() for origin in v.split(',')]
        return v
    
    # OpenAI Configuration
    openai_api_key: str = ""
    
    # Compatibility property for uppercase access
    @property
    def OPENAI_API_KEY(self) -> str:
        """Compatibility property for uppercase access"""
        return self.openai_api_key
    
    # Upload Configuration
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    allowed_file_types: Union[List[str], str] = [".pdf", ".docx", ".doc", ".txt"]
    
    @field_validator('allowed_file_types', mode='before')
    @classmethod
    def parse_file_types(cls, v):
        if isinstance(v, str):
            return [ft.strip() for ft in v.split(',')]
        return v
    
    # Security
    secret_key: str = "your-secret-key-here"
    
    # Database
    database_url: str = "sqlite:///./skillgap.db"
    
    # Logging
    log_level: str = "INFO"
    
    # API Rate Limiting
    cv_analysis_rate_limit: int = 10
    gap_analysis_rate_limit: int = 20
    report_generation_rate_limit: int = 5
    
    # External API Keys (Optional - for market intelligence)
    linkedin_api_key: Optional[str] = None
    glassdoor_api_key: Optional[str] = None
    indeed_api_key: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        # Allow extra fields from .env that aren't defined in the model
        extra = "ignore"


# Create settings instance
settings = Settings()
