from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "AetherGuard Enterprise"
    SECRET_KEY: str
    SUPABASE_URL: str
    SUPABASE_SERVICE_ROLE_KEY: str
    GEMINI_API_KEY: str
    ALLOWED_HOSTS: str = "http://localhost:3000"
    @property
    def cors_origins(self) -> List[str]:
        return [item.strip() for item in self.ALLOWED_HOSTS.split(",")]

    class Config:
        env_file = ".env"

settings = Settings()