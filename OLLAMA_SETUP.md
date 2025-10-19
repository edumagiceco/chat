# Ollama Setup Guide for AI Chat Interface

This project uses **Ollama** to run the AI model completely locally on your Mac. No API keys or internet connection required for AI responses!

## What is Ollama?

Ollama allows you to run large language models locally on your Mac. This means:
- ✅ **No API costs** - completely free
- ✅ **Privacy** - all data stays on your machine
- ✅ **Offline** - works without internet
- ⚠️ **Slower** - local models are slower than cloud APIs (10-60 seconds)

## Installation

### 1. Install Ollama

```bash
# Download from official website
open https://ollama.ai

# Or install with Homebrew
brew install ollama
```

### 2. Start Ollama Service

```bash
# Start Ollama (keep this running)
ollama serve
```

**Leave this terminal window open!** Ollama must be running for the chatbot to work.

### 3. Pull the gpt-oss:20b Model

In a **new terminal**:

```bash
# Pull the model (this will download ~12GB)
ollama pull gpt-oss:20b

# Verify it's installed
ollama list
```

Expected output:
```
NAME            ID              SIZE    MODIFIED
gpt-oss:20b     abc123def456    12 GB   2 minutes ago
```

### 4. Test the Model

```bash
# Quick test
ollama run gpt-oss:20b "What is 2+2?"
```

You should see a response like: "2+2 equals 4."

## Using with the Chat Interface

### Backend Configuration

The backend is already configured to use Ollama. Check `backend/.env`:

```bash
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=gpt-oss:20b
AI_TIMEOUT=60
```

### Test Ollama Connectivity

Before starting the backend, run the test script:

```bash
cd backend
poetry run python test_ollama.py
```

This will verify:
- ✅ Ollama is running
- ✅ gpt-oss:20b model is available
- ✅ Model responds to test prompts
- ✅ Response time is acceptable

### Start the Application

Once the test passes:

1. **Terminal 1**: Keep Ollama running (`ollama serve`)
2. **Terminal 2**: Start PostgreSQL (`docker-compose up -d`)
3. **Terminal 3**: Start backend (`cd backend && poetry run uvicorn app.main:app --reload`)
4. **Terminal 4**: Start frontend (`cd frontend && npm run dev`)

## Troubleshooting

### "Cannot connect to Ollama"

**Symptom**: Backend shows error: "Cannot connect to Ollama. Please ensure Ollama is running..."

**Solution**:
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# If not, start it
ollama serve
```

### "Model not found: gpt-oss:20b"

**Symptom**: Backend shows error about missing model

**Solution**:
```bash
# Pull the model
ollama pull gpt-oss:20b

# Verify it's there
ollama list
```

### Slow Response Times

**Symptom**: AI takes 30-60 seconds to respond

**Cause**: Local LLMs are slower than cloud APIs, especially on older Macs.

**Solutions**:
1. **Use a smaller model** (faster but less accurate):
   ```bash
   # Pull a smaller model
   ollama pull llama2:7b

   # Update backend/.env
   OLLAMA_MODEL=llama2:7b
   ```

2. **Increase timeout** in `backend/.env`:
   ```
   AI_TIMEOUT=120
   ```

3. **Close other applications** to free up RAM/CPU

### Out of Memory

**Symptom**: Ollama crashes or system becomes slow

**Cause**: gpt-oss:20b requires ~16GB RAM

**Solutions**:
1. Close other applications
2. Use a smaller model:
   ```bash
   ollama pull llama2:7b  # Requires ~4GB RAM
   ```

## Alternative Models

You can use any Ollama model. Popular options:

| Model | Size | RAM Needed | Speed | Quality |
|-------|------|------------|-------|---------|
| gpt-oss:20b | 12GB | 16GB | Slow | Best |
| llama2:13b | 7.3GB | 10GB | Medium | Good |
| llama2:7b | 3.8GB | 6GB | Fast | Decent |
| mistral:7b | 4.1GB | 6GB | Fast | Good |

To change models:

```bash
# Pull new model
ollama pull llama2:7b

# Update backend/.env
OLLAMA_MODEL=llama2:7b

# Restart backend
```

## Performance Tips

1. **First request is slowest** - Ollama loads the model into memory on first use
2. **Keep Ollama running** - stopping and starting adds overhead
3. **Use SSD** - ensure Ollama models are on SSD, not external drive
4. **Monitor resources**:
   ```bash
   # Check Ollama CPU/RAM usage
   top -pid $(pgrep ollama)
   ```

## Verifying Everything Works

Run this complete test:

```bash
# 1. Check Ollama is running
ollama list

# 2. Test the model directly
ollama run gpt-oss:20b "Say hello in one word"

# 3. Test via backend
cd backend
poetry run python test_ollama.py

# 4. Start everything and test via chat interface
# Open http://localhost:5173
# Type: "What is 2+2?"
# You should get a response within 60 seconds
```

## Resources

- **Ollama Documentation**: https://github.com/ollama/ollama
- **Model Library**: https://ollama.ai/library
- **Discord Support**: https://discord.gg/ollama

## Summary

✅ **Pros**:
- No API costs
- Complete privacy
- Works offline
- Easy to switch models

❌ **Cons**:
- Slower than cloud APIs (10-60s vs 1-5s)
- Requires powerful Mac (16GB+ RAM recommended)
- Large disk space (12GB+ per model)

For this chat interface, Ollama provides a completely free and private AI assistant running on your own machine! 🚀
