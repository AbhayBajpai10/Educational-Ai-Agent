from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str="Educational AI Agent"
    environment: str="dev"
    database_url: str
    google_client_id: str
    google_client_secret: str
    redis_url: str
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    gemini_api_key: str
    model_config = SettingsConfigDict(env_file=".env")

settings=Settings()