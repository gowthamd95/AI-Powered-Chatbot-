# 🔧 Fix: Ollama Connection Issue & OpenAI Quota Error

## 🐛 Problem

1. **Docker container can't connect to Ollama** on Windows host
2. **Falls back to OpenAI** which has quota exceeded
3. **Error:** `openai.RateLimitError: Error code: 429 - insufficient_quota`

## ✅ Solution: Use Your Windows Host IP

Since `host.docker.internal` isn't working, use your actual Windows IP address.

### Step 1: Update backend/.env

**Find your Windows IP:**
```powershell
ipconfig | findstr IPv4
# Your IP: 192.168.0.30
```

**Update `backend/.env`:**
```env
OLLAMA_BASE_URL=http://192.168.0.30:11434
```

**Or use the PowerShell script:**
```powershell
.\update_ollama_url.ps1
```

### Step 2: Make Ollama Accessible from Docker

**Check if Ollama is listening on all interfaces:**
```powershell
netstat -an | findstr 11434
```

**If Ollama is only listening on 127.0.0.1, you need to:**

#### Option A: Configure Ollama to listen on all interfaces

1. **Set environment variable:**
   ```powershell
   $env:OLLAMA_HOST="0.0.0.0:11434"
   ```

2. **Or update Ollama config file** (if it exists):
   - Check `C:\Users\gowtham\.ollama\config.json`
   - Add: `"host": "0.0.0.0:11434"`

3. **Restart Ollama:**
   - Close Ollama completely
   - Restart it

#### Option B: Use Windows Firewall Rules

1. **Allow port 11434 in Windows Firewall:**
   ```powershell
   New-NetFirewallRule -DisplayName "Allow Ollama 11434" -Direction Inbound -LocalPort 11434 -Protocol TCP -Action Allow
   ```

### Step 3: Restart Backend

```powershell
docker-compose restart backend
```

### Step 4: Verify Connection

**Check logs:**
```powershell
docker-compose logs backend | Select-String -Pattern "Ollama"
```

**Should see:**
```
✅ Ollama initialized successfully at http://192.168.0.30:11434 with model llama3
```

---

## 🔧 What I Fixed in Code

1. **Removed automatic OpenAI fallback** - When Ollama fails, it now disables LLM service instead of trying OpenAI
2. **Better error messages** - Clearer logging about connection issues
3. **No more quota errors** - Won't try OpenAI when Ollama is configured

---

## 🚀 Quick Fix Summary

**1. Update backend/.env:**
```env
OLLAMA_BASE_URL=http://192.168.0.30:11434
```

**2. Make Ollama accessible (if needed):**
```powershell
$env:OLLAMA_HOST="0.0.0.0:11434"
# Restart Ollama
```

**3. Allow firewall (if needed):**
```powershell
New-NetFirewallRule -DisplayName "Allow Ollama 11434" -Direction Inbound -LocalPort 11434 -Protocol TCP -Action Allow
```

**4. Restart backend:**
```powershell
docker-compose restart backend
```

---

## 🧪 Test Connection

**From host:**
```powershell
python -c "import requests; r = requests.get('http://192.168.0.30:11434/api/tags'); print('Status:', r.status_code)"
```

**From Docker container:**
```powershell
docker-compose exec backend python -c "import requests; r = requests.get('http://192.168.0.30:11434/api/tags'); print('Status:', r.status_code)"
```

Both should return `Status: 200`

---

## ✅ Expected Result

After fixing:
- ✅ No more OpenAI quota errors
- ✅ Ollama connection works from Docker
- ✅ LLM responses use local Ollama
- ✅ Embeddings use local Ollama

---

## 🐛 If Still Not Working

1. **Check Ollama is running:**
   ```powershell
   curl http://localhost:11434/api/tags
   ```

2. **Check Windows Firewall:**
   - Allow port 11434
   - Check if Docker is blocked

3. **Try alternative: Run backend locally** (not in Docker):
   ```powershell
   cd backend
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```
   
   This way backend runs on Windows and can use `localhost:11434`

---

For more details, see `FIX_OLLAMA_DOCKER.md`




