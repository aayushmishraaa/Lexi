from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings - UOIONHHC"""
    
    gemini_api_key: Optional[str] = ""
    exa_api_key: Optional[str] = ""
    database_url: str = "sqlite:///./lexi.db"
    max_file_size_mb: int = 10
    
    class Config:
        env_file = ".env"
        env_file_encoding = 'utf-8'
        case_sensitive = False
    
    @property
    def allowed_extensions(self):
        """Return list of allowed file extensions"""
        return [".pdf", ".docx"]


settings = Settings()
