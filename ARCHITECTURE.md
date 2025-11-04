# Architecture Documentation

## System Architecture

### High-Level Overview

The Eloquent AI Chatbot is a full-stack application following a client-server architecture with the following components:

```
┌─────────────────┐
│   Next.js UI    │  (Frontend - Port 3000)
└────────┬────────┘
         │ HTTP/REST
         │
┌────────▼────────┐
│  FastAPI Backend│  (Backend - Port 8000)
└────────┬────────┘
         │
    ┌────┴────┬───────────┬────────────┐
    │         │           │            │
┌───▼──┐ ┌───▼────┐ ┌────▼────┐ ┌────▼─────┐
│PostgreSQL│ │Pinecone │ │ OpenAI  │ │ JWT Auth│
│ Database │ │ Vector  │ │   LLM   │ │  Token  │
└──────────┘ │   DB    │ └─────────┘ └─────────┘
             └─────────┘
```

## Component Details

### Backend Architecture (FastAPI)

#### Request Flow

1. **Authentication Layer**
   - JWT token validation via dependency injection
   - Supports both anonymous and authenticated users
   - Token stored in frontend localStorage

2. **API Layer** (`app/routers/`)
   - RESTful endpoints with proper HTTP methods
   - Request/response validation via Pydantic models
   - Error handling with appropriate HTTP status codes

3. **Service Layer** (`app/services/`)
   - **RAGService**: Handles vector database queries
   - **LLMService**: Manages LLM interactions
   - Business logic separation from API layer

4. **Data Layer** (`app/models/`)
   - SQLAlchemy ORM models
   - Database abstraction
   - Relationship management

#### RAG Implementation Flow

```
User Query
    │
    ├─► Generate Embedding (OpenAI)
    │
    ├─► Query Pinecone Vector DB
    │   ├─► Retrieve Top-K Similar Chunks
    │   └─► Filter by Minimum Score
    │
    ├─► Format Context for LLM
    │
    ├─► Build Prompt with:
    │   ├─► System Instructions
    │   ├─► RAG Context
    │   ├─► Conversation History
    │   └─► User Query
    │
    ├─► Generate Response (OpenAI GPT)
    │
    └─► Save to Database
        ├─► User Message
        └─► Assistant Response
```

### Frontend Architecture (Next.js)

#### Component Hierarchy

```
App Layout
├── AuthProvider (Context)
│   └── Auth State Management
│
└── Page
    ├── Sidebar
    │   ├── New Chat Button
    │   ├── User Info
    │   └── Conversation List
    │
    └── ChatInterface
        ├── Message List (MessageBubble)
        │   ├── User Messages
        │   └── AI Responses (Markdown)
        │
        └── ChatInput
            └── Send Message
```

#### State Management

- **Zustand Store**: Global chat state (messages, conversations)
- **React Context**: Authentication state
- **Local State**: Component-specific UI state

#### API Communication

- Axios client with interceptors
- Automatic token injection
- Error handling and retry logic
- Type-safe API calls

## Database Schema

### Users Table
```sql
- id (UUID, Primary Key)
- username (String, Unique, Nullable)
- email (String, Unique, Nullable)
- hashed_password (String, Nullable)
- is_anonymous (Boolean)
- is_active (Boolean)
- created_at (DateTime)
- updated_at (DateTime)
- last_login (DateTime)
```

### Conversations Table
```sql
- id (UUID, Primary Key)
- user_id (UUID, Foreign Key → users.id)
- title (String)
- message_count (Integer)
- created_at (DateTime)
- updated_at (DateTime)
```

### Messages Table
```sql
- id (UUID, Primary Key)
- conversation_id (UUID, Foreign Key → conversations.id)
- role (String: 'user' | 'assistant' | 'system')
- content (Text)
- retrieved_context (JSON, Nullable)
- rag_scores (JSON, Nullable)
- created_at (DateTime)
```

## Security Architecture

### Authentication Flow

1. **Anonymous Users**
   - POST `/api/auth/anonymous`
   - Returns JWT token with `is_anonymous: true`
   - Token stored in localStorage
   - Can persist chat history

2. **Authenticated Users**
   - POST `/api/auth/register` → Creates account
   - POST `/api/auth/login` → Validates credentials
   - Returns JWT token with user ID
   - Password hashed with bcrypt

### JWT Token Structure

```json
{
  "sub": "user-uuid",
  "is_anonymous": true/false,
  "exp": "expiration-timestamp"
}
```

### Security Measures

- Password hashing (bcrypt, 10 rounds)
- JWT token expiration (7 days default)
- CORS protection
- SQL injection prevention (ORM)
- Input validation (Pydantic)
- Environment variable protection

## Deployment Architecture

### Docker Compose (Local Development)

```
Services:
├── postgres (PostgreSQL 15)
├── backend (FastAPI)
└── frontend (Next.js)
```

### AWS Production Architecture

#### Recommended: App Runner

```
Internet
    │
    ├─► CloudFront (CDN)
    │       │
    │       ├─► App Runner (Frontend)
    │       │
    │       └─► App Runner (Backend)
    │               │
    │               ├─► RDS PostgreSQL (Multi-AZ)
    │               ├─► Secrets Manager
    │               └─► Pinecone (External)
```

#### Alternative: ECS Fargate

```
Internet
    │
    ├─► CloudFront
    │       │
    │       ├─► ALB (Application Load Balancer)
    │       │       │
    │       │       ├─► ECS Service (Frontend)
    │       │       │   └─► Fargate Tasks
    │       │       │
    │       │       └─► ECS Service (Backend)
    │       │           └─► Fargate Tasks
    │       │
    │       └─► RDS (Private Subnet)
    │       └─► Secrets Manager
```

## Scalability Considerations

### Horizontal Scaling

- **Backend**: Stateless design allows multiple instances
- **Frontend**: Static assets served via CDN
- **Database**: Read replicas for read-heavy workloads
- **Load Balancing**: ALB/App Runner handles distribution

### Performance Optimizations

- **Database**: Connection pooling (SQLAlchemy)
- **Caching**: Consider Redis for session storage (future)
- **CDN**: CloudFront for static assets
- **Query Optimization**: Indexed database columns

### Monitoring

- **Application Logs**: CloudWatch Logs
- **Metrics**: CloudWatch Metrics (CPU, Memory, Request Count)
- **Health Checks**: `/api/health` endpoints
- **Error Tracking**: CloudWatch Alarms

## Environment Configuration

### Development
- Local PostgreSQL
- Docker Compose orchestration
- Hot reload enabled
- Debug logging

### Production
- RDS PostgreSQL (Multi-AZ)
- Container orchestration (ECS/EKS/App Runner)
- Environment variables via Secrets Manager
- Production logging and monitoring

## Integration Points

### Pinecone Vector Database
- Endpoint: Configured via environment variables
- Index: `llama-text-embed-v2`
- Embedding Model: OpenAI `text-embedding-ada-002`
- Query: Semantic search with similarity scoring

### OpenAI Integration
- **Embeddings**: `text-embedding-ada-002` (1536 dimensions)
- **Chat Completions**: `gpt-3.5-turbo` (configurable)
- Rate limiting and error handling

## Future Enhancements

1. **Caching Layer**: Redis for frequently accessed data
2. **Rate Limiting**: Prevent API abuse
3. **Streaming Responses**: Real-time message streaming
4. **Analytics**: User interaction tracking
5. **Multi-tenancy**: Support for multiple organizations
6. **Advanced RAG**: Hybrid search (semantic + keyword)

## Error Handling Strategy

### Backend
- Try-except blocks in service layers
- HTTP status codes for different error types
- Detailed error logging
- Graceful degradation (RAG failures don't break chat)

### Frontend
- Error boundaries for React components
- API error handling with user-friendly messages
- Retry logic for transient failures
- Loading states for better UX

## Testing Strategy

### Backend Tests
- Unit tests for services
- Integration tests for API endpoints
- Database tests with test fixtures

### Frontend Tests
- Component tests (React Testing Library)
- Integration tests for user flows
- E2E tests (Playwright/Cypress)

## Conclusion

This architecture provides a scalable, maintainable, and production-ready foundation for the AI chatbot application. The separation of concerns, proper abstraction layers, and cloud-native design enable easy scaling and future enhancements.








