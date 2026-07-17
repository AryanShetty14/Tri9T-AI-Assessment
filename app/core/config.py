from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str
    mongo_uri: str
    gemini_api_key: str
    gemini_model: str = "gemini-3.1-flash-lite"

    class Config:
        env_file = ".env"


settings = Settings()