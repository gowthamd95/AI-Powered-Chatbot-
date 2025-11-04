# Quick Reference Guide

## Environment Variables

### Required

```bash
SECRET_KEY=<random-32-char-string>
PINECONE_API_KEY=<your-pinecone-key>
OPENAI_API_KEY=<your-openai-key>
```

### Optional (with defaults)

```bash
PINECONE_ENVIRONMENT=us-east-1-aws
PINECONE_INDEX_NAME=llama-text-embed-v2
OPENAI_MODEL=gpt-3.5-turbo
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/chatbot_db
```

## Common Commands

### Docker Compose

```bash
# Start all services
docker-compose up

# Start in background
docker-compose up -d

# View logs
docker-compose logs -f [service_name]

# Stop services
docker-compose down

# Rebuild and start
docker-compose up --build

# Clean restart (removes volumes)
docker-compose down -v && docker-compose up --build
```

### Backend

```bash
# Run locally
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# Run tests (when implemented)
pytest tests/
```

### Frontend

```bash
# Run locally
cd frontend
npm install
npm run dev

# Build for production
npm run build
npm start

# Type check
npm run type-check
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register user
- `POST /api/auth/login` - Login user  
- `POST /api/auth/anonymous` - Create anonymous session
- `GET /api/auth/me` - Get current user

### Chat
- `POST /api/chat/` - Send message
- `GET /api/chat/conversations` - List conversations
- `GET /api/chat/conversations/{id}` - Get conversation
- `DELETE /api/chat/conversations/{id}` - Delete conversation

### Health
- `GET /api/health` - Health check
- `GET /api/health/ready` - Readiness check

## Default Ports

- Frontend: `3000`
- Backend: `8000`
- PostgreSQL: `5432`

## Important Notes

### Embedding Model Dimensions

The RAG service uses OpenAI's `text-embedding-ada-002` by default (1536 dimensions).

**If your Pinecone index uses `llama-text-embed-v2`**, you need to:

1. **Option A**: Update `backend/app/services/rag_service.py` to use the llama embedding API/service
2. **Option B**: Ensure your Pinecone index was created with 1536 dimensions to match OpenAI embeddings
3. **Option C**: Use the appropriate embedding service that matches your Pinecone index dimensions

### Database Schema

Tables are auto-created on first startup. For production, use Alembic migrations:

```bash
cd backend
alembic init alembic
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

## Troubleshooting

### Port conflicts
```bash
# Find process using port
# Windows:
netstat -ano | findstr :8000
# Linux/Mac:
lsof -i :8000

# Kill process or change port in docker-compose.yml
```

### Database connection errors
- Verify PostgreSQL is running: `docker-compose ps postgres`
- Check DATABASE_URL format
- Verify network connectivity

### Pinecone errors
- Verify API key is correct
- Check index name matches
- Verify embedding dimensions match index
- Check network access to Pinecone

### Frontend build errors
```bash
# Clear cache
rm -rf .next node_modules
npm install
npm run build
```

## File Structure

```
.
├── backend/
│   ├── app/
│   │   ├── core/          # Configuration, database, security
│   │   ├── models/        # SQLAlchemy models
│   │   ├── routers/      # API endpoints
│   │   └── services/     # Business logic (RAG, LLM)
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── app/              # Next.js app router
│   ├── components/       # React components
│   ├── contexts/         # React contexts
│   ├── lib/              # Utilities
│   ├── store/            # State management
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── README.md
├── ARCHITECTURE.md
└── SETUP.md
```

## Development Workflow

1. **Start services**: `docker-compose up`
2. **Make changes**: Edit files (hot reload enabled)
3. **Test**: Use frontend at http://localhost:3000
4. **Debug**: Check logs with `docker-compose logs`
5. **Rebuild**: `docker-compose up --build` after dependency changes

## Production Checklist

- [ ] Set strong SECRET_KEY
- [ ] Configure production database (RDS)
- [ ] Set up AWS Secrets Manager
- [ ] Configure CORS origins
- [ ] Enable HTTPS
- [ ] Set up monitoring (CloudWatch)
- [ ] Configure auto-scaling
- [ ] Set up database backups
- [ ] Review security settings
- [ ] Test RAG retrieval quality
- [ ] Load test the application
- [ ] Set up error tracking

## Support Resources

- **Architecture**: See `ARCHITECTURE.md`
- **Setup**: See `SETUP.md`
- **Deployment**: See `README.md` (AWS section)
- **API Docs**: http://localhost:8000/docs (when running)








