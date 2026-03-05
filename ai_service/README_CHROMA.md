# AI Service dengan ChromaDB untuk JDIH

## 📋 Deskripsi

AI Service ini mengintegrasikan sistem RAG (Retrieval-Augmented Generation) dengan ChromaDB sebagai vector database untuk aplikasi JDIH (Jaringan Dokumentasi dan Informasi Hukum).

## 🚀 Fitur

- ✅ **ChromaDB** - Vector database yang cepat dan efisien
- ✅ **Ollama Integration** - LLM lokal untuk generasi jawaban
- ✅ **Sentence Transformers** - Embedding model BAAI/bge-m3
- ✅ **FastAPI** - REST API yang cepat dan modern
- ✅ **Document Loader** - Support PDF, DOCX, TXT
- ✅ **Chunking Strategy** - Optimal document splitting
- ✅ **Laravel Integration** - Seamless integration dengan aplikasi JDIH

## 📦 Instalasi

### 1. Install Dependencies

```bash
cd ai_service
pip install -r requirements.txt
```

### 2. Install Ollama

Download dan install Ollama dari: https://ollama.ai

```bash
# Pull model yang dibutuhkan
ollama pull deepseek-coder:6.7b
```

### 3. Konfigurasi

Edit file `app_chroma.py` jika perlu mengubah konfigurasi:

```python
OLLAMA_HOST = "http://localhost:11434"
OLLAMA_MODEL = "deepseek-coder:6.7b"
STORAGE_PATH = "../Aplikasi/storage/app/public/dokumen"
CHROMA_PATH = "./chroma_db"
```

## 🎯 Cara Menjalankan

### 1. Jalankan AI Service

```bash
cd ai_service
python app_chroma.py
```

Service akan berjalan di: `http://localhost:8001`

### 2. Konfigurasi Laravel

Tambahkan ke file `.env`:

```env
AI_SERVICE_URL=http://localhost:8001
AI_SERVICE_ENABLED=true
```

### 3. Akses AI Chat

Buka browser dan akses: `http://localhost:8000/ai/chat`

## 📚 API Endpoints

### 1. Ask AI (POST /ask)

Tanyakan pertanyaan ke AI dengan context dari dokumen.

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

Cek status AI service.

**Response:**
```json
{
  "status": "healthy",
  "documents_count": 150,
  "model": "deepseek-coder:6.7b",
  "collection": "jdih_documents",
  "vector_db": "ChromaDB"
}
```

### 4. Reload Documents (POST /reload)

Reload semua dokumen dari storage ke ChromaDB.

**Response:**
```json
{
  "status": "success",
  "documents_loaded": 150,
  "collection_name": "jdih_documents"
}
```

### 5. List Documents (GET /documents)

Lihat daftar dokumen yang sudah di-load.

**Response:**
```json
{
  "total_chunks": 150,
  "sample_sources": {
    "SK_Rektor_2024.pdf": 25,
    "Pedoman_Akademik.pdf": 30
  },
  "collection_name": "jdih_documents"
}
```

### 6. Clear Documents (DELETE /documents)

Hapus semua dokumen dari collection.

## 🔧 Integrasi dengan Laravel

### Controller

File: `Aplikasi/app/Http/Controllers/AiChatController.php`

Menyediakan endpoint untuk:
- Ask AI questions
- Search documents
- Health check
- Reload documents
- List documents

### Routes

File: `Aplikasi/routes/web.php`

```php
Route::prefix('ai')->name('ai.')->group(function () {
    Route::get('/chat', [AiChatController::class, 'index'])->name('chat');
    Route::post('/ask', [AiChatController::class, 'ask'])->name('ask');
    Route::post('/search', [AiChatController::class, 'search'])->name('search');
    Route::get('/health', [AiChatController::class, 'health'])->name('health');
    Route::post('/reload', [AiChatController::class, 'reload'])->name('reload');
    Route::get('/documents', [AiChatController::class, 'documents'])->name('documents');
});
```

### View

File: `Aplikasi/resources/views/ai/chat.blade.php`

Interface chat yang user-friendly dengan fitur:
- Real-time chat
- Typing indicator
- Source display
- Health check button
- Reload documents button

## 📊 Perbandingan dengan TiDB

| Fitur | ChromaDB | TiDB (Sebelumnya) |
|-------|----------|-------------------|
| Setup | Lokal, mudah | Cloud, kompleks |
| Biaya | Gratis | Berbayar |
| Kecepatan | Sangat cepat | Tergantung network |
| Skalabilitas | Medium | Tinggi |
| Maintenance | Minimal | Perlu monitoring |
| Offline | ✅ Bisa | ❌ Tidak bisa |

## 🎨 Cara Kerja

1. **Document Loading**
   - Dokumen dari `storage/app/public/dokumen` di-load
   - Di-split menjadi chunks (500 kata dengan overlap 50)
   - Setiap chunk di-embed menggunakan BAAI/bge-m3

2. **Storage**
   - Embeddings disimpan di ChromaDB
   - Metadata (filename, chunk info) disimpan bersama
   - Persistent storage di folder `chroma_db`

3. **Query Processing**
   - User query di-embed dengan model yang sama
   - ChromaDB mencari dokumen paling relevan (cosine similarity)
   - Top-k dokumen diambil sebagai context

4. **Answer Generation**
   - Context + query dikirim ke Ollama
   - LLM generate jawaban berdasarkan context
   - Jawaban + sources dikembalikan ke user

## 🔍 Tips Penggunaan

### Pertanyaan yang Baik

✅ **DO:**
- "Apa itu Surat Keputusan Rektor?"
- "Bagaimana prosedur pengajuan cuti akademik?"
- "Jelaskan tentang peraturan akademik"

❌ **DON'T:**
- "Halo" (terlalu pendek)
- "Berapa 2+2?" (tidak relevan dengan dokumen)
- Pertanyaan di luar konteks dokumen JDIH

### Optimasi Performance

1. **Jumlah Dokumen (k_top)**
   - Default: 5 dokumen
   - Lebih banyak = lebih akurat tapi lebih lambat
   - Lebih sedikit = lebih cepat tapi mungkin kurang lengkap

2. **Model Selection**
   - `deepseek-coder:6.7b` - Balance antara speed & quality
   - `llama3.2:1b` - Lebih cepat, kurang akurat
   - `llama3.2:3b` - Balance yang baik
   - `llama3:8b` - Lebih akurat, lebih lambat

3. **Chunking Strategy**
   - Chunk size: 500 kata (optimal untuk most cases)
   - Overlap: 50 kata (maintain context continuity)
   - Adjust di `document_loader.py` jika perlu

## 🐛 Troubleshooting

### AI Service tidak bisa diakses

```bash
# Cek apakah service berjalan
curl http://localhost:8001/health

# Restart service
python app_chroma.py
```

### Ollama error

```bash
# Cek Ollama status
ollama list

# Pull model lagi jika perlu
ollama pull deepseek-coder:6.7b
```

### Dokumen tidak ter-load

```bash
# Cek path storage
ls ../Aplikasi/storage/app/public/dokumen

# Reload manual via API
curl -X POST http://localhost:8001/reload
```

### ChromaDB error

```bash
# Hapus database dan reload
rm -rf chroma_db
python app_chroma.py
```

## 📈 Monitoring

### Check Health

```bash
curl http://localhost:8001/health
```

### Check Documents

```bash
curl http://localhost:8001/documents
```

### Test Query

```bash
curl -X POST http://localhost:8001/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "test query"}'
```

## 🔐 Security Notes

- AI service berjalan di localhost (tidak exposed ke internet)
- Laravel handle authentication & authorization
- Hanya authenticated users yang bisa akses AI chat
- Reload documents hanya untuk users dengan permission

## 📝 Maintenance

### Backup ChromaDB

```bash
# Backup folder chroma_db
tar -czf chroma_db_backup.tar.gz chroma_db/
```

### Update Documents

1. Upload dokumen baru ke Laravel
2. Klik tombol "Reload" di AI chat interface
3. Atau call API: `POST /ai/reload`

### Update Model

```bash
# Pull model baru
ollama pull llama3.2:3b

# Update di app_chroma.py
OLLAMA_MODEL = "llama3.2:3b"

# Restart service
python app_chroma.py
```

## 🎓 Resources

- [ChromaDB Documentation](https://docs.trychroma.com/)
- [Ollama Documentation](https://ollama.ai/docs)
- [Sentence Transformers](https://www.sbert.net/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

## 📞 Support

Jika ada masalah atau pertanyaan, silakan buat issue atau hubungi tim development.

---

**Version:** 1.0.0  
**Last Updated:** 2025-01-15  
**Author:** JDIH Development Team
