from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./ndr.db"
    LLM_PROVIDER: str = "groq"
    OPENAI_API_KEY: str = ""
    GROQ_API_KEY: str = ""
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    WEBHOOK_SECRET: str = "devsecret"
    CHAT_BASE_URL: str = "http://localhost:5173/chat"
    TMS_BASE_URL: str = "http://localhost:8000/mock-tms"
    MAX_TURNS: int = 6
    TIMEOUT_HOURS: int = 2

    class Config:
        env_file = ".env"

settings = Settings()