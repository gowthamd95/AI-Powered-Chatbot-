# Setup Guide

## Prerequisites

Before setting up the application, ensure you have:

1. **Docker and Docker Compose** installed
   - Docker Desktop (Windows/Mac) or Docker Engine (Linux)
   - Docker Compose v3.8+

2. **API Keys**
   - Pinecone API key and index name
   - OpenAI API key

3. **Optional for Local Development**
   - Python 3.11+
   - Node.js 20+

## Quick Start with Docker

### Step 1: Clone/Navigate to Project

```bash
cd task  # or your project directory
```

### Step 2: Create Environment File

Create a `.env` file in the project root:

```bash
# Copy the example (if available) or create manually
cat > .env << EOF
SECRET_KEY=$(openssl rand -hex 32)
PINECONE_API_KEY=your-pinecone-api-key-here
PINECONE_ENVIRONMENT=us-east-1-aws
PINECONE_INDEX_NAME=llama-text-embed-v2
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_MODEL=gpt-3.5-turbo
EOF
```

**Windows PowerShell:**
```powershell
$env:SECRET_KEY = -join ((65..90) + (97..122) | Get-Random -Count 32 | % {[char]$_})
# Then manually create .env file with the values
```

### Step 3: Start Services

```bash
docker-compose up --build
```

This will:
- Start PostgreSQL database
- Build and start FastAPI backend
- Build and start Next.js frontend

### Step 4: Access Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Manual Setup (Development)

### Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your configuration

# Run database migrations (auto-created on first run)
# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Create .env.local
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Start development server
npm run dev
```

## Database Setup

### Using Docker Compose

The PostgreSQL database is automatically created and initialized. Tables are auto-created on first backend startup.

### Manual PostgreSQL Setup

1. Install PostgreSQL 15+
2. Create database:
   ```sql
   CREATE DATABASE chatbot_db;
   CREATE USER postgres WITH PASSWORD 'postgres';
   GRANT ALL PRIVILEGES ON DATABASE chatbot_db TO postgres;
   ```
3. Update `DATABASE_URL` in `.env`:
   ```
   DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/chatbot_db
   ```

## Pinecone Setup

1. Create a Pinecone account at https://www.pinecone.io
2. Create an index named `llama-text-embed-v2` (or update config)
3. Configure dimensions based on your embedding model:
   - OpenAI `text-embedding-ada-002`: 1536 dimensions
   - Adjust in `backend/app/services/rag_service.py` if using different model
4. Get your API key from Pinecone dashboard
5. Add to `.env`:
   ```
   PINECONE_API_KEY=your-api-key
   PINECONE_ENVIRONMENT=us-east-1-aws  # Your environment
   PINECONE_INDEX_NAME=llama-text-embed-v2
   ```

## OpenAI Setup

1. Create an OpenAI account at https://platform.openai.com
2. Generate an API key
3. Add to `.env`:
   ```
   OPENAI_API_KEY=your-api-key
   OPENAI_MODEL=gpt-3.5-turbo
   ```

## Verification

### Test Backend

```bash
# Health check
curl http://localhost:8000/api/health

# Should return:
# {"status":"healthy","timestamp":"...","version":"1.0.0"}
```

### Test Frontend

1. Open http://localhost:3000
2. You should see the chat interface
3. An anonymous user session should be created automatically

### Test Chat

1. Type a message in the chat
2. You should receive an AI response
3. Check backend logs for RAG retrieval and LLM generation

## Troubleshooting

### Docker Issues

**Port already in use:**
```bash
# Change ports in docker-compose.yml or stop conflicting services
docker-compose down
```

**Build failures:**
```bash
# Clean rebuild
docker-compose down -v
docker-compose build --no-cache
docker-compose up
```

### Database Connection Issues

**Check PostgreSQL is running:**
```bash
docker-compose ps postgres
```

**Check database URL:**
- Verify `DATABASE_URL` in `.env`
- Format: `postgresql+asyncpg://user:password@host:port/dbname`

### Pinecone Issues

**Verify API key:**
- Check `.env` file has correct `PINECONE_API_KEY`
- Verify index name matches your Pinecone index

**Check embedding dimensions:**
- If using different embedding model, update dimension in `rag_service.py`
- Default: 1536 (OpenAI ada-002)

### Frontend Issues

**API connection errors:**
- Verify `NEXT_PUBLIC_API_URL` in `.env.local`
- Check backend is running on correct port
- Check CORS settings in backend config

**Build errors:**
```bash
# Clear Next.js cache
rm -rf .next
npm run build
```

## Production Deployment

See `README.md` for AWS deployment strategy and configuration.

## Next Steps

1. Populate Pinecone index with FAQ data
2. Configure production environment variables
3. Set up monitoring and logging
4. Review security settings
5. Test authentication flows
6. Verify RAG retrieval quality

## Support

For issues or questions:
1. Check logs: `docker-compose logs [service]`
2. Review `README.md` for architecture details
3. Check `ARCHITECTURE.md` for system design








