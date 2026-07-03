from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql://lumen:lumen@localhost:5432/lumen"
    redis_url: str = "redis://localhost:6379/0"
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    class Config:
        env_file = ".env"


settings = Settings()
