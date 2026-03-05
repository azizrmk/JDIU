# 🚀 Quick Start - AI Service JDIH

## ✅ Instalasi Berhasil!

FAISS telah berhasil di-install sebagai alternatif ChromaDB untuk Windows.

## 📝 Langkah Cepat

### 1. Pastikan Ollama Berjalan

```bash
# Cek Ollama
ollama list

# Jika belum ada model, pull:
ollama pull deepseek-coder:6.7b
```

### 2. Jalankan AI Service

```bash
cd ai_service
python app_faiss.py
```

**Output yang diharapkan:**
```
Initializing Ollama client...
Loading embedding model...
No existing index found. Loading documents...
✓ Loaded X document chunks

🚀 Starting JDIH AI Assistant API on http://0.0.0.0:8001
📚 Documents in index: X
🤖 Using model: deepseek-coder:6.7b
💾 Vector DB: FAISS
```

### 3. Test AI Service

Buka terminal baru:

```bash
# Health check
curl http://localhost:8001/health

# Test query
curl -X POST http://localhost:8001/ask ^
  -H "Content-Type: application/json" ^
  -d "{\"query\": \"Apa itu Surat Keputusan?\"}"
```

### 4. Jalankan Laravel

Terminal baru lagi:

```bash
cd Aplikasi
php artisan serve
```

### 5. Akses AI Chat

Buka browser: **http://localhost:8000/ai/chat**

Login terlebih dahulu, lalu akses menu "AI Assistant"

## 🎯 Penggunaan

### Contoh Pertanyaan:

✅ **Baik:**
- "Apa itu Surat Keputusan Rektor?"
- "Bagaimana prosedur pengajuan cuti akademik?"
- "Jelaskan tentang peraturan akademik"
- "Cari dokumen tentang beasiswa"

❌ **Kurang Baik:**
- "Halo" (terlalu pendek)
- "Berapa 2+2?" (tidak relevan)

### Fitur Chat:

- ✅ Real-time response
- ✅ Source display (dokumen yang digunakan)
- ✅ Similarity score
- ✅ Health check button
- ✅ Reload documents (admin only)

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
# AI Service health
curl http://localhost:8001/health

# Response:
{
  "status": "healthy",
  "documents_count": 25,
  "model": "deepseek-coder:6.7b",
  "vector_db": "FAISS"
}
```

### List Documents

```bash
curl http://localhost:8001/documents

# Response:
{
  "total_chunks": 25,
  "sources": {
    "SK_Rektor_2024.pdf": 10,
    "Pedoman_Akademik.pdf": 15
  }
}
```

## 🐛 Troubleshooting

### AI Service tidak bisa diakses

**Problem:** Connection refused

**Solution:**
```bash
# Pastikan service berjalan
cd ai_service
python app_faiss.py

# Cek port 8001
netstat -ano | findstr :8001
```

### Ollama error

**Problem:** Model not found

**Solution:**
```bash
ollama pull deepseek-coder:6.7b
ollama list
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

**Problem:** AI terlalu lambat

**Solution:**
1. Gunakan model lebih kecil:
   ```bash
   ollama pull llama3.2:1b
   ```

2. Edit `app_faiss.py`:
   ```python
   OLLAMA_MODEL = "llama3.2:1b"
   ```

3. Restart service

## 📁 File Penting

```
ai_service/
├── app_faiss.py              # ✅ Main service (FAISS)
├── app_chroma.py             # Alternative (ChromaDB)
├── requirements_faiss.txt    # ✅ Dependencies (FAISS)
├── requirements.txt          # Alternative (ChromaDB)
├── document_loader.py        # Document processor
├── faiss_index.bin          # Vector index (auto-created)
└── faiss_metadata.pkl       # Metadata (auto-created)

Aplikasi/
├── app/Http/Controllers/
│   └── AiChatController.php  # Laravel controller
├── resources/views/ai/
│   └── chat.blade.php        # Chat interface
└── routes/web.php            # Routes
```

## 🎨 Kustomisasi

### Ganti Model LLM

Edit `app_faiss.py`:
```python
OLLAMA_MODEL = "llama3.2:3b"  # Lebih cepat
# atau
OLLAMA_MODEL = "llama3:8b"    # Lebih akurat
```

### Adjust Context Size

Edit `app_faiss.py`:
```python
# Default k_top = 5
# Ubah di function generate_response()
```

### Chunk Size

Edit `document_loader.py`:
```python
def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50):
    # Adjust chunk_size dan overlap
```

## 🔐 Security

- ✅ AI service hanya di localhost
- ✅ Laravel authentication required
- ✅ Permission checks untuk admin
- ✅ CSRF protection
- ✅ Input validation

## 📈 Performance Tips

1. **Model Selection:**
   - `llama3.2:1b` - Tercepat (~1-2s)
   - `llama3.2:3b` - Balance (~2-4s)
   - `deepseek-coder:6.7b` - Akurat (~3-6s)

2. **Context Size:**
   - k_top=3 - Cepat
   - k_top=5 - Balance (default)
   - k_top=10 - Lengkap

3. **Hardware:**
   - RAM: Min 8GB (16GB recommended)
   - CPU: Multi-core recommended
   - GPU: Optional (untuk model besar)

## 📞 Support

Jika ada masalah:

1. Cek logs di terminal AI service
2. Cek Laravel logs: `Aplikasi/storage/logs/laravel.log`
3. Test endpoints manual dengan curl
4. Restart semua services

## 🎓 Next Steps

- [ ] Upload lebih banyak dokumen
- [ ] Test dengan berbagai pertanyaan
- [ ] Adjust model sesuai kebutuhan
- [ ] Monitor performance
- [ ] Setup production deployment

---

**Status:** ✅ Ready to Use  
**Version:** 1.0.0  
**Vector DB:** FAISS (Windows Compatible)  
**Last Updated:** 2025-01-15
