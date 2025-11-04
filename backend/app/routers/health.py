"""
Health check endpoints for monitoring and deployment verification.
"""

from fastapi import APIRouter
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    timestamp: str
    version: str


@router.get("/", response_model=HealthResponse)
async def health_check():
    """Basic health check endpoint."""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow().isoformat(),
        version="1.0.0"
    )


@router.get("/ready")
async def readiness_check():
    """
    Readiness check - verifies dependencies are available.
    """
    # TODO: Add checks for Pinecone, database, etc.
    return {
        "status": "ready",
        "timestamp": datetime.utcnow().isoformat()
    }








