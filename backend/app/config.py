from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    
    llm_provider: str = "openai"
    llm_model: str = "gpt-4o-mini"
    llm_temperature: float = 0.7
    max_tokens: int = 500
    
    database_url: str = "sqlite+aiosqlite:///./debates.db"
    
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    
    max_debate_rounds: int = 5
    opening_statement_max_tokens: int = 150
    closing_statement_max_tokens: int = 150
    argument_max_tokens: int = 200
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]


settings = Settings()
