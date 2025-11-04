"""
LLM service for generating responses using Ollama (Llama 3) or OpenAI API with RAG context.
"""

import logging
from typing import List, Dict, Optional
import os

from app.core.config import settings
from app.services.rag_service import get_rag_service

logger = logging.getLogger(__name__)

# Try to import Ollama and OpenAI (optional fallback)
try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    logger.warning("Ollama library not available. Install with: pip install ollama")

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI library not available. Install with: pip install openai")


class LLMService:
    """Service for generating AI responses using LLM with RAG context."""
    
    def __init__(self):
        """Initialize LLM client (Ollama or OpenAI)."""
        self.provider = settings.LLM_PROVIDER.lower() if hasattr(settings, 'LLM_PROVIDER') else "ollama"
        self.llm_model = settings.LLM_MODEL if hasattr(settings, 'LLM_MODEL') else "llama3.2"
        self.ollama_base_url = settings.OLLAMA_BASE_URL if hasattr(settings, 'OLLAMA_BASE_URL') else "http://localhost:11434"
        
        # Initialize Ollama client if provider is ollama
        if self.provider == "ollama":
            if not OLLAMA_AVAILABLE:
                logger.error("Ollama library not available. Install with: pip install ollama")
                logger.error("LLM service will be disabled. Please install ollama package.")
                self.provider = None
                self.ollama_client = None
                self.openai_client = None
            else:
                # Test Ollama connection with retries and auto-pull model
                try:
                    from app.utils.ollama_utils import (
                        check_ollama_connection, 
                        ensure_model_available,
                        get_ollama_client
                    )
                    
                    # Check connection with retries
                    if check_ollama_connection(self.ollama_base_url, timeout=10, retries=3):
                        # Ensure LLM model is available (auto-pull if needed)
                        if ensure_model_available(self.ollama_base_url, self.llm_model, auto_pull=True):
                            # Initialize Ollama client with proper host configuration
                            try:
                                self.ollama_client = get_ollama_client(self.ollama_base_url)
                                logger.info(f"✅ Ollama initialized successfully at {self.ollama_base_url} with model {self.llm_model}")
                                self.openai_client = None
                            except Exception as client_error:
                                logger.error(f"Failed to initialize Ollama client: {client_error}")
                                self.provider = None
                                self.ollama_client = None
                                self.openai_client = None
                        else:
                            logger.warning(f"LLM model '{self.llm_model}' not available. LLM service will be disabled.")
                            self.provider = None
                            self.ollama_client = None
                            self.openai_client = None
                    else:
                        logger.error(f"❌ Ollama server not responding at {self.ollama_base_url}")
                        logger.error(f"   Please ensure Ollama is running and accessible.")
                        logger.error(f"   If running in Docker, ensure OLLAMA_BASE_URL is correctly configured.")
                        logger.error(f"   Try: OLLAMA_BASE_URL=http://host.docker.internal:11434")
                        self.provider = None
                        self.ollama_client = None
                        self.openai_client = None
                except ImportError:
                    # Fallback to simple connection test if utils not available
                    try:
                        import requests
                        response = requests.get(f"{self.ollama_base_url}/api/tags", timeout=10)
                        if response.status_code == 200:
                            models_data = response.json()
                            available_models = [model.get('name', '') for model in models_data.get('models', [])]
                            model_exists = any(self.llm_model in model_name or model_name == self.llm_model for model_name in available_models)
                            
                            if not model_exists:
                                logger.warning(f"Model '{self.llm_model}' not found. Run: ollama pull {self.llm_model}")
                                self.provider = None
                                self.ollama_client = None
                                self.openai_client = None
                            else:
                                ollama_host = self.ollama_base_url.replace("http://", "").replace("https://", "")
                                try:
                                    from ollama import Client
                                    try:
                                        self.ollama_client = Client(host=self.ollama_base_url)
                                    except (ValueError, TypeError):
                                        self.ollama_client = Client(host=ollama_host)
                                except (ImportError, AttributeError):
                                    os.environ["OLLAMA_HOST"] = ollama_host
                                    self.ollama_client = ollama
                                logger.info(f"Ollama initialized at {self.ollama_base_url} with model {self.llm_model}")
                                self.openai_client = None
                        else:
                            logger.error(f"Ollama server not responding (status {response.status_code})")
                            self.provider = None
                            self.ollama_client = None
                            self.openai_client = None
                    except Exception as e:
                        error_str = str(e).lower()
                        if "connection refused" in error_str or "errno 111" in error_str:
                            logger.error(f"❌ Connection refused to Ollama at {self.ollama_base_url}")
                            logger.error(f"   Ensure Ollama is running on the host machine")
                            logger.error(f"   For Docker: use OLLAMA_BASE_URL=http://host.docker.internal:11434")
                        elif "name resolution" in error_str or "failed to resolve" in error_str:
                            logger.error(f"❌ DNS resolution failed for Ollama URL: {self.ollama_base_url}")
                            logger.error(f"   Check OLLAMA_BASE_URL configuration")
                        else:
                            logger.error(f"Failed to connect to Ollama at {self.ollama_base_url}: {e}")
                        self.provider = None
                        self.ollama_client = None
                        self.openai_client = None
                except Exception as e:
                    error_str = str(e).lower()
                    if "connection refused" in error_str or "errno 111" in error_str:
                        logger.error(f"❌ Connection refused to Ollama at {self.ollama_base_url}")
                        logger.error(f"   Ensure Ollama is running on the host machine")
                        logger.error(f"   For Docker: use OLLAMA_BASE_URL=http://host.docker.internal:11434")
                    elif "name resolution" in error_str or "failed to resolve" in error_str:
                        logger.error(f"❌ DNS resolution failed for Ollama URL: {self.ollama_base_url}")
                        logger.error(f"   Check OLLAMA_BASE_URL configuration")
                    else:
                        logger.error(f"Failed to connect to Ollama at {self.ollama_base_url}: {e}")
                    logger.error("LLM service will be disabled. Please ensure Ollama is running and accessible.")
                    self.provider = None
                    self.ollama_client = None
                    self.openai_client = None
        
        # Initialize OpenAI client ONLY if provider is explicitly set to openai
        # DO NOT fallback to OpenAI if Ollama fails - this prevents quota issues
        if self.provider == "openai":
            api_key = settings.OPENAI_API_KEY
            if not api_key or not api_key.strip():
                logger.warning("OpenAI API key not configured - LLM responses will be disabled")
                self.openai_client = None
                self.provider = None
            else:
                if not OPENAI_AVAILABLE:
                    logger.error("OpenAI library not available. LLM responses will be disabled.")
                    self.openai_client = None
                    self.provider = None
                else:
                    try:
                        # Temporarily remove proxy environment variables
                        proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'ALL_PROXY', 'all_proxy']
                        original_proxy_values = {}
                        for var in proxy_vars:
                            if var in os.environ:
                                original_proxy_values[var] = os.environ.pop(var)
                        
                        try:
                            self.openai_client = OpenAI(api_key=api_key.strip())
                            self.ollama_client = None
                            logger.info(f"OpenAI client initialized successfully with model {settings.OPENAI_MODEL}")
                        finally:
                            # Restore proxy environment variables
                            for var, value in original_proxy_values.items():
                                os.environ[var] = value
                    except Exception as e:
                        logger.error(f"Failed to initialize OpenAI client: {e}")
                        import traceback
                        logger.error(traceback.format_exc())
                        logger.error("LLM service will be disabled. Chat will still work but without AI responses.")
                        self.openai_client = None
                        self.provider = None
        
        if self.provider is None:
            logger.error("No LLM provider available. LLM responses will be disabled.")
            self.ollama_client = None
            self.openai_client = None
    
    async def generate_response(
        self,
        user_message: str,
        conversation_history: List[Dict] = None,
        context_chunks: List[Dict] = None
    ) -> str:
        """
        Generate AI response using RAG context and conversation history.
        Supports both Ollama (Llama 3) and OpenAI.
        
        Args:
            user_message: Current user message
            conversation_history: Previous messages in the conversation
            context_chunks: Retrieved context from RAG service
        
        Returns:
            Generated response text
        """
        if not self.provider:
            return "I apologize, but the AI service is currently unavailable. Please check the configuration."
        
        try:
            # Build prompt using the specified format from requirements
            # Use the retrieved contexts + user question format
            if context_chunks:
                retrieved_chunks = "\n\n".join([
                    f"[{i+1}] {chunk.get('text', '')}" 
                    for i, chunk in enumerate(context_chunks)
                ])
                system_prompt = f"""You are a helpful AI assistant.

Use ONLY the context below to answer the question.

Context:

{retrieved_chunks}

Remember: Only use information from the provided context. If the context doesn't contain relevant information, politely say you don't have that information."""
            else:
                system_prompt = """You are a helpful AI assistant.

No relevant context was found. Please answer based on your general knowledge, but acknowledge that specific information from the knowledge base was not available."""

            # Generate response based on provider
            if self.provider == "ollama" and self.ollama_client:
                return await self._generate_ollama_response(
                    system_prompt=system_prompt,
                    user_message=user_message,
                    conversation_history=conversation_history
                )
            elif self.provider == "openai" and self.openai_client:
                return await self._generate_openai_response(
                    system_prompt=system_prompt,
                    user_message=user_message,
                    conversation_history=conversation_history
                )
            else:
                return "I apologize, but the AI service is currently unavailable. Please check the configuration."
            
        except Exception as e:
            logger.error(f"Error generating LLM response: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return "I apologize, but I encountered an error while generating a response. Please try again later."
    
    async def _generate_ollama_response(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: List[Dict] = None
    ) -> str:
        """Generate response using Ollama (Llama 3)."""
        try:
            # Build messages for Ollama
            # Ollama supports system and user roles
            messages = []
            
            # Add system prompt if available
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            # Add user message
            messages.append({"role": "user", "content": user_message})
            
            # Generate response using Ollama
            # Note: Ollama chat API is synchronous, but we're in an async context
            # We can use asyncio.to_thread or run_in_executor for non-blocking calls
            import asyncio
            
            # Call chat method - works for both Client instance and module-level client
            response = await asyncio.to_thread(
                self.ollama_client.chat,
                model=self.llm_model,
                messages=messages,
                options={
                    "temperature": settings.TEMPERATURE,
                    "num_predict": settings.MAX_TOKENS  # Max tokens to generate
                }
            )
            
            assistant_message = response["message"]["content"]
            logger.info(f"Generated Ollama response with {len(assistant_message)} characters")
            
            return assistant_message
            
        except Exception as e:
            # Check if it's a model not found error (ResponseError from ollama)
            error_str = str(e).lower()
            error_type = type(e).__name__
            is_model_not_found = (
                "model" in error_str and "not found" in error_str
            ) or (
                "ResponseError" in error_type
            )
            
            if is_model_not_found:
                logger.error(f"Model '{self.llm_model}' not found in Ollama.")
                logger.error(f"To install the model, run: ollama pull {self.llm_model}")
                logger.error(f"Available models can be listed with: ollama list")
                # Return a user-friendly error message instead of raising
                return f"I apologize, but the AI model '{self.llm_model}' is not installed. Please install it by running: ollama pull {self.llm_model}"
            
            logger.error(f"Error generating Ollama response: {e}")
            import traceback
            logger.error(traceback.format_exc())
            raise
    
    async def _generate_openai_response(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: List[Dict] = None
    ) -> str:
        """Generate response using OpenAI (fallback)."""
        try:
            # Build conversation messages
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ]
            
            # Optionally add conversation history if needed
            # if conversation_history:
            #     recent_history = conversation_history[-10:]
            #     messages = [
            #         {"role": "system", "content": system_prompt},
            #         *recent_history,
            #         {"role": "user", "content": user_message}
            #     ]
            
            # Generate response
            response = self.openai_client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                max_tokens=settings.MAX_TOKENS,
                temperature=settings.TEMPERATURE,
            )
            
            assistant_message = response.choices[0].message.content
            logger.info(f"Generated OpenAI response with {len(assistant_message)} characters")
            
            return assistant_message
            
        except Exception as e:
            logger.error(f"Error generating OpenAI response: {e}")
            import traceback
            logger.error(traceback.format_exc())
            raise


# Singleton instance
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """Get or create LLM service instance."""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service



