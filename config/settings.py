from pydantic import BaseSettings


class Settings(BaseSettings):
    OPENAI_API_KEY: str = ""
    BAML_API_KEY: str = ""
    MAX_TURNS: int = 20

    class Config:
        env_file = ".env"


settings = Settings()
