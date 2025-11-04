# 🚀 Application Setup Checklist - Next Steps

## ✅ Current Status

Based on the connection test:
- ✅ **Ollama is running** at `http://localhost:11434` (Status: 200)
- ⚠️ **No models installed** yet - you need to pull `llama3`
- ⚠️ **Backend .env file** needs to be created
- ⚠️ **Database setup** needs verification
- ⚠️ **Pinecone configuration** needed for RAG service
- ⚠️ **OpenAI API key** needed for embeddings (RAG service)

---

## 📋 Step-by-Step Setup Guide

### Step 1: Install Llama 3 Model in Ollama ⚠️ REQUIRED

Ollama is running but no models are installed. You need to pull the `llama3` model:

```powershell
ollama pull llama3
```

**Expected behavior:**
- Downloads ~4.7GB (first time may take a few minutes)
- Model will be stored locally

**Verify installation:**
```powershell
ollama list
# Should show:
# NAME    ID    SIZE    MODIFIED
# llama3  ...   4.7GB   ...
```

**Test the model:**
```powershell
ollama run llama3 "Hello, this is a test"
```

---

### Step 2: Create Backend Environment File ⚠️ REQUIRED

Create a `.env` file in the `backend/` directory:

**Option A: Copy from example**
```powershell
cd backend
copy env.example.txt .env
```

**Option B: Create manually**

Create `backend/.env` with the following content:

```env
# Application Configuration
DEBUG=False
SECRET_KEY=dev-secret-key-change-in-production
PROJECT_NAME=Eloquent AI Chatbot

# Database Configuration
# If using Docker: use postgres:5432 (service name)
# If running locally: use localhost:5432
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/chatbot_db

# CORS Configuration
CORS_ORIGINS_STR=http://localhost:3000,http://localhost:3001

# Pinecone Configuration (REQUIRED for RAG)
PINECONE_API_KEY=your-pinecone-api-key-here
PINECONE_ENVIRONMENT=us-east-1
PINECONE_INDEX=your-index-name
PINECONE_ENDPOINT=https://your-index-endpoint.pinecone.io

# LLM Provider Configuration (Ollama - Already configured!)
LLM_PROVIDER=ollama
LLM_MODEL=llama3
OLLAMA_BASE_URL=http://localhost:11434

# OpenAI Configuration (REQUIRED for embeddings - RAG service uses OpenAI)
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small

# LLM Generation Parameters
MAX_TOKENS=500
TEMPERATURE=0.7

# RAG Configuration
RAG_TOP_K=5
RAG_MIN_SCORE=0.7
CHUNK_SIZE=400
CHUNK_OVERLAP=50

# Authentication
ACCESS_TOKEN_EXPIRE_MINUTES=10080
```

**⚠️ Important Notes:**
- `OPENAI_API_KEY` is **required** even though you're using Ollama for LLM
  - The RAG service uses OpenAI for generating embeddings
  - You can use OpenAI's free tier or paid API
- `PINECONE_API_KEY` and `PINECONE_INDEX` are **required** for RAG functionality
- `OLLAMA_BASE_URL` is already correct for local setup

---

### Step 3: Database Setup ⚠️ REQUIRED

#### Option A: Using Docker (Recommended)

Start PostgreSQL with Docker Compose:
```powershell
docker-compose up -d postgres
```

Verify PostgreSQL is running:
```powershell
docker ps
# Should show chatbot_postgres container
```

The database will be automatically created when the backend starts.

#### Option B: Local PostgreSQL Installation

1. Install PostgreSQL on Windows
2. Create database:
   ```sql
   CREATE DATABASE chatbot_db;
   CREATE USER postgres WITH PASSWORD 'postgres';
   GRANT ALL PRIVILEGES ON DATABASE chatbot_db TO postgres;
   ```
3. Update `DATABASE_URL` in `backend/.env` to match your setup

**Verify database connection:**
```powershell
# Test if you can connect
psql -U postgres -d chatbot_db -h localhost -p 5432
```

---

### Step 4: Configure Pinecone ⚠️ REQUIRED FOR RAG

1. **Get Pinecone API Key:**
   - Sign up at [https://www.pinecone.io/](https://www.pinecone.io/)
   - Create an API key from the dashboard

2. **Get Index Details:**
   - Create or use an existing Pinecone index
   - Get the index name and endpoint URL
   - Ensure the index uses embedding dimension matching your embedding model
     - OpenAI `text-embedding-3-small` uses **1536 dimensions**

3. **Update `.env` file:**
   ```env
   PINECONE_API_KEY=your-actual-api-key
   PINECONE_INDEX=your-index-name
   PINECONE_ENDPOINT=https://your-index-name-xxxxx.svc.environment.pinecone.io
   ```

**Note:** Your Pinecone index should be created with 1536 dimensions to match OpenAI's embedding model.

---

### Step 5: Configure OpenAI for Embeddings ⚠️ REQUIRED FOR RAG

Even though you're using Ollama for the LLM, you need OpenAI for embeddings:

1. **Get OpenAI API Key:**
   - Sign up at [https://platform.openai.com/](https://platform.openai.com/)
   - Create an API key from the dashboard
   - Free tier includes $5 credit

2. **Update `.env` file:**
   ```env
   OPENAI_API_KEY=sk-your-actual-api-key-here
   ```

---

### Step 6: Install Backend Dependencies

#### Option A: Using Docker (Recommended)
```powershell
# Backend dependencies will be installed automatically when building
docker-compose build backend
```

#### Option B: Local Installation
```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

---

### Step 7: Test Backend Startup

#### Option A: Using Docker
```powershell
# Start backend service
docker-compose up backend

# In another terminal, check logs
docker-compose logs backend

# Check health endpoint
curl http://localhost:8000/api/health
```

**Look for these log messages:**
- ✅ `Ollama initialized successfully at http://localhost:11434 with model llama3`
- ✅ `Connected to Pinecone index: ...`
- ✅ `Application startup complete`
- ⚠️ If you see warnings, check the configuration

#### Option B: Local Installation
```powershell
cd backend
.\venv\Scripts\activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**⚠️ Important for Windows Docker:**
If running backend in Docker but Ollama on Windows host, update `.env`:
```env
OLLAMA_BASE_URL=http://host.docker.internal:11434
```
(This is already configured in `docker-compose.yml`)

---

### Step 8: Install Frontend Dependencies

```powershell
cd frontend
npm install
```

Create `frontend/.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

### Step 9: Start Frontend

#### Option A: Using Docker
```powershell
# Start frontend service
docker-compose up frontend
```

#### Option B: Local Development
```powershell
cd frontend
npm run dev
```

Frontend will be available at: `http://localhost:3000`

---

### Step 10: Verify Complete Setup

1. **Backend Health Check:**
   ```powershell
   curl http://localhost:8000/api/health
   # Should return: {"status": "healthy"}
   ```

2. **Test Chat Endpoint:**
   ```powershell
   # Register a test user
   curl -X POST http://localhost:8000/api/auth/anonymous
   
   # Or test with authenticated user
   # Use the frontend at http://localhost:3000
   ```

3. **Frontend:**
   - Open `http://localhost:3000` in browser
   - Should see the chat interface
   - Try sending a message

---

## 🔧 Troubleshooting

### Ollama Connection Issues

**Problem:** Backend can't connect to Ollama

**Solutions:**
1. Verify Ollama is running:
   ```powershell
   curl http://localhost:11434/api/tags
   ```

2. If using Docker, ensure `OLLAMA_BASE_URL` uses `host.docker.internal`:
   ```env
   OLLAMA_BASE_URL=http://host.docker.internal:11434
   ```

3. Check Windows Firewall isn't blocking port 11434

### Model Not Found

**Problem:** `llama3` model not found

**Solution:**
```powershell
ollama pull llama3
ollama list  # Verify it's installed
```

### Database Connection Failed

**Problem:** Can't connect to PostgreSQL

**Solutions:**
1. Verify PostgreSQL is running:
   ```powershell
   docker ps  # If using Docker
   # Or check Windows Services
   ```

2. Check `DATABASE_URL` in `.env` matches your setup
3. For Docker: use service name `postgres` instead of `localhost`
4. For local: use `localhost:5432` (or your port)

### Pinecone Connection Failed

**Problem:** RAG service can't connect to Pinecone

**Solutions:**
1. Verify API key is correct
2. Check index name matches exactly
3. Ensure endpoint URL is correct format
4. Verify index exists and is active
5. Check embedding dimensions match (1536 for OpenAI)

### OpenAI Embeddings Failed

**Problem:** Embeddings service can't generate embeddings

**Solutions:**
1. Verify `OPENAI_API_KEY` is set and valid
2. Check API key has credits/quota
3. Verify embedding model name: `text-embedding-3-small`

---

## 📊 Quick Status Check Commands

Run these commands to verify each component:

```powershell
# 1. Check Ollama
ollama list
curl http://localhost:11434/api/tags

# 2. Check PostgreSQL (if using Docker)
docker ps | findstr postgres

# 3. Check Backend
curl http://localhost:8000/api/health

# 4. Check Frontend
curl http://localhost:3000
```

---

## 🎯 Priority Order for Setup

1. **High Priority (Required):**
   - ✅ Ollama connection (DONE)
   - ⚠️ Install llama3 model
   - ⚠️ Create backend/.env file
   - ⚠️ Configure Pinecone
   - ⚠️ Configure OpenAI API key
   - ⚠️ Setup PostgreSQL database

2. **Medium Priority (For full functionality):**
   - ⚠️ Test backend startup
   - ⚠️ Verify RAG service works
   - ⚠️ Test frontend connection

3. **Low Priority (Optional):**
   - Configure custom models
   - Optimize RAG parameters
   - Production deployment setup

---

## 💡 Next Steps After Setup

Once everything is working:

1. **Ingest Documents:**
   - Use the `/api/ingest` endpoint to upload documents
   - Documents will be chunked and indexed in Pinecone

2. **Test RAG Functionality:**
   - Ask questions about your ingested documents
   - Verify responses include relevant context

3. **Customize:**
   - Adjust `RAG_TOP_K` and `RAG_MIN_SCORE` for better results
   - Tune `MAX_TOKENS` and `TEMPERATURE` for different response styles
   - Consider using different models (e.g., `llama3:8b` for faster responses)

---

## 📝 Summary

**Current Status:**
- ✅ Ollama is connected and running
- ⚠️ Need to: Install llama3 model, create .env, configure Pinecone, configure OpenAI

**Estimated Time to Complete:**
- Install llama3: 5-10 minutes (download time)
- Configuration: 10-15 minutes
- Testing: 5-10 minutes
- **Total: ~20-35 minutes**

Good luck! 🚀




