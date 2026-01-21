"""Application configuration settings"""
from typing import List
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application Info
    APP_NAME: str = "Mobile Data Segmentation API"
    APP_VERSION: str = "1.0.0"
    
    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8001  # Port 8000 ve 3000 başka projeler tarafından kullanılıyor
    API_RELOAD: bool = True
    API_V1_PREFIX: str = "/api/v1"
    
    # Data Configuration
    DATA_PATH: str = "./data/final_filtered"
    
    # CORS Configuration
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://localhost:8001",
    ]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: List[str] = ["*"]
    CORS_ALLOW_HEADERS: List[str] = ["*"]
    
    # Query Configuration
    MAX_USERS_RETURN: int = 100000  # Maximum number of user IDs to return
    DEFAULT_ACCURACY_THRESHOLD: float = 1000.0  # Default horizontal accuracy in meters
    
    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def data_path_obj(self) -> Path:
        """Return Path object for data directory"""
        return Path(self.DATA_PATH)


# Global settings instance
settings = Settings()

