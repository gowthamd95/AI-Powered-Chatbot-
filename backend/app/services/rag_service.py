"""
RAG (Retrieval-Augmented Generation) service for knowledge retrieval.
Integrates with Pinecone vector database.
"""

import logging
from typing import List, Dict, Optional

try:
    # For pinecone-client >= 3.0
    from pinecone import Pinecone
    PINECONE_V3 = True
except ImportError:
    # For pinecone-client < 3.0 (e.g., 2.2.4)
    try:
        import pinecone
        PINECONE_V3 = False
        Pinecone = None  # We'll use pinecone.init() instead
    except ImportError:
        pinecone = None
        PINECONE_V3 = False
        Pinecone = None

from app.core.config import settings

logger = logging.getLogger(__name__)


class RAGService:
    """Service for retrieving relevant context from Pinecone vector database."""
    
    def __init__(self):
        """Initialize Pinecone client with support for endpoint URL."""
        try:
            if not settings.PINECONE_API_KEY:
                logger.warning("Pinecone API key not configured - RAG service will return empty context")
                self.pc = None
                self.index = None
                return
            
            # Get index name from either PINECONE_INDEX or PINECONE_INDEX_NAME
            index_name = settings.PINECONE_INDEX_NAME_FINAL if hasattr(settings, 'PINECONE_INDEX_NAME_FINAL') else (settings.PINECONE_INDEX or settings.PINECONE_INDEX_NAME)
            
            if not index_name:
                logger.warning("Pinecone index name not configured - RAG service will return empty context")
                self.pc = None
                self.index = None
                return
            
            if PINECONE_V3 and Pinecone:
                # Pinecone v3+ API
                # Use normalized endpoint to avoid duplicate https:// issues
                endpoint = getattr(settings, 'PINECONE_ENDPOINT_NORMALIZED', None) or settings.PINECONE_ENDPOINT
                
                try:
                    # Initialize Pinecone client
                    self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
                    
                    # Connect to index
                    # Pinecone v3 automatically uses the correct endpoint based on API key
                    # but we can verify the endpoint is configured correctly
                    if endpoint:
                        # Extract hostname for logging
                        endpoint_host = endpoint.replace("https://", "").replace("http://", "").split("/")[0]
                        logger.info(f"Connecting to Pinecone v3 index: {index_name} via endpoint: {endpoint_host}")
                    else:
                        logger.info(f"Connecting to Pinecone v3 index: {index_name} (using default endpoint)")
                    
                    self.index = self.pc.Index(index_name)
                    
                    # Test connection with a simple describe operation
                    try:
                        index_stats = self.index.describe_index_stats()
                        logger.info(f"✅ Successfully connected to Pinecone v3 index: {index_name}")
                        logger.debug(f"Index stats: {index_stats}")
                    except Exception as stats_error:
                        logger.warning(f"Connected to Pinecone but failed to get index stats: {stats_error}")
                        logger.info("Connection may still work for queries")
                        
                except Exception as init_error:
                    error_msg = str(init_error).lower()
                    if "name resolution" in error_msg or "failed to resolve" in error_msg:
                        logger.error(f"❌ Pinecone DNS resolution failed. Check endpoint URL: {endpoint}")
                        logger.error(f"   Ensure PINECONE_ENDPOINT is correct (e.g., https://your-index.svc.environment.pinecone.io)")
                        raise
                    elif "invalid url" in error_msg or "malformed" in error_msg:
                        logger.error(f"❌ Invalid Pinecone endpoint URL: {endpoint}")
                        logger.error(f"   Ensure endpoint starts with https:// and has no duplicate prefixes")
                        raise
                    else:
                        raise
            elif pinecone:
                # Pinecone v2 API (pinecone-client 2.2.4)
                # For v2, endpoint URL format: https://<index-name>-<project-id>.svc.<environment>.pinecone.io
                # We use environment and let Pinecone construct the URL
                init_params = {
                    "api_key": settings.PINECONE_API_KEY,
                    "environment": settings.PINECONE_ENVIRONMENT
                }
                
                # If endpoint is provided, extract environment if possible
                # Otherwise use the configured environment
                if settings.PINECONE_ENDPOINT:
                    # Parse endpoint to extract environment if needed
                    endpoint_parts = settings.PINECONE_ENDPOINT.replace("https://", "").split(".")
                    if len(endpoint_parts) > 2:
                        # Extract environment from endpoint (e.g., aped-4627-b74a from *.aped-4627-b74a.pinecone.io)
                        potential_env = endpoint_parts[0].split("-")[-1] if "-" in endpoint_parts[0] else settings.PINECONE_ENVIRONMENT
                        logger.info(f"Using Pinecone endpoint: {settings.PINECONE_ENDPOINT}")
                
                pinecone.init(**init_params)
                self.pc = pinecone
                self.index = pinecone.Index(index_name)
                logger.info(f"Connected to Pinecone v2 index: {index_name}")
            else:
                raise ImportError("Pinecone package not installed")
        except Exception as e:
            logger.error(f"Failed to initialize Pinecone: {e}")
            import traceback
            logger.error(traceback.format_exc())
            self.pc = None
            self.index = None
    
    def _embed_query(self, query: str) -> List[float]:
        """
        Embed a query using the embeddings service (Ollama or OpenAI fallback).
        """
        try:
            from app.services.embeddings import get_embeddings_service
            
            embeddings_service = get_embeddings_service()
            embedding = embeddings_service.create_embedding(query)
            
            if embedding is None:
                logger.error("Failed to generate embedding for query")
                # Fallback: return dummy embedding with default dimension
                # Ollama nomic-embed-text has 768 dimensions, OpenAI has 1536
                # Use 768 as default for Ollama
                return [0.0] * 768
            
            return embedding
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            import traceback
            logger.error(traceback.format_exc())
            # Fallback: return dummy embedding (768 dimensions for Ollama nomic-embed-text)
            return [0.0] * 768
    
    async def retrieve_context(
        self,
        query: str,
        top_k: int = None,
        min_score: float = None
    ) -> List[Dict]:
        """
        Retrieve relevant context from Pinecone for a given query.
        
        Args:
            query: User's question
            top_k: Number of results to retrieve (defaults to config)
            min_score: Minimum similarity score (defaults to config)
        
        Returns:
            List of relevant context chunks with metadata
        """
        try:
            # If Pinecone is not initialized, return empty context
            if not self.index:
                logger.warning("Pinecone index not available - returning empty context")
                return []
            
            # Get configuration
            top_k = top_k or settings.RAG_TOP_K
            min_score = min_score or settings.RAG_MIN_SCORE
            
            # Generate embedding for query
            query_embedding = self._embed_query(query)
            
            # Query Pinecone with error handling for v2 API
            try:
                if PINECONE_V3:
                    results = self.index.query(
                        vector=query_embedding,
                        top_k=top_k,
                        include_metadata=True
                    )
                else:
                    # Pinecone v2 API
                    results = self.index.query(
                        vector=query_embedding,
                        top_k=top_k,
                        include_metadata=True
                    )
            except Exception as query_error:
                logger.error(f"Pinecone query error: {query_error}")
                # Return empty results on query error
                return []
            
            # Filter by minimum score and format results
            context_chunks = []
            for match in results.get("matches", []):
                score = match.get("score", 0.0)
                
                if score >= min_score:
                    metadata = match.get("metadata", {})
                    context_chunks.append({
                        "text": metadata.get("text", ""),
                        "source": metadata.get("source", "unknown"),
                        "category": metadata.get("category", "general"),
                        "score": score,
                        "id": match.get("id", "")  # Store Pinecone chunk ID
                    })
            
            logger.info(f"Retrieved {len(context_chunks)} relevant chunks for query")
            return context_chunks
            
        except Exception as e:
            logger.error(f"Error retrieving context from Pinecone: {e}")
            # Return empty list on error to allow graceful degradation
            return []
    
    def format_context_for_llm(self, context_chunks: List[Dict]) -> str:
        """
        Format retrieved context chunks into a prompt for the LLM.
        
        Args:
            context_chunks: List of context dictionaries
        
        Returns:
            Formatted context string
        """
        if not context_chunks:
            return "No relevant context found."
        
        formatted_context = "Relevant information from knowledge base:\n\n"
        
        for i, chunk in enumerate(context_chunks, 1):
            category = chunk.get("category", "General")
            text = chunk.get("text", "")
            formatted_context += f"[{i}] Category: {category}\n{text}\n\n"
        
        return formatted_context
    
    async def upsert_vectors(
        self,
        vectors: List[Dict]
    ) -> bool:
        """
        Upsert vectors to Pinecone index.
        
        Args:
            vectors: List of vector dictionaries with 'id', 'values', and 'metadata' keys
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.index:
                logger.error("Pinecone index not available")
                return False
            
            # Upsert vectors to Pinecone
            self.index.upsert(vectors=vectors)
            logger.info(f"Upserted {len(vectors)} vectors to Pinecone")
            return True
        except Exception as e:
            logger.error(f"Error upserting vectors to Pinecone: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return False


# Singleton instance
_rag_service: Optional[RAGService] = None


def get_rag_service() -> RAGService:
    """Get or create RAG service instance."""
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService()
    return _rag_service

