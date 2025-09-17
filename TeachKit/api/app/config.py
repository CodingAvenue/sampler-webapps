from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    ai_host: str = "localhost"
    ai_port: int = 8001
    ai_model: str = "llama3.1:8b"
    ai_api_endpoint: str = "/api/generate"

    class Config:
        env_file = ".env"

settings = Settings()