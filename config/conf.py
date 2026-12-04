from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    OLLAMA_BASE_URL: str
    EMBEDDING_MODEL: str
    CHAT_MODEL: str

    class Config:
        env_file = ".env"

settings = Settings()
