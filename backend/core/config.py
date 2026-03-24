"""
Application configuration management
Uses pydantic-settings for environment variable management
"""

from pydantic_settings import BaseSettings
from functools import lru_cache
import secrets


class Settings(BaseSettings):
    """Application settings with validation"""

    # App Configuration
    APP_NAME: str = "Life Forge AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./life_forge.db"

    # Authentication
    GITHUB_CLIENT_ID: str = ""
    GITHUB_CLIENT_SECRET: str = ""
    NEXTAUTH_SECRET: str = secrets.token_urlsafe(32)  # Secure default
    NEXTAUTH_URL: str = "http://localhost:3000"

    # CORS - Use list[] syntax (Python 3.9+)
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:8000"]

    # Ollama (Local LLM)
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"
    OLLAMA_TIMEOUT: int = 120
    USE_OLLAMA: bool = True

    # OpenAI (Cloud LLM - optional)
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4-turbo-preview"

    # Supabase (optional cloud database)
    SUPABASE_URL: str = ""
    SUPABASE_KEY: str = ""

    # Vercel Deploy
    VERCEL_TOKEN: str = ""

    # File Storage
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE_MB: int = 10

    # Rate Limiting
    RATE_LIMIT_MAX: int = 100
    RATE_LIMIT_WINDOW_MS: int = 60000

    class Config:
        env_file = ".env"
        case_sensitive = True

    def validate_cors_origins(self) -> list[str]:
        """Validate and return CORS origins with proper formatting"""
        return [origin.rstrip('/') for origin in self.CORS_ORIGINS]


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance (singleton pattern)"""
    return Settings()


settings = get_settings()
