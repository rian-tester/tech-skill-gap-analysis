"""
Configuration settings for the AI Skill Gap Analyst
"""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # App Info
    app_name: str = "AI-Powered Skill Gap Analyst"
    app_version: str = "1.0.0"
    app_description: str = "Advanced multi-agent system for comprehensive skill gap analysis"
    
    # API Configuration
    api_v1_prefix: str = "/api/v1"
    
    # CORS
    allowed_origins: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000"
    ]
    
    # OpenAI Configuration
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    
    # Upload Configuration
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    allowed_file_types: List[str] = [".pdf", ".docx", ".doc", ".txt"]
    
    # Security
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    
    # Database (if needed later)
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./skillgap.db")
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Create settings instance
settings = Settings()
