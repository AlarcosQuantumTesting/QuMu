import os
from typing import Optional


class Config:
    """Application configuration"""
    
    # Server configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8503"))
    RELOAD: bool = os.getenv("RELOAD", "False").lower() in ("true", "1", "yes")
    
    # API Keys
    GEMINI_API_KEY: Optional[str] = os.getenv(
        "GEMINI_API_KEY"
    )
    
    # CORS configuration
    CORS_ORIGINS: list = os.getenv("CORS_ORIGINS", "*").split(",")
    
    # Application settings
    APP_NAME: str = "Mutation Analytics API"
    VERSION: str = "1.0.0"
    
    # File processing
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", 10 * 1024 * 1024))  # 10MB
    ALLOWED_EXTENSIONS: set = {".csv"}
    
    # Mutation analysis defaults
    DEFAULT_THRESHOLD: float = 0.05


# Create a single config instance
config = Config()
