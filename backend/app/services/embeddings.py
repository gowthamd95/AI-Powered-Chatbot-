"""
Embeddings service for generating embeddings using Ollama (or OpenAI as fallback).
"""

import logging
from typing import List, Optional
import os
import requests

from app.core.config import settings

logger = logging.getLogger(__name__)

# Try to import OpenAI (optional fallback)
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    OpenAI = None


class EmbeddingsService:
    """Service for generating embeddings using Ollama or OpenAI (fallback)."""
    
    def __init__(self):
        """Initialize embeddings client (Ollama preferred, OpenAI fallback)."""
        self.provider = "ollama"  # Default to Ollama
        self.ollama_base_url = settings.OLLAMA_BASE_URL if hasattr(settings, 'OLLAMA_BASE_URL') else "http://localhost:11434"
        self.ollama_embedding_model = settings.OLLAMA_EMBEDDING_MODEL if hasattr(settings, 'OLLAMA_EMBEDDING_MODEL') else 'nomic-embed-text'  # Default embedding model
        self.openai_client = None
        
        # Test Ollama connection with retries and auto-pull model
        try:
            from app.utils.ollama_utils import check_ollama_connection, ensure_model_available
            
            # Check connection with retries
            if check_ollama_connection(self.ollama_base_url, timeout=10, retries=3):
                # Ensure embedding model is available (auto-pull if needed)
                if ensure_model_available(self.ollama_base_url, self.ollama_embedding_model, auto_pull=True):
                    logger.info(f"✅ Ollama embeddings service initialized at {self.ollama_base_url} with model {self.ollama_embedding_model}")
                    self.provider = "ollama"
                else:
                    logger.warning(f"Embedding model '{self.ollama_embedding_model}' not available. Falling back to OpenAI if configured.")
                    self.provider = "openai" if OPENAI_AVAILABLE and settings.OPENAI_API_KEY else None
            else:
                logger.warning(f"Ollama not responding at {self.ollama_base_url}. Falling back to OpenAI if configured.")
                self.provider = "openai" if OPENAI_AVAILABLE and settings.OPENAI_API_KEY else None
        except ImportError:
            # Fallback to simple connection test if utils not available
            try:
                response = requests.get(f"{self.ollama_base_url}/api/tags", timeout=5)
                if response.status_code == 200:
                    logger.info(f"Ollama embeddings service initialized at {self.ollama_base_url} with model {self.ollama_embedding_model}")
                    self.provider = "ollama"
                else:
                    logger.warning(f"Ollama not responding. Falling back to OpenAI if configured.")
                    self.provider = "openai" if OPENAI_AVAILABLE and settings.OPENAI_API_KEY else None
            except Exception as e:
                logger.warning(f"Failed to connect to Ollama at {self.ollama_base_url}: {e}")
                logger.warning("Falling back to OpenAI if configured.")
                self.provider = "openai" if OPENAI_AVAILABLE and settings.OPENAI_API_KEY else None
        except Exception as e:
            logger.warning(f"Failed to initialize Ollama embeddings: {e}")
            logger.warning("Falling back to OpenAI if configured.")
            self.provider = "openai" if OPENAI_AVAILABLE and settings.OPENAI_API_KEY else None
        
        # Initialize OpenAI client as fallback
        if self.provider == "openai" and OPENAI_AVAILABLE and settings.OPENAI_API_KEY:
            try:
                # Remove proxy environment variables to prevent errors
                proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'ALL_PROXY', 'all_proxy']
                original_proxy_values = {}
                for var in proxy_vars:
                    if var in os.environ:
                        original_proxy_values[var] = os.environ.pop(var)
                
                try:
                    self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY.strip())
                    logger.info("OpenAI embeddings client initialized as fallback")
                finally:
                    # Restore proxy environment variables
                    for var, value in original_proxy_values.items():
                        os.environ[var] = value
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI embeddings client: {e}")
                self.provider = None
        
        if self.provider is None:
            logger.error("No embeddings provider available. Embeddings will fail.")
    
    def create_embedding(self, text: str) -> Optional[List[float]]:
        """
        Create embedding for a single text chunk.
        
        Args:
            text: Text to embed
        
        Returns:
            Embedding vector or None if error
        """
        if self.provider == "ollama":
            return self._create_ollama_embedding(text)
        elif self.provider == "openai" and self.openai_client:
            return self._create_openai_embedding(text)
        else:
            logger.error("No embeddings provider available")
            return None
    
    def _create_ollama_embedding(self, text: str) -> Optional[List[float]]:
        """Create embedding using Ollama API."""
        try:
            response = requests.post(
                f"{self.ollama_base_url}/api/embeddings",
                json={
                    "model": self.ollama_embedding_model,
                    "prompt": text
                },
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                embedding = data.get("embedding")
                if embedding:
                    logger.debug(f"Generated Ollama embedding with {len(embedding)} dimensions")
                    return embedding
                else:
                    logger.error("Ollama response missing embedding data")
                    return None
            elif response.status_code == 404:
                error_msg = response.text.lower()
                if "model" in error_msg and "not found" in error_msg:
                    logger.error(f"❌ Embedding model '{self.ollama_embedding_model}' not found")
                    logger.error(f"   Run: ollama pull {self.ollama_embedding_model}")
                    # Try to auto-pull if possible (avoid infinite recursion)
                    try:
                        from app.utils.ollama_utils import ensure_model_available
                        # Only auto-pull if we haven't already tried
                        if not hasattr(self, '_auto_pulling'):
                            self._auto_pulling = True
                            if ensure_model_available(self.ollama_base_url, self.ollama_embedding_model, auto_pull=True):
                                logger.info(f"✅ Model '{self.ollama_embedding_model}' auto-pulled successfully")
                                delattr(self, '_auto_pulling')
                                # Retry the embedding request once
                                return self._create_ollama_embedding(text)
                            delattr(self, '_auto_pulling')
                    except Exception:
                        if hasattr(self, '_auto_pulling'):
                            delattr(self, '_auto_pulling')
                return None
            else:
                logger.error(f"Ollama embeddings API returned status {response.status_code}: {response.text}")
                return None
        except requests.exceptions.ConnectionError as e:
            error_str = str(e).lower()
            if "connection refused" in error_str or "errno 111" in error_str:
                logger.error(f"❌ Connection refused to Ollama at {self.ollama_base_url}")
                logger.error(f"   Ensure Ollama is running and accessible")
            elif "name resolution" in error_str or "failed to resolve" in error_str:
                logger.error(f"❌ DNS resolution failed for Ollama URL: {self.ollama_base_url}")
                logger.error(f"   Check OLLAMA_BASE_URL configuration")
            else:
                logger.error(f"Connection error to Ollama: {e}")
            return None
        except Exception as e:
            logger.error(f"Error creating Ollama embedding: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return None
    
    def _create_openai_embedding(self, text: str) -> Optional[List[float]]:
        """Create embedding using OpenAI API (fallback)."""
        try:
            model = settings.OPENAI_EMBEDDING_MODEL or "text-embedding-3-small"
            response = self.openai_client.embeddings.create(
                model=model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Error creating OpenAI embedding: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return None
    
    def create_embeddings_batch(self, texts: List[str]) -> List[Optional[List[float]]]:
        """
        Create embeddings for multiple texts (batched).
        
        Args:
            texts: List of texts to embed
        
        Returns:
            List of embedding vectors (None for failed embeddings)
        """
        if self.provider == "ollama":
            # Ollama doesn't support true batching, so process sequentially
            # But we can use asyncio or threading for parallel requests
            embeddings = []
            for text in texts:
                embedding = self._create_ollama_embedding(text)
                embeddings.append(embedding)
            return embeddings
        elif self.provider == "openai" and self.openai_client:
            try:
                model = settings.OPENAI_EMBEDDING_MODEL or "text-embedding-3-small"
                # OpenAI supports batching up to 2048 texts per request
                # For now, process in batches of 100
                batch_size = 100
                all_embeddings = []
                
                for i in range(0, len(texts), batch_size):
                    batch = texts[i:i + batch_size]
                    response = self.openai_client.embeddings.create(
                        model=model,
                        input=batch
                    )
                    batch_embeddings = [item.embedding for item in response.data]
                    all_embeddings.extend(batch_embeddings)
                
                return all_embeddings
            except Exception as e:
                logger.error(f"Error creating embeddings batch: {e}")
                import traceback
                logger.error(traceback.format_exc())
                return [None] * len(texts)
        else:
            logger.error("No embeddings provider available")
            return [None] * len(texts)


# Singleton instance
_embeddings_service: Optional[EmbeddingsService] = None


def get_embeddings_service() -> EmbeddingsService:
    """Get or create embeddings service instance."""
    global _embeddings_service
    if _embeddings_service is None:
        _embeddings_service = EmbeddingsService()
    return _embeddings_service

