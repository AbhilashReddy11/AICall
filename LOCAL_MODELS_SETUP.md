# Local Models Setup Guide

This guide explains how to use **FREE local AI models** instead of OpenAI to save costs.

## Why Use Local Models?

- ✅ **FREE** - No API costs
- ✅ **Privacy** - Data stays on your machine
- ✅ **No rate limits** - Use as much as you want
- ✅ **Offline capable** - Works without internet (after initial setup)

## Supported Options

### 1. Ollama (Recommended - Easiest)

**Best for:** Most users, easiest setup

**Setup:**
1. Install Ollama: https://ollama.ai/
2. Download a model:
   ```bash
   ollama pull llama3.2
   ```
3. Update `.env`:
   ```env
   MODEL_PROVIDER=ollama
   OLLAMA_BASE_URL=http://localhost:11434/v1
   OLLAMA_MODEL=llama3.2
   ```

**Available Models:**
- `llama3.2` - Recommended (fast, good quality, ~2GB)
- `llama3.1` - Better quality (~4GB)
- `mistral` - Fast and efficient
- `phi3` - Small and fast
- `gemma` - Google's model

**Check installed models:**
```bash
ollama list
```

**Test Ollama:**
```bash
ollama run llama3.2 "Hello, how are you?"
```

---

### 2. LM Studio (GUI-Based)

**Best for:** Users who prefer a GUI

**Setup:**
1. Download LM Studio: https://lmstudio.ai/
2. Install and open LM Studio
3. Download a model from the UI (search for "llama", "mistral", etc.)
4. Go to "Local Server" tab
5. Click "Start Server" (usually runs on port 1234)
6. Update `.env`:
   ```env
   MODEL_PROVIDER=local
   LOCAL_API_BASE_URL=http://localhost:1234/v1
   LOCAL_MODEL=gpt-3.5-turbo
   LOCAL_API_KEY=not-needed
   ```

**Note:** LM Studio uses "gpt-3.5-turbo" as the model name (it's just a label, not actually GPT).

---

### 3. vLLM / Text Generation Inference

**Best for:** Advanced users, production deployments

**Setup:**
1. Install vLLM:
   ```bash
   pip install vllm
   ```
2. Start server:
   ```bash
   python -m vllm.entrypoints.openai.api_server \
     --model meta-llama/Llama-3.2-3B-Instruct \
     --port 8000
   ```
3. Update `.env`:
   ```env
   MODEL_PROVIDER=local
   LOCAL_API_BASE_URL=http://localhost:8000/v1
   LOCAL_MODEL=meta-llama/Llama-3.2-3B-Instruct
   ```

---

## Quick Start with Ollama

### Step 1: Install Ollama

**Windows:**
- Download from https://ollama.ai/download
- Run the installer

**Mac:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### Step 2: Download a Model

```bash
# Recommended: llama3.2 (good balance of speed and quality)
ollama pull llama3.2

# Or try others:
ollama pull mistral      # Fast and efficient
ollama pull llama3.1     # Better quality, larger
ollama pull phi3         # Small and fast
```

### Step 3: Update .env

```env
MODEL_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434/v1
OLLAMA_MODEL=llama3.2

# You can remove OpenAI key if not using it:
# OPENAI_API_KEY=sk-...
```

### Step 4: Test

```bash
# Test Ollama is working
ollama run llama3.2 "What is 2+2?"

# Start your API server
uvicorn main:app --reload
```

---

## Model Comparison

| Model | Size | Speed | Quality | Best For |
|-------|------|-------|---------|----------|
| **llama3.2** | ~2GB | Fast | Good | Most users |
| **llama3.1** | ~4GB | Medium | Better | Better quality needed |
| **mistral** | ~4GB | Fast | Good | Fast responses |
| **phi3** | ~2GB | Very Fast | Good | Limited resources |
| **gemma** | ~2GB | Fast | Good | Alternative option |

---

## System Requirements

**Minimum:**
- 8GB RAM
- 4GB free disk space
- CPU (slower but works)

**Recommended:**
- 16GB+ RAM
- GPU (NVIDIA with 6GB+ VRAM)
- SSD storage

**Note:** Models run faster with GPU, but CPU works fine for most use cases.

---

## Troubleshooting

### Ollama not starting?
```bash
# Check if Ollama is running
ollama list

# Restart Ollama service
# Windows: Restart from Start Menu
# Mac/Linux: ollama serve
```

### Model not found?
```bash
# List installed models
ollama list

# Pull the model again
ollama pull llama3.2
```

### Connection refused?
- Make sure Ollama/LM Studio server is running
- Check the port number in `.env` matches the server port
- Try accessing the API directly:
  ```bash
  curl http://localhost:11434/v1/models
  ```

### Slow responses?
- Use a smaller model (llama3.2 instead of llama3.1)
- Close other applications
- Use GPU if available
- Reduce `max_tokens` in `ai_handler.py`

---

## Switching Between Providers

You can easily switch by changing `MODEL_PROVIDER` in `.env`:

```env
# Use OpenAI (paid)
MODEL_PROVIDER=openai
OPENAI_API_KEY=sk-...

# Use Ollama (free)
MODEL_PROVIDER=ollama
OLLAMA_MODEL=llama3.2

# Use LM Studio (free)
MODEL_PROVIDER=local
LOCAL_API_BASE_URL=http://localhost:1234/v1
```

No code changes needed! Just update `.env` and restart the server.

---

## Cost Comparison

| Provider | Cost per 1K tokens | Monthly (1000 calls) |
|----------|-------------------|---------------------|
| **OpenAI GPT-3.5** | ~$0.002 | ~$2-5 |
| **OpenAI GPT-4** | ~$0.03-0.06 | ~$30-60 |
| **Ollama** | $0 | $0 |
| **LM Studio** | $0 | $0 |
| **vLLM** | $0 | $0 |

**Savings:** Using local models can save **$2-60+ per month** depending on usage!

---

## Performance Tips

1. **Use GPU** - 10-50x faster than CPU
2. **Choose right model** - llama3.2 is a good balance
3. **Adjust max_tokens** - Lower = faster responses
4. **Keep model loaded** - Ollama keeps models in memory
5. **Use SSD** - Faster model loading

---

## Next Steps

1. Choose a provider (Ollama recommended)
2. Install and set up
3. Update `.env` file
4. Test with a simple call
5. Enjoy free AI calls! 🎉

For issues, check the troubleshooting section or the main README.md.

