import os
from typing import Dict, List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Beauty AI Assistant"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"
    
    # LLM Providers
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    TOGETHER_API_KEY: Optional[str] = None
    
    # LLM Models Configuration
    LLM_MODELS: Dict = {
        "openai": {
            "gpt-4": {"context_window": 128000, "cost_per_1k_input": 0.03, "cost_per_1k_output": 0.06},
            "gpt-4-turbo": {"context_window": 128000, "cost_per_1k_input": 0.01, "cost_per_1k_output": 0.03},
            "gpt-3.5-turbo": {"context_window": 16385, "cost_per_1k_input": 0.0015, "cost_per_1k_output": 0.002}
        },
        "anthropic": {
            "claude-3-opus": {"context_window": 200000, "cost_per_1k_input": 0.015, "cost_per_1k_output": 0.075},
            "claude-3-sonnet": {"context_window": 200000, "cost_per_1k_input": 0.003, "cost_per_1k_output": 0.015},
            "claude-3-haiku": {"context_window": 200000, "cost_per_1k_input": 0.00025, "cost_per_1k_output": 0.00125}
        }
    }
    
    # Default LLM Settings
    DEFAULT_LLM_PROVIDER: str = "openai"
    DEFAULT_LLM_MODEL: str = "gpt-4-turbo"
    LLM_TEMPERATURE: float = 0.7
    LLM_MAX_TOKENS: int = 2000
    
    # RAG Configuration
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    CHROMA_COLLECTION_NAME: str = "beauty_knowledge_base"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    TOP_K_RESULTS: int = 5
    
    # MCP Configuration
    MCP_SERVERS: Dict = {
        "beauty_tools": {
            "command": "python",
            "args": ["./mcp/servers/beauty_tools_server.py"],
            "env": {}
        }
    }
    
    # Database
    DATABASE_URL: str = "sqlite:///./beauty_ai.db"  # Default to SQLite for easy setup
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Cache
    CACHE_TTL: int = 3600  # 1 hour
    CACHE_MAX_SIZE: int = 1000
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_HOUR: int = 1000
    
    # Monitoring
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090
    
    # External APIs
    INCIDECODER_API_KEY: Optional[str] = None
    SEPHORA_API_KEY: Optional[str] = None
    COSDNA_API_KEY: Optional[str] = None
    
    # Streamlit
    STREAMLIT_PORT: int = 8501
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()