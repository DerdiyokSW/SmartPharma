import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Çevre değişkenlerinden uygulama ayarları"""
    
    # Veritabanı
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:password@localhost:5432/smartpharma"
    )
    
    # JWT - GÜVENLIK: Production'da mutlaka .env'den değer alınmalı!
    JWT_SECRET: str = os.getenv(
        "JWT_SECRET",
        "INSECURE-DEFAULT-CHANGE-IN-PRODUCTION-USE-ENV-FILE"
    )
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24
    
    # Redis
    REDIS_URL: str = os.getenv(
        "REDIS_URL",
        "redis://localhost:6379"
    )
    
    # Groq AI
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")  # Varsayılan model
    
    # Uygulama ayarları
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
