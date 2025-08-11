"""
Configuration settings for InterviewMate
"""
import os
from pathlib import Path
from typing import Optional
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Application settings"""
    
    # API Keys
    openai_api_key: Optional[str] = Field(None, env="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(None, env="ANTHROPIC_API_KEY")
    
    # Database
    database_url: str = Field("sqlite:///data/interviewmate.db", env="DATABASE_URL")
    
    # Application
    debug: bool = Field(False, env="DEBUG")
    log_level: str = Field("INFO", env="LOG_LEVEL")
    
    # Data directories
    data_dir: str = Field("data", env="DATA_DIR")
    logs_dir: str = Field("logs", env="LOGS_DIR")
    
    # Vector store settings
    vector_model_name: str = Field("all-MiniLM-L6-v2", env="VECTOR_MODEL_NAME")
    faiss_index_path: str = Field("data/faiss_index.bin", env="FAISS_INDEX_PATH")
    questions_data_path: str = Field("data/questions.pkl", env="QUESTIONS_DATA_PATH")
    
    # Generation settings
    default_api_provider: str = Field("openai", env="DEFAULT_API_PROVIDER")
    max_questions_per_type: int = Field(5, env="MAX_QUESTIONS_PER_TYPE")
    
    # Crawler settings
    crawler_delay_min: float = Field(1.0, env="CRAWLER_DELAY_MIN")
    crawler_delay_max: float = Field(3.0, env="CRAWLER_DELAY_MAX")
    respect_robots_txt: bool = Field(True, env="RESPECT_ROBOTS_TXT")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()

# Create necessary directories
def ensure_directories():
    """Create necessary directories if they don't exist"""
    Path(settings.data_dir).mkdir(exist_ok=True)
    Path(settings.logs_dir).mkdir(exist_ok=True)

# Call on import
ensure_directories()
