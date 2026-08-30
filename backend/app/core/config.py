import os
import hashlib
import json
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Multi-Agent Code Review API"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "super-secret-key-12345")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # DB Connect
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql+asyncpg://user:password@localhost:5432/codeguard")
    
    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

settings = Settings()
