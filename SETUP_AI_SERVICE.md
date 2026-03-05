# 🚀 Setup AI Service JDIH dengan ChromaDB

## 📋 Prerequisites

1. **Python 3.8+** - Untuk menjalankan AI service
2. **Ollama** - LLM lokal untuk generasi jawaban
3. **Laravel 9+** - Aplikasi JDIH
4. **Redis** (optional) - Untuk caching

## 🔧 Instalasi

### 1. Install Ollama

**Windows:**
```bash
# Download dari https://ollama.ai/download
# Install dan jalankan
```

**Linux/Mac:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Pull Model:**
```bash
ollama pull deepseek-coder:6.7b
```

### 2. Setup Python Environment

```bash
cd ai_service

# Buat virtual environment
python -m venv venv

# Aktifkan virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Konfigurasi Laravel

Edit file `Aplikasi/.env`:

```env
# Tambahkan konfigurasi AI Service
AI_SERVICE_URL=http://localhost:8001
AI_SERVICE_ENABLED=true
```

### 4. Pastikan Dokumen Ada

Pastikan ada dokumen di folder:
```
Aplikasi/storage/app/public/dokumen/
```

Upload beberapa dokumen PDF/DOCX melalui aplikasi JDIH.

## ▶️ Menjalankan Sistem

### 1. Jalankan Ollama (jika belum berjalan)

```bash
# Ollama biasanya auto-start
# Cek status:
ollama list
```

### 2. Jalankan AI Service

```bash
cd ai_service
python app_chroma.py
```

Output yang diharapkan:
```
Initializing Ollama client...
Loading embedding model...
Initializing ChromaDB...
✓ Created new collection: jdih_documents

Loading documents from storage...
Found 25 document chunks to process
✓ Loaded 25 document chunks

🚀 Starting JDIH AI Assistant API on http://0.0.0.0:8001
📚 Documents in collection: 25
🤖 Using model: deepseek-coder:6.7b
💾 Vector DB: ChromaDB at ./chroma_db
```

### 3. Jalankan Laravel

Di terminal baru:

```bash
cd Aplikasi
php artisan serve
```

### 4. Akses AI Chat

Buka browser: `http://localhost:8000/ai/chat`

## ✅ Testing

### Test AI Service

```bash
# Health check
curl http://localhost:8001/health

# Test query
curl -X POST http://localhost:8001/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "Apa itu Surat Keputusan?"}'
```

### Test dari Laravel

1. Login ke aplikasi JDIH
2. Klik menu "AI Assistant" di navigation
3. Ketik pertanyaan: "Apa itu Surat Keputusan Rektor?"
4. Tunggu response dari AI

## 🔄 Reload Dokumen

Jika ada dokumen baru:

1. Upload dokumen via aplikasi JDIH
2. Buka AI Chat
3. Klik tombol "Reload" (hanya untuk admin)
4. Tunggu proses selesai

Atau via API:
```bash
curl -X POST http://localhost:8001/reload
```

## 📊 Monitoring

### Check Status

```bash
# AI Service health
curl http://localhost:8001/health

# List documents
curl http://localhost:8001/documents
```

### Logs

AI Service akan menampilkan log di terminal:
- Request yang masuk
- Query processing time
- Error messages (jika ada)

## 🐛 Troubleshooting

### AI Service tidak bisa diakses

**Problem:** `Connection refused` saat akses AI chat

**Solution:**
```bash
# Pastikan AI service berjalan
cd ai_service
python app_chroma.py

# Cek port 8001 tidak digunakan aplikasi lain
netstat -ano | findstr :8001  # Windows
lsof -i :8001                  # Linux/Mac
```

### Ollama error

**Problem:** `Error: model not found`

**Solution:**
```bash
# Pull model lagi
ollama pull deepseek-coder:6.7b

# Cek model tersedia
ollama list
```

### Dokumen tidak ter-load

**Problem:** `No documents found in storage`

**Solution:**
```bash
# Cek path dokumen
ls Aplikasi/storage/app/public/dokumen

# Pastikan ada file PDF/DOCX
# Upload dokumen via aplikasi JDIH jika belum ada
```

### ChromaDB error

**Problem:** `Collection error` atau database corrupt

**Solution:**
```bash
# Hapus database dan reload
cd ai_service
rm -rf chroma_db
python app_chroma.py
```

### Slow response

**Problem:** AI response terlalu lambat

**Solution:**
1. Gunakan model lebih kecil:
   ```bash
   ollama pull llama3.2:1b
   ```
   
2. Edit `app_chroma.py`:
   ```python
   OLLAMA_MODEL = "llama3.2:1b"
   ```

3. Kurangi jumlah dokumen context:
   ```python
   # Di request
   {"query": "...", "k_top": 3}  # Default 5
   ```

## 📝 Tips Penggunaan

### Pertanyaan yang Efektif

✅ **Baik:**
- "Apa itu Surat Keputusan Rektor?"
- "Bagaimana prosedur pengajuan cuti akademik?"
- "Jelaskan tentang peraturan akademik tahun 2024"

❌ **Kurang Baik:**
- "Halo" (terlalu pendek)
- "Berapa 2+2?" (tidak relevan)
- Pertanyaan di luar konteks dokumen

### Optimasi Performance

1. **Model Selection:**
   - `llama3.2:1b` - Tercepat, akurasi standar
   - `llama3.2:3b` - Balance speed & accuracy
   - `deepseek-coder:6.7b` - Lebih akurat, lebih lambat

2. **Context Size:**
   - k_top=3 - Cepat, mungkin kurang lengkap
   - k_top=5 - Balance (default)
   - k_top=10 - Lebih lengkap, lebih lambat

3. **Chunking:**
   - Edit `document_loader.py` untuk adjust chunk size
   - Default: 500 kata dengan overlap 50

## 🔐 Security

- AI service hanya accessible dari localhost
- Laravel handle authentication
- Hanya authenticated users bisa akses AI chat
- Reload documents hanya untuk admin

## 📈 Maintenance

### Backup ChromaDB

```bash
cd ai_service
tar -czf chroma_backup_$(date +%Y%m%d).tar.gz chroma_db/
```

### Update Model

```bash
# Pull model baru
ollama pull llama3.2:3b

# Update config di app_chroma.py
OLLAMA_MODEL = "llama3.2:3b"

# Restart service
```

### Clear Cache

```bash
# Hapus ChromaDB
rm -rf ai_service/chroma_db

# Restart service (akan auto-reload documents)
python ai_service/app_chroma.py
```

## 📞 Support

Jika ada masalah:

1. Cek logs di terminal AI service
2. Cek Laravel logs: `Aplikasi/storage/logs/laravel.log`
3. Test API endpoints manual dengan curl
4. Restart semua services

## 🎓 Resources

- [ChromaDB Docs](https://docs.trychroma.com/)
- [Ollama Docs](https://ollama.ai/docs)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Sentence Transformers](https://www.sbert.net/)

---

**Version:** 1.0.0  
**Last Updated:** 2025-01-15  
**Author:** JDIH Development Team
