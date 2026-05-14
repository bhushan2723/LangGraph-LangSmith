import os
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()


class Config(BaseModel):
    groq_api_key: str = Field(default_factory=lambda: os.getenv("GROQ_API_KEY", ""))
    groq_model: str = Field(default_factory=lambda: os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"))
    
    langsmith_api_key: str = Field(default_factory=lambda: os.getenv("LANGSMITH_API_KEY", ""))
    langsmith_project: str = Field(default_factory=lambda: os.getenv("LANGSMITH_PROJECT", "medical-ai-agent"))
    langsmith_tracing: bool = Field(default_factory=lambda: os.getenv("LANGSMITH_TRACING", "false").lower() == "true")
    
    environment: str = Field(default_factory=lambda: os.getenv("ENVIRONMENT", "development"))
    log_level: str = Field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
    secret_key: str = Field(default_factory=lambda: os.getenv("SECRET_KEY", "dev-secret-key"))
    
    temperature: float = 0.1
    max_tokens: int = 2048
    max_context_length: int = 3000
    
    def validate(self):
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY is required!")
    
    class Config:
        extra = "ignore"


_config = None


def get_config():
    global _config
    if _config is None:
        _config = Config()
        _config.validate()
    return _config


config = get_config()