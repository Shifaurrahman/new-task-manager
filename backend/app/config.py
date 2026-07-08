from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # --- Database ---
    DATABASE_URL: str = "sqlite:///./task_manager.db"

    # --- Hermes Agent API server (started via `hermes` on this machine) ---
    HERMES_API_URL: str = "http://localhost:8642/v1/chat/completions"
    HERMES_API_KEY: str = "change-me-local-dev"
    HERMES_MODEL: str = "hermes"

    class Config:
        env_file = ".env"


settings = Settings()