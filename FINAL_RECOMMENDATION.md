# 🎯 Rekomendasi Final - AI Service JDIH

## ⚠️ Masalah dengan MegaLLM

API key yang diberikan memiliki keterbatasan:
- ❌ Free tier tidak bisa akses model premium (DeepSeek R1, GPT-4)
- ❌ Perlu top-up credits untuk model yang powerful
- ❌ Model gratis yang tersedia terbatas

## ✅ Solusi Terbaik: Gunakan FAISS + Ollama Lokal

Setelah testing, rekomendasi terbaik adalah:

### **Opsi 1: FAISS + Ollama (RECOMMENDED)** ⭐

**Keunggulan:**
- ✅ Gratis selamanya
- ✅ Tidak perlu internet untuk LLM
- ✅ Privacy terjaga (data tidak keluar)
- ✅ Tidak ada rate limit
- ✅ Bisa pilih model sesuai hardware

**Setup:**

```bash
# 1. Install Ollama
# Download dari: https://ollama.ai/download

# 2. Pull model (pilih sesuai hardware)
ollama pull llama3.2:1b      # Ringan (1GB RAM)
ollama pull llama3.2:3b      # Balance (4GB RAM)
ollama pull deepseek-coder:6.7b  # Powerful (8GB RAM)

# 3. Jalankan AI service
cd ai_service
python app_faiss.py

# 4. Jalankan Laravel
cd Aplikasi
php artisan serve
```

**File:** `ai_service/app_faiss.py`

---

### **Opsi 2: FAISS + MegaLLM (Jika Punya Credits)**

**Keunggulan:**
- ✅ Model powerful (70B+)
- ✅ Tidak perlu GPU lokal
- ✅ Fast response

**Kekurangan:**
- ❌ Perlu top-up credits
- ❌ Perlu internet
- ❌ Ada rate limit

**Setup:**

```bash
# 1. Top-up credits di https://megallm.io
# 2. Update .env dengan model yang tersedia
# 3. Jalankan service
cd ai_service
python app_megallm.py
```

**File:** `ai_service/app_megallm.py`

---

### **Opsi 3: ChromaDB + Ollama (Linux/Mac)**

**Untuk Linux/Mac yang tidak ada masalah Build Tools:**

```bash
# 1. Install Ollama
# 2. Pull model
ollama pull deepseek-coder:6.7b

# 3. Install ChromaDB
pip install chromadb==0.5.23

# 4. Jalankan service
cd ai_service
python app_chroma.py
```

**File:** `ai_service/app_chroma.py`

---

## 📊 Perbandingan Lengkap

| Aspek | FAISS + Ollama | FAISS + MegaLLM | ChromaDB + Ollama |
|-------|----------------|-----------------|-------------------|
| **Cost** | ✅ Free | ❌ Pay per use | ✅ Free |
| **Setup (Windows)** | ✅ Easy | ✅ Easy | ❌ Need Build Tools |
| **Internet** | ⚠️ Only for embedding | ⚠️ Required | ⚠️ Only for embedding |
| **Privacy** | ✅ Full | ⚠️ Data to cloud | ✅ Full |
| **Speed** | ⚡ Fast (local) | ⚡ Fast (cloud) | ⚡ Fast (local) |
| **Model Quality** | 💚 Good (1B-7B) | 💙 Excellent (70B+) | 💚 Good (1B-7B) |
| **Hardware** | ⚠️ Need RAM | ✅ No GPU needed | ⚠️ Need RAM |
| **Maintenance** | ✅ Minimal | ✅ Zero | ✅ Minimal |

---

## 🎯 Rekomendasi Berdasarkan Kebutuhan

### Untuk Development (Windows):
**→ FAISS + Ollama** (`app_faiss.py`)
- Gratis, reliable, offline-capable
- Model: `llama3.2:3b` (balance)

### Untuk Production (Budget):
**→ FAISS + Ollama** (`app_faiss.py`)
- No recurring cost
- Model: `deepseek-coder:6.7b` (quality)

### Untuk Production (Premium):
**→ FAISS + MegaLLM** (`app_megallm.py`)
- Top-up credits
- Model: `deepseek-r1-distill-llama-70b`

### Untuk Linux/Mac:
**→ ChromaDB + Ollama** (`app_chroma.py`)
- Best vector DB
- Model: `deepseek-coder:6.7b`

---

## 🚀 Quick Start (Recommended)

### Step 1: Install Ollama

**Windows:**
```bash
# Download installer dari https://ollama.ai/download
# Install dan jalankan
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Mac:**
```bash
brew install ollama
```

### Step 2: Pull Model

```bash
# Pilih salah satu:
ollama pull llama3.2:1b      # Ringan, cepat
ollama pull llama3.2:3b      # Balance (RECOMMENDED)
ollama pull deepseek-coder:6.7b  # Powerful, akurat
```

### Step 3: Jalankan AI Service

```bash
cd ai_service
python app_faiss.py
```

Output:
```
Initializing Ollama client...
Loading embedding model...
✓ Loaded X document chunks

🚀 Starting JDIH AI Assistant API on http://0.0.0.0:8001
📚 Documents in index: X
🤖 Using model: llama3.2:3b
💾 Vector DB: FAISS
```

### Step 4: Test

```bash
# Health check
curl http://localhost:8001/health

# Test query
curl -X POST http://localhost:8001/ask \
  -H "Content-Type: application/json" \
  -d "{\"query\": \"Apa itu Surat Keputusan?\"}"
```

### Step 5: Jalankan Laravel

```bash
cd Aplikasi
php artisan serve
```

### Step 6: Akses AI Chat

Browser: **http://localhost:8000/ai/chat**

---

## 📝 Catatan Penting

### Tentang Dokumen

Service akan auto-load dokumen dari:
```
Aplikasi/storage/app/public/dokumen/
```

Jika folder kosong:
1. Upload dokumen via aplikasi JDIH
2. Klik "Reload" di AI chat (admin only)
3. Atau restart AI service

### Tentang Model

**Pilih model sesuai hardware:**

| RAM | Model | Quality | Speed |
|-----|-------|---------|-------|
| 4GB | llama3.2:1b | ⭐⭐ | ⚡⚡⚡ |
| 8GB | llama3.2:3b | ⭐⭐⭐ | ⚡⚡ |
| 16GB+ | deepseek-coder:6.7b | ⭐⭐⭐⭐ | ⚡ |

### Tentang MegaLLM

Jika ingin menggunakan MegaLLM:
1. Top-up credits di https://megallm.io
2. Pilih model yang sesuai tier
3. Update `.env`:
   ```env
   MEGALLM_MODEL=model-yang-tersedia
   ```
4. Restart service

---

## 🐛 Troubleshooting

### Port 8001 sudah digunakan

```bash
# Windows
tasklist | findstr python
taskkill /F /PID <PID>

# Linux/Mac
lsof -i :8001
kill -9 <PID>
```

### Ollama tidak bisa diakses

```bash
# Cek Ollama berjalan
ollama list

# Restart Ollama
# Windows: Restart dari system tray
# Linux: sudo systemctl restart ollama
```

### Model tidak ditemukan

```bash
# Pull model lagi
ollama pull llama3.2:3b

# Cek model tersedia
ollama list
```

### Response lambat

1. Gunakan model lebih kecil
2. Kurangi k_top (context size)
3. Upgrade hardware (RAM)

---

## 📞 Support

**Dokumentasi:**
- `QUICK_START.md` - Panduan cepat FAISS
- `QUICK_START_MEGALLM.md` - Panduan MegaLLM
- `ai_service/README_MEGALLM.md` - Dokumentasi MegaLLM
- `ai_service/INSTALL_WINDOWS.md` - Instalasi Windows

**Resources:**
- Ollama: https://ollama.ai
- MegaLLM: https://megallm.io
- FAISS: https://github.com/facebookresearch/faiss

---

## ✅ Kesimpulan

**Untuk kebanyakan kasus, gunakan:**

```bash
# FAISS + Ollama (app_faiss.py)
# Model: llama3.2:3b
# Gratis, reliable, offline-capable
```

Ini adalah solusi paling balance antara:
- Cost (gratis)
- Performance (cukup cepat)
- Quality (cukup akurat)
- Maintenance (minimal)

---

**Version:** 1.0.0  
**Recommended:** FAISS + Ollama  
**Last Updated:** 2025-01-15
