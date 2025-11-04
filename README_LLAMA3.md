# 🦙 Llama 3 RAG Chatbot - Setup Guide

This guide will help you set up and run your RAG chatbot with **Llama 3** (via Ollama) instead of OpenAI.

## ✅ What's Changed

The backend now supports **both Ollama (Llama 3) and OpenAI** as LLM providers:
- **Primary**: Ollama with Llama 3 (runs locally, no API costs)
- **Fallback**: OpenAI (if Ollama is unavailable or if you prefer it)

---

## 🚀 Quick Start

### 1. Install Ollama

**Linux/macOS:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows:**
Download and install from [https://ollama.com/download](https://ollama.com/download)

### 2. Pull Llama 3 Model

```bash
ollama pull llama3
```

This will download the Llama 3 model (~4.7GB). The first time you run it, it may take a few minutes.

### 3. Start Ollama Server

Ollama runs as a service, but you can verify it's running:

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Or test it directly
ollama run llama3 "What is Retrieval-Augmented Generation?"
```

### 4. Configure Environment Variables

Create a `.env` file in the `backend/` directory (or copy from `.env.example`):

```env
# LLM Provider Configuration
LLM_PROVIDER=ollama
LLM_MODEL=llama3
OLLAMA_BASE_URL=http://localhost:11434

# Optional: OpenAI fallback (if you want to use OpenAI instead)
# LLM_PROVIDER=openai
# OPENAI_API_KEY=your-openai-api-key-here
```

### 5. Rebuild and Start Docker Containers

```bash
# Rebuild backend container to install Ollama library
docker-compose build backend

# Start all services
docker-compose up -d
```

### 6. Verify It Works

Check the backend logs to see if Ollama is connected:

```bash
docker-compose logs backend | grep -i ollama
```

You should see:
```
Ollama initialized successfully at http://localhost:11434 with model llama3
```

---

## 📋 Configuration Details

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | `ollama` | LLM provider: `ollama` or `openai` |
| `LLM_MODEL` | `llama3` | Model name (e.g., `llama3`, `llama3:8b`, `gpt-4o-mini`) |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama API endpoint |

### Supported Models

Ollama supports many models. You can use:
- `llama3` (default, ~4.7GB)
- `llama3:8b` (8B parameter variant)
- `llama3:70b` (70B parameter variant, requires more RAM)
- `mistral` (alternative to Llama 3)
- `codellama` (code-focused model)

To see available models:
```bash
ollama list
```

To pull a different model:
```bash
ollama pull llama3:8b
```

Then update `LLM_MODEL=llama3:8b` in your `.env` file.

---

## 🔧 Troubleshooting

### Ollama Connection Failed

**Issue**: Backend logs show "Failed to connect to Ollama"

**Solution**:
1. Verify Ollama is running:
   ```bash
   curl http://localhost:11434/api/tags
   ```

2. If running in Docker, ensure `OLLAMA_BASE_URL` points to the host:
   - **Linux/macOS**: `OLLAMA_BASE_URL=http://host.docker.internal:11434`
   - **Windows**: `OLLAMA_BASE_URL=http://host.docker.internal:11434` or `OLLAMA_BASE_URL=http://<your-ip>:11434`

3. Check if Ollama is accessible from the Docker container:
   ```bash
   docker-compose exec backend curl http://localhost:11434/api/tags
   ```

### Model Not Found

**Issue**: Backend logs show "Model not found" or 404 errors

**Solution**:
1. Ensure the model is pulled:
   ```bash
   ollama pull llama3
   ```

2. Verify the model name matches exactly:
   ```bash
   ollama list
   ```

3. Update `LLM_MODEL` in `.env` to match the model name exactly.

### Performance Issues

**Issue**: Responses are slow

**Solutions**:
1. Use a smaller model variant (e.g., `llama3:8b` instead of `llama3:70b`)
2. Reduce `MAX_TOKENS` in `.env` (default: 500)
3. Ensure sufficient RAM (Llama 3 8B needs ~8GB RAM)
4. Consider using GPU acceleration (see Ollama docs)

### Fallback to OpenAI

If Ollama fails to initialize, the backend will automatically fall back to OpenAI (if configured) or show an error message.

To force OpenAI:
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your-openai-api-key-here
```

---

## 🐳 Docker Deployment

### Running Ollama Inside Docker (Advanced)

If you want to run Ollama inside Docker:

1. Add an Ollama service to `docker-compose.yml`:
   ```yaml
   ollama:
     image: ollama/ollama:latest
     container_name: chatbot_ollama
     ports:
       - "11434:11434"
     volumes:
       - ollama_data:/root/.ollama
     networks:
       - chatbot_network
   ```

2. Update backend `OLLAMA_BASE_URL`:
   ```yaml
   - OLLAMA_BASE_URL=http://ollama:11434
   ```

3. Pull model inside the container:
   ```bash
   docker-compose exec ollama ollama pull llama3
   ```

---

## 📊 Comparison: Ollama vs OpenAI

| Feature | Ollama (Llama 3) | OpenAI |
|---------|------------------|--------|
| **Cost** | Free (local) | Pay-per-use |
| **Speed** | Fast (local) | Fast (cloud) |
| **Privacy** | 100% private | Data sent to OpenAI |
| **Rate Limits** | None | API rate limits |
| **Setup** | Requires local install | API key only |
| **RAM Required** | ~8GB for Llama 3 | None |

---

## 🔄 Switching Between Providers

You can easily switch between Ollama and OpenAI:

### Use Ollama (default):
```env
LLM_PROVIDER=ollama
LLM_MODEL=llama3
OLLAMA_BASE_URL=http://localhost:11434
```

### Use OpenAI:
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_MODEL=gpt-4o-mini
```

The backend will automatically use the configured provider.

---

## 📚 Additional Resources

- [Ollama Documentation](https://github.com/ollama/ollama)
- [Llama 3 Model Card](https://huggingface.co/meta-llama/Meta-Llama-3-8B)
- [Ollama Python Client](https://github.com/ollama/ollama-python)

---

## ✅ Next Steps

1. ✅ Install Ollama
2. ✅ Pull Llama 3 model
3. ✅ Configure `.env` file
4. ✅ Rebuild Docker containers
5. ✅ Test the chatbot!

Enjoy your **free, private, local** RAG chatbot with Llama 3! 🎉





