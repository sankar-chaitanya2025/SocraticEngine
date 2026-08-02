from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "FastAPI Backend"
    
    class Config:
        env_file = ".env"

settings = Settings()
