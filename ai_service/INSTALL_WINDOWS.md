# 🪟 Instalasi AI Service di Windows

## ⚠️ Masalah ChromaDB di Windows

ChromaDB membutuhkan Microsoft Visual C++ Build Tools yang besar (beberapa GB). Untuk kemudahan, gunakan FAISS sebagai alternatif.

## ✅ Solusi: Gunakan FAISS

FAISS (Facebook AI Similarity Search) lebih mudah di-install di Windows dan performanya sama bagus.

### Langkah Instalasi:

#### 1. Install Dependencies dengan FAISS

```bash
cd ai_service

# Aktifkan virtual environment
venv\Scripts\activate

# Install dengan requirements FAISS
pip install -r requirements_faiss.txt
```

#### 2. Jalankan AI Service dengan FAISS

```bash
python app_faiss.py
```

Output yang diharapkan:
```
Initializing Ollama client...
Loading embedding model...
No existing index found. Loading documents...
✓ Loaded 25 document chunks

🚀 Starting JDIH AI Assistant API on http://0.0.0.0:8001
📚 Documents in index: 25
🤖 Using model: deepseek-coder:6.7b
💾 Vector DB: FAISS
```

#### 3. Test

```bash
# Health check
curl http://localhost:8001/health

# Test query
curl -X POST http://localhost:8001/ask -H "Content-Type: application/json" -d "{\"query\": \"test\"}"
```

## 🔄 Jika Tetap Ingin ChromaDB

### Opsi 1: Install Build Tools (Besar, ~6GB)

1. Download: https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Install dengan pilihan "Desktop development with C++"
3. Restart terminal
4. Install ChromaDB:
   ```bash
   pip install chromadb==0.5.23
   ```
5. Jalankan:
   ```bash
   python app_chroma.py
   ```

### Opsi 2: Gunakan Pre-built Wheel

```bash
# Download pre-built wheel dari:
# https://www.lfd.uci.edu/~gohlke/pythonlibs/#hnswlib

# Install wheel
pip install hnswlib-0.x.x-cpXX-cpXX-win_amd64.whl

# Install ChromaDB
pip install chromadb==0.5.23
```

## 📊 Perbandingan FAISS vs ChromaDB

| Fitur | FAISS | ChromaDB |
|-------|-------|----------|
| **Install di Windows** | ✅ Mudah | ❌ Perlu Build Tools |
| **Kecepatan** | ⚡ Sangat Cepat | ⚡ Cepat |
| **Memory Usage** | 💚 Rendah | 💛 Medium |
| **Fitur** | 🔧 Basic | 🎨 Advanced |
| **Production Ready** | ✅ Ya | ✅ Ya |

## 🎯 Rekomendasi

**Untuk Development di Windows:** Gunakan FAISS (`app_faiss.py`)

**Untuk Production/Linux:** Bisa gunakan ChromaDB (`app_chroma.py`)

Keduanya memiliki API yang sama, jadi Laravel integration tidak perlu diubah!

## 🐛 Troubleshooting

### Error: "No module named 'faiss'"

```bash
pip install faiss-cpu==1.7.4
```

### Error: "numpy version mismatch"

```bash
pip uninstall numpy
pip install numpy==2.2.2
```

### Error: "Ollama not found"

```bash
# Install Ollama dari https://ollama.ai
# Pull model
ollama pull deepseek-coder:6.7b
```

## 📝 File yang Digunakan

- **FAISS Version:** `app_faiss.py` + `requirements_faiss.txt`
- **ChromaDB Version:** `app_chroma.py` + `requirements.txt`

Pilih salah satu sesuai kebutuhan!

---

**Recommended:** FAISS untuk Windows  
**Alternative:** ChromaDB untuk Linux/Mac
