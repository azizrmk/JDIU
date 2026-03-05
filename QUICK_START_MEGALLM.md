# 🚀 Quick Start - AI Service dengan MegaLLM

## ✅ Setup Selesai!

AI Service sudah siap menggunakan **MegaLLM DeepSeek R1** - tidak perlu install Ollama!

## 🎯 Keunggulan

- ✅ **No Local LLM** - Berjalan di cloud
- ✅ **Powerful Model** - DeepSeek R1 Distill Llama 70B
- ✅ **No GPU Required** - Hemat resource
- ✅ **Fast Setup** - Langsung jalan
- ✅ **Easy to Use** - OpenAI-compatible API

## 📝 Langkah Cepat

### 1. Pastikan Dependencies Ter-install

```bash
cd ai_service
pip install openai python-dotenv faiss-cpu sentence-transformers fastapi uvicorn
```

### 2. Cek API Key

File `.env` sudah dibuat dengan API key Anda:

```env
MEGALLM_API_KEY=sk-mega-3ffa701fd709f9331ad5d276e5a91b04dc3fcd8c33dd4c3d177a2872bb0ba1dd
MEGALLM_BASE_URL=https://ai.megallm.io/v1
MEGALLM_MODEL=deepseek-r1-distill-llama-70b
```

### 3. Jalankan AI Service

```bash
cd ai_service
python app_megallm.py
```

**Output yang diharapkan:**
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

### 4. Test AI Service

Terminal baru:

```bash
# Health check
curl http://localhost:8001/health

# Test LLM connection
curl http://localhost:8001/test

# Test query
curl -X POST http://localhost:8001/ask ^
  -H "Content-Type: application/json" ^
  -d "{\"query\": \"Apa itu Surat Keputusan?\"}"
```

### 5. Jalankan Laravel

Terminal baru lagi:

```bash
cd Aplikasi
php artisan serve
```

### 6. Akses AI Chat

Browser: **http://localhost:8000/ai/chat**

Login → Klik menu "AI Assistant"

## 🎨 Contoh Penggunaan

### Via UI (Browser)

1. Buka http://localhost:8000/ai/chat
2. Login dengan akun Anda
3. Ketik pertanyaan:
   - "Apa itu Surat Keputusan Rektor?"
   - "Bagaimana prosedur pengajuan cuti?"
   - "Jelaskan tentang peraturan akademik"

### Via API (curl)

```bash
# Ask AI
curl -X POST http://localhost:8001/ask \
  -H "Content-Type: application/json" \
  -d "{\"query\": \"Apa itu Surat Keputusan Rektor?\", \"k_top\": 5}"

# Search documents only
curl -X POST http://localhost:8001/search \
  -H "Content-Type: application/json" \
  -d "{\"query\": \"akademik\", \"k_top\": 10}"

# Health check
curl http://localhost:8001/health

# Test LLM
curl http://localhost:8001/test
```

### Via Python

```python
import requests

# Ask AI
response = requests.post('http://localhost:8001/ask', json={
    'query': 'Apa itu Surat Keputusan Rektor?',
    'k_top': 5
})

result = response.json()
print(f"Answer: {result['answer']}")
print(f"Sources: {result['sources']}")
```

## 🔄 Reload Dokumen

Jika ada dokumen baru:

**Via UI:**
1. Login sebagai admin
2. Buka AI Chat
3. Klik tombol "Reload"

**Via API:**
```bash
curl -X POST http://localhost:8001/reload
```

## 📊 Monitoring

### Check Status

```bash
curl http://localhost:8001/health
```

Response:
```json
{
  "status": "healthy",
  "documents_count": 25,
  "model": "deepseek-r1-distill-llama-70b",
  "provider": "MegaLLM",
  "vector_db": "FAISS"
}
```

### Test LLM Connection

```bash
curl http://localhost:8001/test
```

Response:
```json
{
  "status": "success",
  "response": "Hello! How can I help you?",
  "model": "deepseek-r1-distill-llama-70b"
}
```

## 🐛 Troubleshooting

### AI Service tidak bisa diakses

**Problem:** Connection refused

**Solution:**
```bash
# Pastikan service berjalan
cd ai_service
python app_megallm.py

# Cek port 8001
netstat -ano | findstr :8001
```

### MegaLLM API Error

**Problem:** 401 Unauthorized

**Solution:**
```bash
# Cek API key di .env
type ai_service\.env

# Pastikan API key valid
# Regenerate di https://megallm.io jika perlu
```

### Connection Timeout

**Problem:** Request timeout ke MegaLLM

**Solution:**
```bash
# Cek internet connection
ping ai.megallm.io

# Cek firewall/proxy
# Pastikan port 443 (HTTPS) terbuka
```

### Dokumen tidak ter-load

**Problem:** No documents found

**Solution:**
```bash
# Cek folder dokumen
dir Aplikasi\storage\app\public\dokumen

# Upload dokumen via aplikasi JDIH
# Lalu reload via API atau UI
```

### Response lambat

**Problem:** AI response terlalu lambat

**Solution:**

1. Kurangi context size di request:
   ```json
   {"query": "...", "k_top": 3}
   ```

2. Adjust max_tokens di `app_megallm.py`:
   ```python
   max_tokens=200  # Default: 500
   ```

## 💡 Tips

### Pertanyaan yang Efektif

✅ **Baik:**
- "Apa itu Surat Keputusan Rektor?"
- "Bagaimana prosedur pengajuan cuti akademik?"
- "Jelaskan tentang peraturan akademik tahun 2024"
- "Cari dokumen tentang beasiswa"

❌ **Kurang Baik:**
- "Halo" (terlalu pendek)
- "Berapa 2+2?" (tidak relevan dengan dokumen)
- Pertanyaan di luar konteks JDIH

### Optimasi Performance

1. **Context Size:**
   - k_top=3 → Cepat, mungkin kurang lengkap
   - k_top=5 → Balance (default)
   - k_top=10 → Lengkap, lebih lambat

2. **Temperature:**
   - 0.0-0.3 → Konsisten, faktual
   - 0.4-0.7 → Balance (default)
   - 0.8-1.0 → Kreatif, variatif

3. **Max Tokens:**
   - 100-200 → Jawaban singkat
   - 300-500 → Balance (default)
   - 600+ → Jawaban detail

## 📁 File Struktur

```
ai_service/
├── app_megallm.py           # ✅ Main service (MegaLLM)
├── app_faiss.py             # Alternative (Ollama local)
├── .env                     # ✅ API key configuration
├── .env.example             # Template
├── requirements_faiss.txt   # ✅ Dependencies
├── document_loader.py       # Document processor
├── faiss_index.bin         # Vector index (auto-created)
├── faiss_metadata.pkl      # Metadata (auto-created)
└── README_MEGALLM.md       # Documentation

Aplikasi/
├── app/Http/Controllers/
│   └── AiChatController.php
├── resources/views/ai/
│   └── chat.blade.php
└── routes/web.php
```

## 🔐 Security

- ✅ API key di .env (tidak di-commit ke git)
- ✅ HTTPS untuk semua requests ke MegaLLM
- ✅ Laravel authentication required
- ✅ Permission checks untuk admin
- ✅ Input validation & sanitization

## 📈 Performance

### Benchmarks (estimasi):

| Operation | Time |
|-----------|------|
| Document embedding | ~100ms per chunk |
| Vector search (FAISS) | ~50ms |
| LLM generation (MegaLLM) | ~1-3s |
| Total response | ~2-4s |

### Comparison:

| Provider | Speed | Cost | Setup |
|----------|-------|------|-------|
| MegaLLM | ⚡ Fast | 💰 Pay | ✅ Easy |
| Ollama | 🐌 Slow* | ✅ Free | ⚠️ Complex |

*Depends on hardware

## 🎓 Next Steps

- [ ] Upload lebih banyak dokumen
- [ ] Test dengan berbagai pertanyaan
- [ ] Monitor usage & cost
- [ ] Adjust parameters sesuai kebutuhan
- [ ] Setup production deployment

## 📞 Support

**Dokumentasi:**
- `README_MEGALLM.md` - Dokumentasi lengkap
- `SETUP_AI_SERVICE.md` - Setup guide
- `AI_INTEGRATION_SUMMARY.md` - Summary

**Resources:**
- MegaLLM Dashboard: https://megallm.io/dashboard
- MegaLLM Docs: https://docs.megallm.io
- OpenAI API Docs: https://platform.openai.com/docs

**Troubleshooting:**
1. Cek logs di terminal AI service
2. Cek Laravel logs: `Aplikasi/storage/logs/laravel.log`
3. Test endpoints manual dengan curl
4. Restart services jika perlu

---

**Status:** ✅ Ready to Use  
**Version:** 1.0.0  
**Provider:** MegaLLM  
**Model:** DeepSeek R1 Distill Llama 70B  
**Vector DB:** FAISS  
**Last Updated:** 2025-01-15

🎉 **Selamat! AI Service siap digunakan!**
