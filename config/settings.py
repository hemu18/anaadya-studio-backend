from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # OpenAI
    OPENAI_API_KEY: str = "sk-placeholder"

    # Cloudinary
    CLOUDINARY_CLOUD_NAME: str = "placeholder"
    CLOUDINARY_API_KEY: str = "placeholder"
    CLOUDINARY_API_SECRET: str = "placeholder"

    # App
    FRONTEND_URL: str = "http://localhost:5173"
    SESSION_EXPIRY_HOURS: int = 2
    MAX_GENERATION_ATTEMPTS: int = 3
    APP_ENV: str = "development"

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings():
    return Settings()


settings = get_settings()
