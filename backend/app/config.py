"""Application configuration."""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Gemini API
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.8-flash"
    
    # Database
    database_url: str = "sqlite:///./buildready.db"
    
    # GitHub API
    github_api_base_url: str = "https://api.github.com"
    github_token: str = ""  # Optional: for authenticated GitHub API access
    
    # CORS
    frontend_url: str = "http://localhost:3000"
    
    # API Settings
    max_file_size: int = 1024 * 1024  # 1MB
    max_files_to_fetch: int = 50
    request_timeout: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
