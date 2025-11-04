# 🐳 Docker Quick Start Guide

## ✅ Prerequisites Checked
- ✅ Docker is installed (v28.1.1)
- ✅ Docker Compose is installed (v2.35.1)

## 🚀 How to Run Docker Services

### Option 1: Start All Services (Recommended for First Time)

This will start PostgreSQL, Backend, and Frontend all together:

```powershell
docker-compose up --build
```

**What this does:**
- Builds Docker images for backend and frontend
- Starts PostgreSQL database
- Starts FastAPI backend
- Starts Next.js frontend
- Shows logs from all services

**To run in background (detached mode):**
```powershell
docker-compose up -d --build
```

---

### Option 2: Start Services One by One

#### Step 1: Start PostgreSQL Database
```powershell
docker-compose up -d postgres
```

**Verify it's running:**
```powershell
docker ps
# Should show chatbot_postgres container
```

#### Step 2: Start Backend
```powershell
docker-compose up --build backend
```

**Or in background:**
```powershell
docker-compose up -d --build backend
```

#### Step 3: Start Frontend
```powershell
docker-compose up --build frontend
```

**Or in background:**
```powershell
docker-compose up -d --build frontend
```

---

### Option 3: Start Only What You Need

#### Just Database and Backend:
```powershell
docker-compose up --build postgres backend
```

#### Just Database:
```powershell
docker-compose up -d postgres
```

---

## 📊 Useful Docker Commands

### Check Running Containers
```powershell
docker ps
```

### View Logs
```powershell
# All services
docker-compose logs

# Specific service
docker-compose logs backend
docker-compose logs frontend
docker-compose logs postgres

# Follow logs (live updates)
docker-compose logs -f backend
```

### Stop Services
```powershell
# Stop all services
docker-compose down

# Stop specific service
docker-compose stop backend
```

### Restart Services
```powershell
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart backend
```

### Remove Everything (Clean Slate)
```powershell
# Stop and remove containers, networks
docker-compose down

# Remove containers, networks, AND volumes (⚠️ deletes database data)
docker-compose down -v
```

---

## 🔍 Check Service Status

### Check if Services are Running
```powershell
docker ps
```

**Expected output:**
```
CONTAINER ID   IMAGE                      STATUS         PORTS                    NAMES
xxx            chatbot_frontend           Up 2 minutes   0.0.0.0:3000->3000/tcp   chatbot_frontend
xxx            chatbot_backend             Up 2 minutes   0.0.0.0:8000->8000/tcp   chatbot_backend
xxx            postgres:15-alpine          Up 2 minutes   0.0.0.0:5433->5432/tcp   chatbot_postgres
```

### Test Backend Health
```powershell
curl http://localhost:8000/api/health
```

### Test Frontend
Open browser: http://localhost:3000

### Test Database Connection
```powershell
docker-compose exec postgres psql -U postgres -d chatbot_db -c "SELECT 1;"
```

---

## 🐛 Troubleshooting

### Docker Desktop Not Running
**Error:** `Cannot connect to the Docker daemon`

**Solution:**
1. Open Docker Desktop application
2. Wait for it to fully start (whale icon in system tray)
3. Try again

### Port Already in Use
**Error:** `Bind for 0.0.0.0:8000 failed: port is already allocated`

**Solutions:**
1. Stop the service using the port:
   ```powershell
   docker-compose stop backend
   ```
2. Or change the port in `docker-compose.yml`

### Container Won't Start
**Check logs:**
```powershell
docker-compose logs backend
```

**Rebuild from scratch:**
```powershell
docker-compose down
docker-compose build --no-cache
docker-compose up
```

### Database Connection Issues
**If backend can't connect to database:**
1. Verify postgres is running: `docker ps | findstr postgres`
2. Check database is healthy: `docker-compose ps`
3. Wait a few seconds for database to fully start

---

## 📝 Environment Variables

Docker Compose reads environment variables from:
1. `.env` file in project root (if exists)
2. `backend/.env` file (for backend-specific vars)
3. Environment variables in your shell

**Important:** Make sure `backend/.env` has:
- `PINECONE_API_KEY`
- `PINECONE_INDEX`
- `PINECONE_ENDPOINT`
- `OPENAI_API_KEY`

Docker Compose will pass these to the containers.

---

## 🎯 Quick Start (Recommended)

```powershell
# 1. Make sure you're in project root
cd D:\personal\personelDocs\job\interview_elq\task

# 2. Start all services (will build on first run)
docker-compose up --build

# 3. In another terminal, check logs
docker-compose logs -f backend
```

**Expected output in logs:**
```
✅ Ollama initialized successfully at http://host.docker.internal:11434 with model llama3
✅ Connected to Pinecone index: ...
✅ Application startup complete
```

---

## 🔗 Service URLs

Once running:
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Database:** localhost:5433 (external), postgres:5432 (internal)

---

## 💡 Tips

1. **First Time:** Use `--build` flag to build images
2. **Development:** Use `docker-compose up` (foreground) to see logs
3. **Production-like:** Use `docker-compose up -d` (background)
4. **Code Changes:** Backend and frontend have volumes mounted, so code changes reload automatically
5. **Database Persistence:** Data persists in `postgres_data` volume

---

For more details, see `SETUP_CHECKLIST.md` or `QUICK_START.md`




