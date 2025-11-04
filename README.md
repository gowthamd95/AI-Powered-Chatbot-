# Eloquent AI Chatbot - Full-Stack RAG Application

A production-ready, full-stack AI chatbot application featuring Retrieval-Augmented Generation (RAG) for answering questions about fintech company FAQs. Built with FastAPI backend, Next.js frontend, Pinecone vector database, and PostgreSQL for chat persistence.

## 🏗️ Architecture Overview

### Tech Stack

**Backend:**
- FastAPI (Python) - High-performance async API framework
- PostgreSQL with asyncpg - Chat history persistence
- Pinecone - Vector database for semantic search
- OpenAI GPT - LLM for response generation
- JWT - Stateless authentication
- SQLAlchemy - ORM for database operations

**Frontend:**
- Next.js 14 - React framework with App Router
- TypeScript - Type-safe development
- Tailwind CSS - Utility-first styling
- Zustand - State management
- Axios - HTTP client

**Infrastructure:**
- Docker & Docker Compose - Containerization and orchestration
- Designed for AWS deployment (ECS, EKS, or App Runner)

## 📁 Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   ├── config.py          # Application configuration
│   │   │   ├── database.py        # Database setup
│   │   │   ├── security.py        # JWT and password hashing
│   │   │   └── dependencies.py    # Dependency injection
│   │   ├── models/
│   │   │   ├── user.py            # User model
│   │   │   ├── conversation.py   # Conversation model
│   │   │   └── message.py         # Message model
│   │   ├── routers/
│   │   │   ├── auth.py            # Authentication endpoints
│   │   │   ├── chat.py            # Chat endpoints
│   │   │   └── health.py          # Health checks
│   │   ├── services/
│   │   │   ├── rag_service.py     # RAG implementation
│   │   │   └── llm_service.py     # LLM integration
│   │   └── main.py                # FastAPI application entry
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── app/
│   │   ├── layout.tsx             # Root layout
│   │   ├── page.tsx               # Main page
│   │   └── globals.css            # Global styles
│   ├── components/
│   │   ├── ChatInterface.tsx      # Main chat UI
│   │   ├── MessageBubble.tsx      # Message component
│   │   ├── ChatInput.tsx          # Input component
│   │   └── Sidebar.tsx            # Sidebar with conversations
│   ├── contexts/
│   │   └── AuthContext.tsx        # Authentication context
│   ├── lib/
│   │   └── api.ts                 # API client
│   ├── store/
│   │   └── chatStore.ts           # Zustand store
│   ├── package.json
│   ├── Dockerfile
│   └── next.config.js
├── docker-compose.yml             # Local development orchestration
└── README.md                      # This file
```

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local backend development)
- Node.js 20+ (for local frontend development)
- Pinecone API key
- OpenAI API key

### Local Development Setup

1. **Clone the repository** (if applicable) or navigate to the project directory

2. **Set up environment variables**

   Create a `.env` file in the project root:
   ```bash
   # Security
   SECRET_KEY=your-secret-key-change-in-production

   # Pinecone
   PINECONE_API_KEY=your-pinecone-api-key
   PINECONE_ENVIRONMENT=us-east-1-aws
   PINECONE_INDEX_NAME=llama-text-embed-v2

   # OpenAI
   OPENAI_API_KEY=your-openai-api-key
   OPENAI_MODEL=gpt-3.5-turbo
   ```

3. **Start services with Docker Compose**

   ```bash
   docker-compose up --build
   ```

   This will start:
   - PostgreSQL database on port 5432
   - FastAPI backend on http://localhost:8000
   - Next.js frontend on http://localhost:3000

4. **Access the application**

   - Frontend: http://localhost:3000
   - Backend API docs: http://localhost:8000/docs

### Manual Setup (Without Docker)

#### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# Run database migrations (tables are auto-created on first run)
uvicorn app.main:app --reload
```

#### Frontend Setup

```bash
cd frontend
npm install

# Set environment variable
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Run development server
npm run dev
```

## 🔑 Key Features

### 1. **RAG Implementation**
- Semantic search using Pinecone vector database
- Retrieves top-k relevant context chunks before generating responses
- Configurable similarity thresholds
- Reduces AI hallucinations by grounding responses in knowledge base

### 2. **User Management**
- **Anonymous Users**: First-time visitors get temporary sessions with persisted chat history
- **Authenticated Users**: Registered users with permanent accounts
- JWT-based stateless authentication
- Secure password hashing with bcrypt

### 3. **Chat Persistence**
- PostgreSQL database stores all conversations and messages
- Conversation history accessible across sessions
- Efficient querying with proper indexing
- Automatic conversation titles from first message

### 4. **Modern UI/UX**
- ChatGPT-inspired interface for familiar user experience
- Responsive design with Tailwind CSS
- Real-time message streaming
- Sidebar with conversation history
- Markdown rendering for AI responses
- Loading states and error handling

### 5. **Production Ready**
- Docker containerization for both services
- Health check endpoints
- Error handling and logging
- CORS configuration
- Environment-based configuration
- Security best practices

## 📡 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/anonymous` - Create anonymous user session
- `GET /api/auth/me` - Get current user info

### Chat
- `POST /api/chat/` - Send message and get AI response
- `GET /api/chat/conversations` - List user conversations
- `GET /api/chat/conversations/{id}` - Get conversation details
- `DELETE /api/chat/conversations/{id}` - Delete conversation

### Health
- `GET /api/health` - Basic health check
- `GET /api/health/ready` - Readiness check

## 🔒 Security Considerations

- JWT tokens with configurable expiration
- Password hashing with bcrypt
- CORS protection
- SQL injection prevention (SQLAlchemy ORM)
- Input validation with Pydantic
- Environment variable protection
- Non-root Docker containers

## 🚢 AWS Deployment Strategy

### Architecture Design

The application is designed for deployment on AWS using one of the following patterns:

#### Option 1: AWS App Runner (Recommended for Simplicity)

**Services:**
- **App Runner** - Containerized application hosting (Backend & Frontend)
- **RDS PostgreSQL** - Managed database
- **Secrets Manager** - Environment variables and API keys
- **CloudFront** - CDN for frontend
- **Route 53** - DNS management

**Advantages:**
- Simple deployment process
- Auto-scaling
- Built-in load balancing
- Minimal infrastructure management

**Deployment Steps:**
1. Push Docker images to ECR (Elastic Container Registry)
2. Create App Runner services for backend and frontend
3. Configure RDS PostgreSQL instance
4. Store secrets in AWS Secrets Manager
5. Set up CloudFront distribution for frontend
6. Configure environment variables in App Runner

#### Option 2: AWS ECS with Fargate

**Services:**
- **ECS Fargate** - Container orchestration
- **Application Load Balancer** - Load balancing
- **RDS PostgreSQL** - Managed database
- **Secrets Manager** - Secrets management
- **CloudFront** - CDN
- **VPC** - Network isolation

**Advantages:**
- More control over infrastructure
- Better for complex architectures
- Cost-effective at scale

**Deployment Steps:**
1. Create ECR repositories for backend and frontend
2. Push Docker images
3. Create ECS cluster and task definitions
4. Set up ALB with target groups
5. Configure RDS in private subnet
6. Set up security groups and IAM roles
7. Deploy services using ECS service definitions

#### Option 3: AWS EKS (Kubernetes)

**Services:**
- **EKS** - Managed Kubernetes
- **RDS PostgreSQL** - Database
- **Secrets Manager** - Secrets
- **CloudFront** - CDN
- **Ingress Controller** - Traffic management

**Advantages:**
- Kubernetes orchestration
- Advanced scaling and deployment strategies
- Microservices-ready

**Deployment Steps:**
1. Create EKS cluster
2. Set up node groups
3. Deploy application using Kubernetes manifests
4. Configure ingress and services
5. Set up database connections
6. Configure autoscaling

### Environment Variables for AWS

Store the following in AWS Secrets Manager:

```
SECRET_KEY=<strong-random-secret>
DATABASE_URL=<rds-connection-string>
PINECONE_API_KEY=<pinecone-key>
PINECONE_ENVIRONMENT=us-east-1-aws
PINECONE_INDEX_NAME=llama-text-embed-v2
OPENAI_API_KEY=<openai-key>
OPENAI_MODEL=gpt-3.5-turbo
CORS_ORIGINS=["https://yourdomain.com"]
```

### Database Considerations

- **RDS PostgreSQL**: Use Multi-AZ for production
- **Connection Pooling**: Configure SQLAlchemy pool settings
- **Backups**: Enable automated backups
- **Monitoring**: Set up CloudWatch alarms

### Scaling Considerations

- **Horizontal Scaling**: Stateless backend allows multiple instances
- **Database Connection Pooling**: Configure appropriate pool sizes
- **CDN Caching**: Use CloudFront for static assets
- **Auto-scaling**: Configure based on CPU/memory metrics

### Monitoring and Logging

- **CloudWatch Logs**: Application logs
- **CloudWatch Metrics**: Performance metrics
- **X-Ray**: Distributed tracing (optional)
- **Health Checks**: Use `/api/health` endpoints

### Cost Optimization

- Use reserved instances for RDS
- Implement auto-scaling to match demand
- Use S3 for static assets
- Consider Aurora Serverless for variable workloads

## 🧪 Testing

### Backend Testing

```bash
cd backend
pytest tests/
```

### Frontend Testing

```bash
cd frontend
npm test
```

## 📝 Configuration

### Backend Configuration

Edit `backend/app/core/config.py` or set environment variables:

- `SECRET_KEY` - JWT signing key
- `DATABASE_URL` - PostgreSQL connection string
- `PINECONE_API_KEY` - Pinecone API key
- `OPENAI_API_KEY` - OpenAI API key
- `RAG_TOP_K` - Number of context chunks to retrieve
- `RAG_MIN_SCORE` - Minimum similarity score

### Frontend Configuration

Set `NEXT_PUBLIC_API_URL` to point to your backend:

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 🔧 Development

### Adding New Features

1. **Backend**: Add routes in `app/routers/`, services in `app/services/`
2. **Frontend**: Add components in `components/`, update API client in `lib/api.ts`

### Database Migrations

Tables are auto-created on startup. For production, use Alembic:

```bash
alembic init alembic
alembic revision --autogenerate -m "Description"
alembic upgrade head
```

## 🐛 Troubleshooting

### Database Connection Issues
- Ensure PostgreSQL is running and accessible
- Check `DATABASE_URL` format
- Verify network connectivity in Docker

### Pinecone Connection Issues
- Verify API key and index name
- Check network access to Pinecone
- Ensure embedding model matches index

### Frontend Not Loading
- Check `NEXT_PUBLIC_API_URL` configuration
- Verify backend is running
- Check browser console for errors

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [Pinecone Documentation](https://docs.pinecone.io/)
- [AWS App Runner](https://aws.amazon.com/apprunner/)
- [AWS ECS Documentation](https://docs.aws.amazon.com/ecs/)

## 📄 License

This project is created for the Eloquent AI technical assessment.

## 👤 Author

Built for Eloquent AI technical assignment demonstration.

---

## ⚠️ Important Configuration Notes

### Embedding Model Configuration

The RAG service is configured to use OpenAI's `text-embedding-ada-002` embedding model (1536 dimensions) by default. 

**If your Pinecone index uses `llama-text-embed-v2`** (as specified in the requirements), you have two options:

1. **Use matching embedding service**: Update `backend/app/services/rag_service.py` to use the llama-text-embed-v2 embedding API/service that matches your Pinecone index dimensions.

2. **Use OpenAI embeddings with compatible index**: Ensure your Pinecone index was created with 1536 dimensions to match OpenAI's embedding model.

The current implementation uses OpenAI embeddings as a default, but you should verify the embedding dimensions match your Pinecone index configuration.

