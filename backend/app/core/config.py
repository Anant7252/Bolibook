from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Automatically locate .env in backend directory or root directory
BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
BACKEND_ENV = BACKEND_DIR / ".env"
ROOT_ENV = BACKEND_DIR.parent / ".env"

class Settings(BaseSettings):
    PROJECT_NAME: str = "BoliBook API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    
    # AI & Speech credentials (auto-loaded from .env file, do not hardcode secrets here)
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.5-flash-lite"
    
    # Server configuration
    BACKEND_PORT: int = 8000
    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "*"
    ]
    
    # Default TTS voice
    DEFAULT_TTS_VOICE: str = "hi-IN-SwaraNeural"

    # Automatically loads from backend/.env or root .env
    model_config = SettingsConfigDict(
        env_file=[str(BACKEND_ENV), str(ROOT_ENV), ".env"],
        extra="ignore"
    )

settings = Settings()
