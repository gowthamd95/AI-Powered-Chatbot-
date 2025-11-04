"""
Application configuration and environment variables.
"""

import json
from pydantic import field_validator
from pydantic_settings import BaseSettings
from typing import List, Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    DEBUG: bool = False
    PROJECT_NAME: str = "Eloquent AI Chatbot"
    VERSION: str = "1.0.0"
    
    # Security
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # CORS - store as string, convert to list via validator
    CORS_ORIGINS_STR: str = "http://localhost:3000,http://localhost:3001"
    
    @property
    def CORS_ORIGINS(self) -> List[str]:
        """Parse CORS_ORIGINS from string format."""
        v = self.CORS_ORIGINS_STR
        if isinstance(v, list):
            return v
        if isinstance(v, str):
            # Try to parse as JSON array first
            v_stripped = v.strip()
            if v_stripped.startswith('['):
                try:
                    parsed = json.loads(v_stripped)
                    if isinstance(parsed, list):
                        return [str(origin).strip() for origin in parsed if origin]
                except json.JSONDecodeError:
                    pass
            # Otherwise treat as comma-separated string
            origins = [origin.strip().strip('"').strip("'") for origin in v.split(',')]
            return [origin for origin in origins if origin]  # Filter empty strings
        # Fallback
        return ["http://localhost:3000", "http://localhost:3001"]
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/chatbot_db"
    
    # Pinecone Configuration
    PINECONE_API_KEY: Optional[str] = None
    PINECONE_ENVIRONMENT: str = "us-east-1"
    PINECONE_INDEX: Optional[str] = None  # Index name (can also use PINECONE_INDEX_NAME)
    PINECONE_INDEX_NAME: Optional[str] = None  # Index name (alternative name)
    PINECONE_ENDPOINT: Optional[str] = None  # Full endpoint URL (e.g., https://ai-powered-chatbot-challenge-omkb0qe.svc.aped-4627-b74a.pinecone.io)
    
    @property
    def PINECONE_INDEX_NAME_FINAL(self) -> Optional[str]:
        """Get index name from either PINECONE_INDEX or PINECONE_INDEX_NAME."""
        return self.PINECONE_INDEX or self.PINECONE_INDEX_NAME
    
    @property
    def PINECONE_ENDPOINT_NORMALIZED(self) -> Optional[str]:
        """Normalize Pinecone endpoint URL - remove duplicate https:// and ensure proper format."""
        if not self.PINECONE_ENDPOINT:
            return None
        
        endpoint = self.PINECONE_ENDPOINT.strip()
        # Remove any duplicate https:// or http:// prefixes
        while endpoint.startswith('https://') or endpoint.startswith('http://'):
            endpoint = endpoint.replace('https://', '', 1).replace('http://', '', 1)
        
        # Ensure it starts with https:// (Pinecone requires HTTPS)
        if not endpoint.startswith('https://'):
            endpoint = 'https://' + endpoint
        
        # Remove trailing slashes
        endpoint = endpoint.rstrip('/')
        
        return endpoint
    
    # LLM Configuration (Ollama or OpenAI)
    LLM_PROVIDER: str = "ollama"  # "ollama" or "openai"
    LLM_MODEL: str = "llama3.2"  # Model name for Ollama (e.g., "llama3.2") or OpenAI (e.g., "gpt-4o-mini")
    OLLAMA_BASE_URL: str = "http://localhost:11434"  # Ollama API endpoint
    OLLAMA_EMBEDDING_MODEL: str = "nomic-embed-text"  # Ollama embedding model (default: nomic-embed-text with 768 dimensions)
    
    # OpenAI Configuration (optional fallback)
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"  # Updated to gpt-4o-mini
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"  # Updated to text-embedding-3-small (1536 dimensions)
    
    # LLM Generation Parameters
    MAX_TOKENS: int = 500
    TEMPERATURE: float = 0.7
    
    # RAG Configuration
    RAG_TOP_K: int = 5  # Number of relevant chunks to retrieve
    RAG_MIN_SCORE: float = 0.7  # Minimum similarity score for retrieval
    CHUNK_SIZE: int = 400  # Target chunk size in tokens (300-500 range)
    CHUNK_OVERLAP: int = 50  # Overlap between chunks in tokens
    
    # Chat Configuration
    MAX_CHAT_HISTORY_LENGTH: int = 50  # Maximum messages per conversation
    
    class ConfigDict:
        env_file = ".env"
        case_sensitive = True


# Create settings instance with error handling
try:
    settings = Settings()
    # Convert CORS_ORIGINS property to actual list for middleware
    _cors_origins_list = settings.CORS_ORIGINS
    if not isinstance(_cors_origins_list, list):
        _cors_origins_list = ["http://localhost:3000", "http://localhost:3001"]
    # Store as attribute for easier access
    settings._cors_origins_list = _cors_origins_list
except Exception as e:
    import logging
    logging.error(f"Error loading settings: {e}")
    # Fallback to minimal settings if there's an error
    settings = Settings(
        SECRET_KEY="dev-secret-key-change-in-production",
        CORS_ORIGINS_STR="http://localhost:3000,http://localhost:3001"
    )
    settings._cors_origins_list = ["http://localhost:3000", "http://localhost:3001"]



