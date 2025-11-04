# 🔧 Fix: Ollama Connection in Docker

## 🐛 Problem

The Docker container can't connect to Ollama running on Windows host, causing it to fallback to OpenAI (which has quota issues).

**Error:**
```
Failed to connect to Ollama at http://host.docker.internal:11434: Network is unreachable
```

## ✅ Solution Options

### Option 1: Use Host IP Address (Recommended)

Update `backend/.env` or `docker-compose.yml` to use your Windows host IP:

**Find your Windows host IP:**
```powershell
ipconfig | findstr IPv4
# Example output: 192.168.0.30
```

**Update `backend/.env`:**
```env
OLLAMA_BASE_URL=http://192.168.0.30:11434
```

**Or update `docker-compose.yml` environment variable:**
```yaml
- OLLAMA_BASE_URL=${OLLAMA_BASE_URL:-http://192.168.0.30:11434}
```

### Option 2: Fix host.docker.internal

If `host.docker.internal` should work, try:

1. **Restart Docker Desktop**
2. **Check Windows Firewall** - allow port 11434
3. **Verify Ollama is accessible from host:**
   ```powershell
   curl http://localhost:11434/api/tags
   ```

### Option 3: Use Docker Network Host Mode (Linux/Mac only)

On Windows, this doesn't work. Use Option 1 instead.

## 🚀 Quick Fix

**Step 1: Find your Windows IP**
```powershell
ipconfig | findstr IPv4
```

**Step 2: Update backend/.env**
```env
OLLAMA_BASE_URL=http://YOUR_IP_HERE:11434
```

**Step 3: Restart backend**
```powershell
docker-compose restart backend
```

**Step 4: Check logs**
```powershell
docker-compose logs backend | Select-String -Pattern "Ollama"
```

Should see:
```
✅ Ollama initialized successfully at http://YOUR_IP:11434 with model llama3
```

## ✅ What I Fixed in Code

1. **Removed automatic fallback to OpenAI** - Now if Ollama fails, it will just disable LLM service instead of trying OpenAI
2. **Better error messages** - Clearer logging about what went wrong
3. **Increased timeout** - Changed from 5s to 10s for connection test

## 🧪 Test Connection

Test if container can reach Ollama:

```powershell
# From inside container
docker-compose exec backend python -c "import requests; r = requests.get('http://YOUR_IP:11434/api/tags'); print('Status:', r.status_code)"
```

Or test from host:
```powershell
python -c "import requests; r = requests.get('http://192.168.0.30:11434/api/tags'); print('Status:', r.status_code)"
```

## 📝 Current Configuration

Your Windows host IP: `192.168.0.30`

Update `backend/.env`:
```env
OLLAMA_BASE_URL=http://192.168.0.30:11434
```

Then restart:
```powershell
docker-compose restart backend
```

---

## 🔍 Verify It Works

After updating, check logs:
```powershell
docker-compose logs backend | Select-String -Pattern "Ollama"
```

You should see:
```
✅ Ollama initialized successfully at http://192.168.0.30:11434 with model llama3
```

No more OpenAI quota errors! 🎉




