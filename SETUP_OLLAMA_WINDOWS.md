# 🦙 Setting Up Ollama on Windows - Step by Step

## ✅ Step 1: Start Ollama (if not already running)

Ollama should automatically start as a Windows service. To verify or start it manually:

### Option A: Check if it's running
Open a new PowerShell/Command Prompt and run:
```powershell
curl http://localhost:11434/api/tags
```

If you see a JSON response with models, Ollama is running! ✅

### Option B: Start Ollama manually
If the above doesn't work, start Ollama by:
1. Opening **Ollama** from Start Menu, OR
2. Running:
```powershell
& "$env:USERPROFILE\AppData\Local\Programs\Ollama\ollama.exe"
```

Wait a few seconds for it to start, then verify with Option A.

---

## ✅ Step 2: Pull Llama 3 Model

In PowerShell/Command Prompt, run:
```powershell
# Add Ollama to PATH (or use full path)
$env:PATH += ";$env:USERPROFILE\AppData\Local\Programs\Ollama"

# Pull Llama 3 model (~4.7GB, first time may take a few minutes)
ollama pull llama3
```

**Expected output:**
```
pulling manifest 
pulling a1b2c3d4e5f6... 100% ▕████████████████▏ 4.7 GB                         
pulling config 
pulling manifest 
verifying sha256 digest 
writing manifest 
success
```

---

## ✅ Step 3: Verify Model is Installed

Check installed models:
```powershell
ollama list
```

You should see:
```
NAME            ID              SIZE    MODIFIED
llama3          a1b2c3d4e5f6    4.7 GB  2 minutes ago
```

Test it works:
```powershell
ollama run llama3 "Hello, what can you do?"
```

---

## ✅ Step 4: Configure Backend for Windows Docker

Since you're using Docker Desktop on Windows, the Docker container needs to access Ollama running on your Windows host.

### Update Environment Variables

1. Create or update `backend/.env` file (copy from `backend/env.example.txt`):
   ```env
   # LLM Provider Configuration
   LLM_PROVIDER=ollama
   LLM_MODEL=llama3
   OLLAMA_BASE_URL=http://host.docker.internal:11434
   
   # ... other variables ...
   ```

   **Important**: Use `host.docker.internal:11434` instead of `localhost:11434` for Windows Docker Desktop!

2. If you don't have a `.env` file, copy the example:
   ```powershell
   Copy-Item backend\env.example.txt backend\.env
   ```

3. Edit `backend\.env` and update:
   - `OLLAMA_BASE_URL=http://host.docker.internal:11434`
   - `LLM_PROVIDER=ollama`
   - `LLM_MODEL=llama3`

---

## ✅ Step 5: Rebuild Backend Container

Rebuild the backend to install the Ollama Python library:

```powershell
docker-compose build backend
```

**Expected output:**
```
Successfully installed ollama-0.x.x ...
```

---

## ✅ Step 6: Restart Services

Restart the backend container:
```powershell
docker-compose restart backend
```

Or restart all services:
```powershell
docker-compose down
docker-compose up -d
```

---

## ✅ Step 7: Verify Integration

Check backend logs to confirm Ollama is connected:

```powershell
docker-compose logs backend | Select-String -Pattern "Ollama"
```

**You should see:**
```
Ollama initialized successfully at http://host.docker.internal:11434 with model llama3
```

If you see errors, check:
1. Is Ollama running on Windows? (`curl http://localhost:11434/api/tags`)
2. Is `OLLAMA_BASE_URL` set to `http://host.docker.internal:11434`?
3. Is the model pulled? (`ollama list`)

---

## ✅ Step 8: Test the Chatbot

1. Open your frontend at `http://localhost:3000`
2. Send a test message
3. Check backend logs:
   ```powershell
   docker-compose logs -f backend
   ```

You should see:
```
Generated Ollama response with XXX characters
```

---

## 🔧 Troubleshooting

### Issue: "Unable to connect to Ollama"

**Solution 1**: Verify Ollama is running on Windows:
```powershell
curl http://localhost:11434/api/tags
```

**Solution 2**: Check Docker can reach host:
```powershell
docker-compose exec backend curl http://host.docker.internal:11434/api/tags
```

**Solution 3**: If using Docker Desktop, ensure "Use the WSL 2 based engine" is enabled and try:
```env
OLLAMA_BASE_URL=http://<your-windows-ip>:11434
```
Get your Windows IP:
```powershell
ipconfig | Select-String "IPv4"
```

### Issue: "Model not found"

**Solution**: Pull the model:
```powershell
ollama pull llama3
```

### Issue: Slow responses

**Solutions**:
- Use a smaller model: `ollama pull llama3:8b` (then set `LLM_MODEL=llama3:8b`)
- Reduce `MAX_TOKENS` in `.env` (default: 500)
- Ensure sufficient RAM (Llama 3 needs ~8GB)

---

## 🎉 Success!

Once you see "Ollama initialized successfully" in the logs and can send messages, you're all set! 

Your chatbot is now running locally with **zero API costs** and **100% privacy**! 🚀

---

## 📝 Quick Reference

| Step | Command |
|------|---------|
| Start Ollama | Open from Start Menu or run `ollama.exe` |
| Pull model | `ollama pull llama3` |
| List models | `ollama list` |
| Test model | `ollama run llama3 "Hello"` |
| Check Ollama | `curl http://localhost:11434/api/tags` |
| Update .env | Set `OLLAMA_BASE_URL=http://host.docker.internal:11434` |
| Rebuild | `docker-compose build backend` |
| Restart | `docker-compose restart backend` |
| Check logs | `docker-compose logs backend \| Select-String Ollama` |





