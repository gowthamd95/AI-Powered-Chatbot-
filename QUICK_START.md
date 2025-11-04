# 🚀 Quick Start Guide - Next Steps

## ✅ What's Done
- ✅ Ollama server is configured and running
- ✅ Backend `.env` file exists
- ✅ Application code is ready

## 🎯 Immediate Next Steps

### 1. Verify Llama3 Model is Installed

Check if llama3 model is available:
```powershell
ollama list
```

If you see `llama3` in the list, you're good! ✅

If not, install it:
```powershell
ollama pull llama3
```

### 2. Update `.env` File with Required Credentials

Edit `backend/.env` and update these **required** values:

#### 🔑 Pinecone (Required for RAG)
```env
PINECONE_API_KEY=your-actual-pinecone-api-key
PINECONE_INDEX=your-index-name
PINECONE_ENDPOINT=https://your-index-endpoint.pinecone.io
```

**How to get:**
1. Sign up at https://www.pinecone.io/
2. Create an index (1536 dimensions for OpenAI embeddings)
3. Copy API key, index name, and endpoint from dashboard

#### 🔑 OpenAI (Required for Embeddings)
```env
OPENAI_API_KEY=sk-your-actual-openai-api-key
```

**How to get:**
1. Sign up at https://platform.openai.com/
2. Create API key from dashboard
3. Free tier includes $5 credit

#### ✅ Ollama (Already Configured!)
```env
LLM_PROVIDER=ollama
LLM_MODEL=llama3
OLLAMA_BASE_URL=http://localhost:11434
```

### 3. Setup Database

#### Option A: Using Docker (Easiest)
```powershell
docker-compose up -d postgres
```

#### Option B: Local PostgreSQL
- Install PostgreSQL
- Create database: `chatbot_db`
- Update `DATABASE_URL` in `.env` if needed

### 4. Start the Backend

#### Option A: Using Docker
```powershell
docker-compose up backend
```

#### Option B: Local Development
```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Look for this in logs:**
```
✅ Ollama initialized successfully at http://localhost:11434 with model llama3
✅ Connected to Pinecone index: ...
```

### 5. Start the Frontend

#### Option A: Using Docker
```powershell
docker-compose up frontend
```

#### Option B: Local Development
```powershell
cd frontend
npm install
npm run dev
```

Frontend will be at: **http://localhost:3000**

### 6. Test Everything

1. **Backend Health:**
   ```powershell
   curl http://localhost:8000/api/health
   ```

2. **Open Frontend:**
   - Navigate to http://localhost:3000
   - Try sending a message

---

## 🔧 Quick Troubleshooting

### "Ollama connection failed"
- Verify: `curl http://localhost:11434/api/tags`
- If using Docker: `OLLAMA_BASE_URL=http://host.docker.internal:11434`

### "Model not found"
- Run: `ollama pull llama3`
- Verify: `ollama list`

### "Pinecone connection failed"
- Check API key is correct
- Verify index name matches exactly
- Ensure index is active in Pinecone dashboard

### "OpenAI embeddings failed"
- Check API key is valid
- Verify key has credits/quota

---

## 📊 Checklist

- [ ] Llama3 model installed (`ollama list`)
- [ ] Pinecone API key configured in `.env`
- [ ] Pinecone index name configured in `.env`
- [ ] OpenAI API key configured in `.env`
- [ ] Database running (Docker or local)
- [ ] Backend starts without errors
- [ ] Frontend accessible at http://localhost:3000

---

## 🎉 You're Ready!

Once all items are checked, your RAG chatbot is ready to use!

**Next:**
- Upload documents via `/api/ingest` endpoint
- Ask questions about your documents
- Chat interface will use RAG to provide contextual answers

---

For detailed setup instructions, see `SETUP_CHECKLIST.md`




