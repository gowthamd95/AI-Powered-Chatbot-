"""
Standalone test script for Pinecone RAG pipeline.
Tests connection, embeddings, upsert, and retrieval from AWS Pinecone endpoint.

Usage:
    python test_pinecone_rag.py

Requirements:
    - pinecone-client
    - requests
    - python-dotenv
"""

import os
import sys
import random
import requests
from dotenv import load_dotenv
from typing import List, Optional
from urllib.parse import urlparse

# Load environment variables
load_dotenv('backend/.env')
load_dotenv('.env')

# Pinecone import handling
try:
    import pinecone
    PINECONE_SDK = "v3" if hasattr(pinecone, "Pinecone") else "v2"
    print(f"✅ Using Pinecone {PINECONE_SDK} client")
except ImportError:
    print("❌ Pinecone library not installed. Run: pip install pinecone-client")
    sys.exit(1)


def extract_index_name(index_or_url: str) -> str:
    """
    Extract index name if a full URL is provided.
    Example: https://ai-powered-chatbot-challenge-omkb0qe.svc.aped-4627-b74a.pinecone.io -> ai-powered-chatbot-challenge-omkb0qe
    """
    if not index_or_url:
        return ""
    if "://" in index_or_url:
        parsed = urlparse(index_or_url)
        hostname = parsed.hostname or ""
        index_name = hostname.split(".")[0]
        print(f"⚡ Extracted index name '{index_name}' from URL '{index_or_url}'")
        return index_name
    return index_or_url


def normalize_endpoint(endpoint: Optional[str]) -> Optional[str]:
    """Normalize Pinecone endpoint URL."""
    if not endpoint:
        return None
    endpoint = endpoint.strip().replace("https://", "").replace("http://", "")
    endpoint = endpoint.rstrip("/")
    return f"https://{endpoint}"


def create_embedding_ollama(text: str, base_url: str, model: str) -> Optional[List[float]]:
    """Create embedding using Ollama or Llama model."""
    try:
        response = requests.post(
            f"{base_url}/api/embeddings",
            json={"model": model, "prompt": text},
            timeout=30
        )
        response.raise_for_status()
        data = response.json()
        embedding = data.get("embedding")
        if embedding:
            print(f"✅ Embedding generated ({len(embedding)} dims)")
            return embedding
        print(f"❌ Embedding missing in response")
    except requests.exceptions.RequestException as e:
        print(f"❌ Ollama request failed: {e}")
    return None


def create_dummy_embedding(dimensions: int = 768) -> List[float]:
    """Create a random normalized embedding."""
    vec = [random.gauss(0, 0.1) for _ in range(dimensions)]
    mag = sum(x*x for x in vec) ** 0.5
    return [x/mag for x in vec]


def test_pinecone_connection():
    """Test Pinecone connection and return index object."""
    api_key = os.getenv("PINECONE_API_KEY")
    raw_index = os.getenv("PINECONE_INDEX")
    endpoint = os.getenv("PINECONE_ENDPOINT")
    index_name = extract_index_name(raw_index)

    if not api_key or not index_name:
        print("❌ Missing PINECONE_API_KEY or PINECONE_INDEX")
        return None

    try:
        if PINECONE_SDK == "v3":
            pc = pinecone.Pinecone(api_key=api_key)
            index = pc.Index(index_name)
        else:
            environment = os.getenv("PINECONE_ENVIRONMENT", "us-east-1-aws")
            pinecone.init(api_key=api_key, environment=environment)
            index = pinecone.Index(index_name)

        stats = index.describe_index_stats()
        print(f"✅ Connected to Pinecone! Index stats: {stats}")
        return index
    except Exception as e:
        print(f"❌ Failed to connect to Pinecone: {e}")
        if endpoint:
            print(f"   Try normalizing endpoint: {normalize_endpoint(endpoint)}")
        return None


def test_embedding_generation():
    """Generate embedding for testing."""
    text = "This is a test query for RAG retrieval"
    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_EMBEDDING_MODEL", "llama-text-embed-v2")
    embedding = create_embedding_ollama(text, ollama_url, model)
    if embedding:
        return embedding
    print("⚠️ Using dummy embedding")
    return create_dummy_embedding(768)


def test_pinecone_query(index, embedding: List[float], top_k: int = 5):
    """Query Pinecone index."""
    if not index:
        print("❌ Pinecone index not available")
        return []

    try:
        results = index.query(
            vector=embedding,
            top_k=top_k,
            include_metadata=True
        )
        matches = results.get("matches", [])
        print(f"✅ Query successful! Found {len(matches)} matches")
        for i, m in enumerate(matches, 1):
            text = m.get("metadata", {}).get("text", "No text")[:100]
            score = m.get("score", 0)
            print(f"  [{i}] Score={score:.4f}, Text='{text}...'")
        return matches
    except Exception as e:
        print(f"❌ Query failed: {e}")
        return []


def test_upsert_sample(index):
    """Upsert a sample vector and verify retrieval."""
    if not index:
        print("❌ Pinecone index not available")
        return

    sample_embedding = create_dummy_embedding(768)
    sample_vector = {
        "id": "test-vector-001",
        "values": sample_embedding,
        "metadata": {
            "text": "This is a test document for RAG retrieval",
            "source": "test_script"
        }
    }

    try:
        index.upsert(vectors=[sample_vector])
        print("✅ Sample vector upserted")
    except Exception as e:
        print(f"❌ Upsert failed: {e}")
        return

    # Verify by querying
    matches = index.query(vector=sample_embedding, top_k=1, include_metadata=True).get("matches", [])
    if matches and matches[0].get("id") == "test-vector-001":
        print("✅ Verification successful: Test vector retrieved")
    else:
        print("⚠️ Vector upserted but not retrieved")


def test_rag_pipeline():
    """Run full RAG pipeline."""
    index = test_pinecone_connection()
    if not index:
        return

    embedding = test_embedding_generation()
    matches = test_pinecone_query(index, embedding, top_k=5)

    if matches:
        print(f"\n✅ RAG pipeline test SUCCESS. Retrieved {len(matches)} contexts.")
    else:
        print(f"\n⚠️ RAG pipeline test PARTIAL. No matches retrieved.")

    # Optional: upsert test vector
    response = input("\nRun upsert test vector? (y/n): ").strip().lower()
    if response == 'y':
        test_upsert_sample(index)


def main():
    print("\n=== Pinecone RAG Test Suite ===")
    test_rag_pipeline()


if __name__ == "__main__":
    main()


