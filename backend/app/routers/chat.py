"""
Chat routes for conversation management and message handling.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from pydantic import BaseModel
from uuid import UUID
import uuid

from app.core.database import get_db
from app.core.security import decode_access_token
from app.core.config import settings
from app.models.user import User
from app.models.conversation import Conversation
from app.models.message import Message, MessageRole
from app.services.rag_service import get_rag_service
from app.services.llm_service import get_llm_service
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer(auto_error=False)


class ChatMessage(BaseModel):
    """Chat message model."""
    role: str
    content: str
    timestamp: Optional[str] = None


class ChatRequest(BaseModel):
    """Chat request model."""
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat response model."""
    answer: str  # Updated to match requirements (answer instead of message)
    message: str  # Keep for backward compatibility
    conversation_id: str
    message_id: str
    retrieved_context: Optional[List[dict]] = None
    contexts: Optional[List[str]] = None  # Retrieved chunk IDs


class ConversationResponse(BaseModel):
    """Conversation response model."""
    id: str
    title: str
    created_at: str
    updated_at: str
    message_count: int


class ConversationDetailResponse(BaseModel):
    """Detailed conversation response with messages."""
    id: str
    title: str
    created_at: str
    updated_at: str
    messages: List[ChatMessage]


async def get_user_from_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Get user from JWT token, create anonymous user if needed."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    
    token = credentials.credentials
    payload = decode_access_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    
    user_id = payload.get("sub")
    
    # Fetch user
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.post("/", response_model=ChatResponse)
async def send_message(
    chat_request: ChatRequest,
    user: User = Depends(get_user_from_token),
    db: AsyncSession = Depends(get_db)
):
    """
    Send a message and get AI response with RAG.
    Creates new conversation if conversation_id is not provided.
    ONLY saves conversations for authenticated users (not anonymous users).
    """
    try:
        conversation = None
        conversation_id_for_response = None
        
        # Only create/save conversations for authenticated users
        if not user.is_anonymous:
            # Get or create conversation for authenticated users
            if chat_request.conversation_id:
                result = await db.execute(
                    select(Conversation)
                    .where(Conversation.id == chat_request.conversation_id)
                    .where(Conversation.user_id == user.id)
                )
                conversation = result.scalar_one_or_none()
                
                if not conversation:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Conversation not found"
                    )
            
            # Create new conversation if needed (only for authenticated users)
            if not conversation:
                conversation = Conversation(
                    id=uuid.uuid4(),
                    user_id=user.id,
                    title=chat_request.message[:50] + "..." if len(chat_request.message) > 50 else chat_request.message,
                    message_count=0
                )
                db.add(conversation)
                await db.commit()
                await db.refresh(conversation)
            
            conversation_id_for_response = str(conversation.id)
            
            # Save user message (only for authenticated users)
            user_message = Message(
                id=uuid.uuid4(),
                conversation_id=conversation.id,
                role=MessageRole.USER.value,
                content=chat_request.message
            )
            db.add(user_message)
            await db.flush()
        
        # Retrieve context using RAG
        rag_service = get_rag_service()
        context_chunks = await rag_service.retrieve_context(chat_request.message)
        
        # Get conversation history for context (only for authenticated users)
        conversation_history = []
        if not user.is_anonymous and conversation:
            result = await db.execute(
                select(Message)
                .where(Message.conversation_id == conversation.id)
                .order_by(Message.created_at)
            )
            history_messages = result.scalars().all()
            
            # Format history for LLM
            for msg in history_messages:
                conversation_history.append({
                    "role": msg.role,
                    "content": msg.content
                })
        
        # Generate AI response using LLM with RAG context
        llm_service = get_llm_service()
        ai_response = await llm_service.generate_response(
            user_message=chat_request.message,
            conversation_history=conversation_history,
            context_chunks=context_chunks
        )
        
        # Extract chunk IDs from context chunks
        chunk_ids = [chunk.get("id", "") for chunk in context_chunks if chunk.get("id")]
        
        # Save assistant message (only for authenticated users)
        if not user.is_anonymous and conversation:
            assistant_message = Message(
                id=uuid.uuid4(),
                conversation_id=conversation.id,
                role=MessageRole.ASSISTANT.value,
                content=ai_response,
                retrieved_context=[chunk.get("text", "") for chunk in context_chunks],
                rag_scores=[chunk.get("score", 0.0) for chunk in context_chunks],
                retrieved_chunk_ids=chunk_ids  # Store retrieved chunk IDs
            )
            db.add(assistant_message)
            
            # Update conversation
            conversation.message_count += 2  # User message + assistant message
            conversation.updated_at = datetime.utcnow()
            
            await db.commit()
        
        # For anonymous users, return a temporary conversation_id (not saved in DB)
        if user.is_anonymous:
            conversation_id_for_response = str(uuid.uuid4())
        
        return ChatResponse(
            answer=ai_response,  # Primary field as per requirements
            message=ai_response,  # Keep for backward compatibility
            conversation_id=conversation_id_for_response,
            message_id=str(uuid.uuid4()),  # Temporary ID for anonymous users
            retrieved_context=context_chunks if context_chunks else None,
            contexts=chunk_ids if chunk_ids else None  # Return chunk IDs as specified
        )
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        import traceback
        logger.error(f"Error processing chat message: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing chat message: {str(e)}"
        )


@router.get("/conversations", response_model=List[ConversationResponse])
async def list_conversations(
    user: User = Depends(get_user_from_token),
    db: AsyncSession = Depends(get_db),
    limit: int = 50,
    offset: int = 0
):
    """
    List all conversations for the current user.
    ONLY returns conversations for authenticated users (not anonymous users).
    """
    # Anonymous users don't have saved conversations
    if user.is_anonymous:
        return []
    
    result = await db.execute(
        select(Conversation)
        .where(Conversation.user_id == user.id)
        .order_by(Conversation.updated_at.desc())
        .limit(limit)
        .offset(offset)
    )
    conversations = result.scalars().all()
    
    return [
        ConversationResponse(
            id=str(conv.id),
            title=conv.title or "Untitled Conversation",
            created_at=conv.created_at.isoformat(),
            updated_at=conv.updated_at.isoformat(),
            message_count=conv.message_count
        )
        for conv in conversations
    ]


@router.get("/history", response_model=List[ConversationResponse])
async def get_chat_history(
    user: User = Depends(get_user_from_token),
    db: AsyncSession = Depends(get_db),
    limit: int = 50,
    offset: int = 0
):
    """
    Get chat history - alias for /conversations endpoint.
    Retrieves stored chat sessions for authenticated users.
    """
    # Delegate to list_conversations
    return await list_conversations(user, db, limit, offset)


@router.get("/conversations/{conversation_id}", response_model=ConversationDetailResponse)
async def get_conversation(
    conversation_id: str,
    user: User = Depends(get_user_from_token),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific conversation with all messages.
    ONLY accessible for authenticated users (not anonymous users).
    """
    # Anonymous users don't have saved conversations
    if user.is_anonymous:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Anonymous users cannot access saved conversations. Please sign in or sign up."
        )
    
    result = await db.execute(
        select(Conversation)
        .options(selectinload(Conversation.messages))
        .where(Conversation.id == conversation_id)
        .where(Conversation.user_id == user.id)
    )
    conversation = result.scalar_one_or_none()
    
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    return ConversationDetailResponse(
        id=str(conversation.id),
        title=conversation.title or "Untitled Conversation",
        created_at=conversation.created_at.isoformat(),
        updated_at=conversation.updated_at.isoformat(),
        messages=[
            ChatMessage(
                role=msg.role,
                content=msg.content,
                timestamp=msg.created_at.isoformat()
            )
            for msg in sorted(conversation.messages, key=lambda x: x.created_at)
        ]
    )


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    user: User = Depends(get_user_from_token),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a conversation.
    """
    result = await db.execute(
        select(Conversation)
        .where(Conversation.id == conversation_id)
        .where(Conversation.user_id == user.id)
    )
    conversation = result.scalar_one_or_none()
    
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    await db.delete(conversation)
    await db.commit()
    
    return {"message": "Conversation deleted successfully"}



