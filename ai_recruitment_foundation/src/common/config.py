from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    APP_NAME: str = "AI-Recruitment-Foundation"
    DATABASE_URL: str = "postgresql://user:pass@localhost:5432/db"
    PINECONE_API_KEY: str = ""
    PINECONE_ENV: str = ""
    ENCRYPTION_KEY: str = "" # Should be 32-byte base64 encoded
    
    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()