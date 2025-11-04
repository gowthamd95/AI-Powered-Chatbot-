"""
Document ingestion routes for uploading and processing documents.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
import uuid
import logging

from app.core.database import get_db
from app.core.security import decode_access_token
from app.core.config import settings
from app.models.user import User
from app.utils.chunker import get_chunker
from app.services.embeddings import get_embeddings_service
from app.services.rag_service import get_rag_service

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer(auto_error=False)


class IngestTextRequest(BaseModel):
    """Text ingestion request model."""
    text: str
    source: Optional[str] = "manual"
    category: Optional[str] = "general"


class IngestResponse(BaseModel):
    """Ingestion response model."""
    message: str
    chunks_processed: int
    chunks_uploaded: int


async def get_user_from_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Get user from JWT token."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    
    token = credentials.credentials
    from app.core.security import decode_access_token
    payload = decode_access_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    
    user_id = payload.get("sub")
    from sqlalchemy import select
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.post("/text", response_model=IngestResponse, status_code=status.HTTP_201_CREATED)
async def ingest_text(
    request: IngestTextRequest,
    user: User = Depends(get_user_from_token),
    db: AsyncSession = Depends(get_db)
):
    """
    Ingest text data: chunk it, embed, and upsert to Pinecone.
    Only authenticated users can ingest documents.
    """
    try:
        # Initialize services
        chunker = get_chunker()
        embeddings_service = get_embeddings_service()
        rag_service = get_rag_service()
        
        if not rag_service.index:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Pinecone index not available. Please configure Pinecone credentials."
            )
        
        # Chunk the text
        chunks = chunker.chunk_text(request.text)
        logger.info(f"Chunked text into {len(chunks)} chunks")
        
        # Generate embeddings for all chunks
        chunk_texts = [chunk["text"] for chunk in chunks]
        embeddings = embeddings_service.create_embeddings_batch(chunk_texts)
        
        # Filter out failed embeddings
        valid_embeddings = []
        valid_chunks = []
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            if embedding is not None:
                valid_embeddings.append(embedding)
                valid_chunks.append(chunk)
        
        if not valid_embeddings:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate embeddings for all chunks"
            )
        
        # Prepare vectors for Pinecone upsert
        vectors_to_upsert = []
        for i, (chunk, embedding) in enumerate(zip(valid_chunks, valid_embeddings)):
            chunk_id = str(uuid.uuid4())
            vectors_to_upsert.append({
                "id": chunk_id,
                "values": embedding,
                "metadata": {
                    "text": chunk["text"],
                    "source": request.source,
                    "category": request.category or "general",
                    "chunk_index": chunk["index"],
                    "tokens": chunk["tokens"]
                }
            })
        
        # Upsert to Pinecone using RAG service method
        success = await rag_service.upsert_vectors(vectors_to_upsert)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to upload chunks to Pinecone"
            )
        
        return IngestResponse(
            message="Text ingested successfully",
            chunks_processed=len(chunks),
            chunks_uploaded=len(vectors_to_upsert)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error ingesting text: {e}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error ingesting text: {str(e)}"
        )


@router.post("/file", response_model=IngestResponse, status_code=status.HTTP_201_CREATED)
async def ingest_file(
    file: UploadFile = File(...),
    source: Optional[str] = Form(None),
    category: Optional[str] = Form(None),
    user: User = Depends(get_user_from_token),
    db: AsyncSession = Depends(get_db)
):
    """
    Ingest file (text, PDF, etc.): read content, chunk it, embed, and upsert to Pinecone.
    Only authenticated users can ingest documents.
    """
    try:
        # Read file content
        content = await file.read()
        
        # For now, only support text files
        # TODO: Add PDF parsing support
        if file.content_type and "text" not in file.content_type:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type: {file.content_type}. Only text files are supported."
            )
        
        text = content.decode('utf-8')
        
        # Use text ingestion endpoint logic
        request = IngestTextRequest(
            text=text,
            source=source or file.filename or "uploaded_file",
            category=category or "uploaded"
        )
        
        return await ingest_text(request, user, db)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error ingesting file: {e}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error ingesting file: {str(e)}"
        )

