"""
FastAPI main application entry point.
Production-ready AI chatbot backend with RAG integration.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import logging

from app.routers import chat, auth, health, ingest
from app.core.config import settings
from app.core.database import init_db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize FastAPI application
app = FastAPI(
    title="Eloquent AI Chatbot API",
    description="Production-ready AI chatbot with RAG integration",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# CORS middleware for frontend integration
# Ensure CORS_ORIGINS is converted to a list
cors_origins = getattr(settings, '_cors_origins_list', None) or settings.CORS_ORIGINS
if not isinstance(cors_origins, list):
    cors_origins = ["http://localhost:3000", "http://localhost:3001"]
logger.info(f"CORS origins configured: {cors_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trusted host middleware for production security
if not settings.DEBUG:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.ALLOWED_HOSTS
    )

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(ingest.router, prefix="/api/ingest", tags=["ingestion"])
app.include_router(health.router, prefix="/api/health", tags=["health"])


@app.on_event("startup")
async def startup_event():
    """Initialize database and other services on startup."""
    logger.info("🚀 Starting up application...")
    
    # Initialize database
    await init_db()
    logger.info("✅ Database initialized")
    
    # Initialize and verify services
    try:
        # Verify Ollama connection
        from app.services.llm_service import get_llm_service
        from app.services.embeddings import get_embeddings_service
        from app.services.rag_service import get_rag_service
        
        logger.info("Initializing LLM service...")
        llm_service = get_llm_service()
        if llm_service.provider:
            logger.info(f"✅ LLM service ready (provider: {llm_service.provider}, model: {llm_service.llm_model})")
        else:
            logger.warning("⚠️ LLM service not available")
        
        logger.info("Initializing embeddings service...")
        embeddings_service = get_embeddings_service()
        if embeddings_service.provider:
            logger.info(f"✅ Embeddings service ready (provider: {embeddings_service.provider}, model: {embeddings_service.ollama_embedding_model})")
        else:
            logger.warning("⚠️ Embeddings service not available")
        
        logger.info("Initializing RAG service...")
        rag_service = get_rag_service()
        if rag_service.index:
            logger.info("✅ RAG service ready (Pinecone connected)")
        else:
            logger.warning("⚠️ RAG service not available (Pinecone not connected)")
        
    except Exception as e:
        logger.error(f"Error initializing services: {e}")
        import traceback
        logger.error(traceback.format_exc())
    
    logger.info("✅ Application started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down application...")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Eloquent AI Chatbot API",
        "version": "1.0.0",
        "status": "operational"
    }



