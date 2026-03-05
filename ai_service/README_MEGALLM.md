# 🚀 AI Service dengan MegaLLM DeepSeek

## 📋 Overview

AI Service ini menggunakan **MegaLLM** sebagai provider LLM dengan model **DeepSeek R1 Distill Llama 70B** melalui OpenAI-compatible API. Tidak perlu install Ollama lokal!

## ✨ Keunggulan MegaLLM

- ✅ **Cloud-based** - Tidak perlu install LLM lokal
- ✅ **Powerful Model** - DeepSeek R1 Distill Llama 70B
- ✅ **OpenAI Compatible** - Mudah digunakan
- ✅ **No GPU Required** - Berjalan di cloud
- ✅ **Fast Response** - Server optimized
- ✅ **Cost Effective** - Pay per use

## 🔧 Setup

### 1. Install Dependencies

```bash
cd ai_service
pip install -r requirements_faiss.txt
```

Dependencies yang di-install:
- `openai` - OpenAI Python client
- `faiss-cpu` - Vector database
- `sentence-transformers` - Embedding model
- `fastapi` & `uvicorn` - Web framework
- `python-dotenv` - Environment variables

### 2. Konfigurasi API Key

Edit file `.env`:

```env
MEGALLM_API_KEY=sk-mega-3ffa701fd709f9331ad5d276e5a91b04dc3fcd8c33dd4c3d177a2872bb0ba1dd
MEGALLM_BASE_URL=https://ai.megallm.io/v1
MEGALLM_MODEL=deepseek-r1-distill-llama-70b
STORAGE_PATH=../Aplikasi/storage/app/public/dokumen
```

### 3. Jalankan Service

```bash
python app_megallm.py
```

Output:
```
Initializing MegaLLM client...
Loading embedding model...
Testing MegaLLM connection...
✓ MegaLLM connection successful!

🚀 Starting JDIH AI Assistant API on http://0.0.0.0:8001
📚 Documents in index: X
🤖 Using model: deepseek-r1-distill-llama-70b
🌐 Provider: MegaLLM
💾 Vector DB: FAISS
```

## 🎯 Cara Kerja

### 1. Document Processing
```
Dokumen PDF/DOCX → Text Extraction → Chunking → Embedding (BAAI/bge-m3) → FAISS Index
```

### 2. Query Processing
```
User Query → Embedding → FAISS Search → Top-K Documents → Context Building
```

### 3. Answer Generation
```
Context + Query → MegaLLM API → DeepSeek R1 → Answer
```

## 📡 API Endpoints

### 1. Ask AI (POST /ask)

Tanya AI dengan context dari dokumen.

**Request:**
```json
{
  "query": "Apa itu Surat Keputusan Rektor?",
  "k_top": 5
}
```

**Response:**
```json
{
  "answer": "Surat Keputusan Rektor adalah...",
  "sources": [
    {
      "filename": "SK_Rektor_2024.pdf",
      "distance": 0.234,
      "metadata": {...}
    }
  ],
  "context_used": 5
}
```

### 2. Search Documents (POST /search)

Cari dokumen relevan tanpa generate jawaban.

**Request:**
```json
{
  "query": "akademik",
  "k_top": 10
}
```

### 3. Health Check (GET /health)

Cek status service.

**Response:**
```json
{
  "status": "healthy",
  "documents_count": 150,
  "model": "deepseek-r1-distill-llama-70b",
  "provider": "MegaLLM",
  "vector_db": "FAISS"
}
```

### 4. Test LLM (GET /test)

Test koneksi ke MegaLLM.

**Response:**
```json
{
  "status": "success",
  "response": "Hello! How can I help you?",
  "model": "deepseek-r1-distill-llama-70b"
}
```

### 5. Reload Documents (POST /reload)

Reload semua dokumen dari storage.

### 6. List Documents (GET /documents)

Lihat daftar dokumen yang sudah di-load.

### 7. Clear Documents (DELETE /documents)

Hapus semua dokumen dari index.

## 🔑 API Key Management

### Mendapatkan API Key

1. Daftar di https://megallm.io
2. Buat API key baru
3. Copy key ke file `.env`

### Security Best Practices

```bash
# Jangan commit .env ke git
echo ".env" >> .gitignore

# Gunakan environment variables di production
export MEGALLM_API_KEY="your-key-here"
```

## 🎨 Kustomisasi

### Ganti Model

Edit `.env`:
```env
# Model lain yang tersedia di MegaLLM
MEGALLM_MODEL=gpt-4
MEGALLM_MODEL=claude-3-opus
MEGALLM_MODEL=llama-3-70b
```

### Adjust Temperature

Edit `app_megallm.py`:
```python
response = llm_client.chat.completions.create(
    model=MEGALLM_MODEL,
    messages=[...],
    temperature=0.7,  # 0.0 = deterministic, 1.0 = creative
    max_tokens=500
)
```

### Context Size

```python
# Adjust k_top untuk lebih banyak/sedikit context
result = generate_response(query, k_top=10)  # Default: 5
```

## 📊 Perbandingan dengan Ollama

| Aspek | MegaLLM | Ollama |
|-------|---------|--------|
| **Setup** | ✅ Mudah (cloud) | ⚠️ Perlu install lokal |
| **GPU** | ✅ Tidak perlu | ⚠️ Recommended |
| **Model Size** | ✅ 70B+ available | ⚠️ Limited by hardware |
| **Speed** | ⚡ Fast (cloud) | 🐌 Depends on hardware |
| **Cost** | 💰 Pay per use | ✅ Free (local) |
| **Internet** | ⚠️ Required | ✅ Offline capable |
| **Maintenance** | ✅ Zero | ⚠️ Manual updates |

## 🧪 Testing

### Test Connection

```bash
curl http://localhost:8001/test
```

### Test Query

```bash
curl -X POST http://localhost:8001/ask \
  -H "Content-Type: application/json" \
  -d "{\"query\": \"Apa itu Surat Keputusan?\"}"
```

### Test Health

```bash
curl http://localhost:8001/health
```

## 🐛 Troubleshooting

### Error: API Key Invalid

**Problem:** `401 Unauthorized`

**Solution:**
```bash
# Cek API key di .env
cat .env | grep MEGALLM_API_KEY

# Pastikan key valid
# Regenerate key di dashboard MegaLLM jika perlu
```

### Error: Connection Timeout

**Problem:** Request timeout

**Solution:**
```bash
# Cek internet connection
ping ai.megallm.io

# Cek firewall/proxy settings
# Increase timeout di app_megallm.py jika perlu
```

### Error: Rate Limit

**Problem:** `429 Too Many Requests`

**Solution:**
- Tunggu beberapa saat
- Upgrade plan di MegaLLM
- Implement request throttling

### Slow Response

**Problem:** Response terlalu lambat

**Solution:**
1. Kurangi `max_tokens`:
   ```python
   max_tokens=200  # Default: 500
   ```

2. Kurangi context size:
   ```python
   k_top=3  # Default: 5
   ```

3. Gunakan model lebih kecil

## 💡 Tips Penggunaan

### Optimasi Cost

1. **Cache responses** untuk query yang sama
2. **Limit max_tokens** sesuai kebutuhan
3. **Adjust k_top** untuk balance accuracy/cost
4. **Batch requests** jika memungkinkan

### Optimasi Quality

1. **Increase k_top** untuk context lebih lengkap
2. **Adjust temperature** untuk creativity
3. **Improve prompts** untuk hasil lebih baik
4. **Fine-tune chunking** di document_loader.py

### Monitoring

```python
# Log setiap request
import logging
logging.info(f"Query: {query}, Tokens: {tokens_used}, Cost: ${cost}")
```

## 🔐 Security

- ✅ API key di environment variables
- ✅ HTTPS untuk semua requests
- ✅ Rate limiting di Laravel
- ✅ Input validation
- ✅ Error handling

## 📈 Performance

### Benchmarks (estimasi):

| Operation | Time |
|-----------|------|
| Document embedding | ~100ms per chunk |
| Vector search (FAISS) | ~50ms |
| LLM generation (MegaLLM) | ~1-3s |
| Total response | ~2-4s |

### Optimization Tips:

1. **Caching** - Cache frequent queries
2. **Batch Processing** - Process multiple queries together
3. **Async Requests** - Use async/await for parallel processing
4. **CDN** - Use CDN for static assets

## 🌐 Production Deployment

### Environment Variables

```bash
# Production .env
MEGALLM_API_KEY=your-production-key
MEGALLM_BASE_URL=https://ai.megallm.io/v1
MEGALLM_MODEL=deepseek-r1-distill-llama-70b
STORAGE_PATH=/var/www/jdih/storage/app/public/dokumen
```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements_faiss.txt .
RUN pip install -r requirements_faiss.txt

COPY . .
EXPOSE 8001

CMD ["python", "app_megallm.py"]
```

### Systemd Service

```ini
[Unit]
Description=JDIH AI Service
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/jdih/ai_service
Environment="MEGALLM_API_KEY=your-key"
ExecStart=/usr/bin/python3 app_megallm.py
Restart=always

[Install]
WantedBy=multi-user.target
```

## 📞 Support

- **MegaLLM Docs:** https://docs.megallm.io
- **OpenAI API Docs:** https://platform.openai.com/docs
- **FAISS Docs:** https://github.com/facebookresearch/faiss

## 🎓 Resources

- [MegaLLM Dashboard](https://megallm.io/dashboard)
- [DeepSeek Model Info](https://huggingface.co/deepseek-ai)
- [OpenAI Python Client](https://github.com/openai/openai-python)
- [FAISS Tutorial](https://github.com/facebookresearch/faiss/wiki)

---

**Version:** 1.0.0  
**Provider:** MegaLLM  
**Model:** DeepSeek R1 Distill Llama 70B  
**Vector DB:** FAISS  
**Last Updated:** 2025-01-15
