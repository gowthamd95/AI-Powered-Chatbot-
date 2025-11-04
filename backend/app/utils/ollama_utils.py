"""
Utility functions for Ollama model management and auto-pulling.
"""

import logging
import requests
import time
from typing import Optional, List, Dict

logger = logging.getLogger(__name__)


def check_ollama_connection(base_url: str, timeout: int = 10, retries: int = 3) -> bool:
    """
    Check if Ollama server is reachable with retries.
    
    Args:
        base_url: Ollama base URL (e.g., http://localhost:11434)
        timeout: Request timeout in seconds
        retries: Number of retry attempts
    
    Returns:
        True if connection successful, False otherwise
    """
    for attempt in range(retries):
        try:
            response = requests.get(f"{base_url}/api/tags", timeout=timeout)
            if response.status_code == 200:
                return True
            logger.warning(f"Ollama connection attempt {attempt + 1}/{retries} failed with status {response.status_code}")
        except requests.exceptions.ConnectionError as e:
            logger.warning(f"Ollama connection attempt {attempt + 1}/{retries} failed: {e}")
            if attempt < retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
        except Exception as e:
            logger.error(f"Unexpected error checking Ollama connection: {e}")
            return False
    
    return False


def list_available_models(base_url: str) -> List[str]:
    """
    List all available models in Ollama.
    
    Args:
        base_url: Ollama base URL
    
    Returns:
        List of model names
    """
    try:
        response = requests.get(f"{base_url}/api/tags", timeout=10)
        if response.status_code == 200:
            data = response.json()
            models = [model.get('name', '') for model in data.get('models', [])]
            return models
        else:
            logger.error(f"Failed to list models: status {response.status_code}")
            return []
    except Exception as e:
        logger.error(f"Error listing Ollama models: {e}")
        return []


def check_model_exists(base_url: str, model_name: str) -> bool:
    """
    Check if a specific model exists in Ollama.
    
    Args:
        base_url: Ollama base URL
        model_name: Model name to check (e.g., "llama3.2")
    
    Returns:
        True if model exists, False otherwise
    """
    available_models = list_available_models(base_url)
    # Check for exact match or partial match (e.g., "llama3.2" matches "llama3.2:1b")
    return any(
        model_name == model or 
        model.startswith(f"{model_name}:") or 
        model_name in model
        for model in available_models
    )


def pull_model(base_url: str, model_name: str, timeout: int = 300) -> bool:
    """
    Pull a model from Ollama (download if not present).
    
    Args:
        base_url: Ollama base URL
        model_name: Model name to pull (e.g., "llama3.2")
        timeout: Request timeout in seconds (default 5 minutes for large models)
    
    Returns:
        True if successful, False otherwise
    """
    try:
        logger.info(f"Pulling Ollama model '{model_name}' (this may take several minutes)...")
        response = requests.post(
            f"{base_url}/api/pull",
            json={"name": model_name},
            timeout=timeout,
            stream=True
        )
        
        if response.status_code == 200:
            # Stream the response to show progress
            for line in response.iter_lines():
                if line:
                    try:
                        import json
                        data = json.loads(line)
                        if 'status' in data:
                            status = data.get('status', '')
                            if 'pulling' in status.lower() or 'downloading' in status.lower():
                                logger.info(f"  {status}")
                            elif 'verifying' in status.lower():
                                logger.info(f"  {status}")
                            elif 'success' in status.lower() or 'complete' in status.lower():
                                logger.info(f"  ✅ {status}")
                                return True
                            elif 'error' in status.lower():
                                logger.error(f"  ❌ {status}")
                                return False
                    except json.JSONDecodeError:
                        pass
            
            logger.info(f"✅ Model '{model_name}' pulled successfully")
            return True
        else:
            logger.error(f"Failed to pull model '{model_name}': status {response.status_code}")
            logger.error(f"Response: {response.text}")
            return False
    except requests.exceptions.Timeout:
        logger.error(f"Timeout while pulling model '{model_name}'. This may happen with large models.")
        logger.info("Model may still be downloading. Check Ollama logs or try again later.")
        return False
    except Exception as e:
        logger.error(f"Error pulling model '{model_name}': {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False


def ensure_model_available(base_url: str, model_name: str, auto_pull: bool = True) -> bool:
    """
    Ensure a model is available, pulling it if necessary.
    
    Args:
        base_url: Ollama base URL
        model_name: Model name to ensure (e.g., "llama3.2")
        auto_pull: Whether to automatically pull the model if missing
    
    Returns:
        True if model is available, False otherwise
    """
    # First check connection
    if not check_ollama_connection(base_url):
        logger.error(f"Cannot connect to Ollama at {base_url}")
        return False
    
    # Check if model exists
    if check_model_exists(base_url, model_name):
        logger.info(f"✅ Model '{model_name}' is available")
        return True
    
    # Model not found
    logger.warning(f"Model '{model_name}' not found in Ollama")
    
    if auto_pull:
        logger.info(f"Attempting to auto-pull model '{model_name}'...")
        if pull_model(base_url, model_name):
            logger.info(f"✅ Model '{model_name}' successfully pulled")
            return True
        else:
            logger.error(f"❌ Failed to pull model '{model_name}'")
            return False
    else:
        available_models = list_available_models(base_url)
        logger.warning(f"Available models: {', '.join(available_models) if available_models else 'None'}")
        logger.warning(f"To install manually, run: ollama pull {model_name}")
        return False


def get_ollama_client(base_url: str):
    """
    Get an initialized Ollama client with proper host configuration.
    
    Args:
        base_url: Ollama base URL
    
    Returns:
        Ollama Client instance or module
    """
    try:
        from ollama import Client
        # Client accepts host parameter - use full URL
        return Client(host=base_url)
    except (ImportError, AttributeError):
        # Fallback to module-level client
        import ollama
        import os
        ollama_host = base_url.replace("http://", "").replace("https://", "")
        os.environ["OLLAMA_HOST"] = ollama_host
        return ollama



