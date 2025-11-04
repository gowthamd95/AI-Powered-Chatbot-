"""
Document chunking utility for splitting text into token-based chunks.
Uses tiktoken for accurate token counting.
"""

import logging
from typing import List
import tiktoken

from app.core.config import settings

logger = logging.getLogger(__name__)


class TextChunker:
    """Utility class for chunking text documents into token-based chunks."""
    
    def __init__(self, model: str = "gpt-3.5-turbo"):
        """
        Initialize chunker with encoding for a specific model.
        
        Args:
            model: Model name to use for tokenization (gpt-3.5-turbo uses cl100k_base encoding)
        """
        try:
            self.encoding = tiktoken.encoding_for_model(model)
        except KeyError:
            # Fallback to cl100k_base if model not found
            logger.warning(f"Model {model} not found in tiktoken, using cl100k_base encoding")
            self.encoding = tiktoken.get_encoding("cl100k_base")
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text."""
        return len(self.encoding.encode(text))
    
    def chunk_text(
        self,
        text: str,
        chunk_size: int = None,
        chunk_overlap: int = None,
        min_chunk_size: int = 50
    ) -> List[dict]:
        """
        Split text into chunks of approximately chunk_size tokens with overlap.
        
        Args:
            text: Input text to chunk
            chunk_size: Target chunk size in tokens (defaults to config)
            chunk_overlap: Overlap between chunks in tokens (defaults to config)
            min_chunk_size: Minimum chunk size in tokens (smaller chunks are merged)
        
        Returns:
            List of chunk dictionaries with 'text', 'tokens', and 'index' keys
        """
        chunk_size = chunk_size or settings.CHUNK_SIZE
        chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP
        
        # Encode entire text
        tokens = self.encoding.encode(text)
        total_tokens = len(tokens)
        
        if total_tokens <= chunk_size:
            # Text fits in one chunk
            return [{
                "text": text,
                "tokens": total_tokens,
                "index": 0
            }]
        
        chunks = []
        start_idx = 0
        chunk_index = 0
        
        while start_idx < total_tokens:
            # Calculate end index
            end_idx = min(start_idx + chunk_size, total_tokens)
            
            # Decode chunk
            chunk_tokens = tokens[start_idx:end_idx]
            chunk_text = self.encoding.decode(chunk_tokens)
            
            chunks.append({
                "text": chunk_text,
                "tokens": len(chunk_tokens),
                "index": chunk_index
            })
            
            chunk_index += 1
            
            # Move start index forward with overlap (except for last chunk)
            if end_idx < total_tokens:
                start_idx = end_idx - chunk_overlap
            else:
                break
        
        # Merge small chunks at the end
        if len(chunks) > 1:
            last_chunk = chunks[-1]
            if last_chunk["tokens"] < min_chunk_size and len(chunks) > 1:
                # Merge with previous chunk
                prev_chunk = chunks[-2]
                combined_text = prev_chunk["text"] + "\n\n" + last_chunk["text"]
                combined_tokens = prev_chunk["tokens"] + last_chunk["tokens"]
                chunks[-2] = {
                    "text": combined_text,
                    "tokens": combined_tokens,
                    "index": prev_chunk["index"]
                }
                chunks.pop()
        
        logger.info(f"Chunked text into {len(chunks)} chunks (total tokens: {total_tokens})")
        return chunks


def get_chunker() -> TextChunker:
    """Get a TextChunker instance."""
    return TextChunker()

