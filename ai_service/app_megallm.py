import os
from dotenv import load_dotenv
from openai import OpenAI
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import faiss
import numpy as np
import pickle
from sentence_transformers import SentenceTransformer
from document_loader import DocumentLoader
from typing import List, Dict, Optional

# Load environment variables
load_dotenv()

# Configuration
MEGALLM_BASE_URL = os.getenv("MEGALLM_BASE_URL", "https://ai.megallm.io/v1")
MEGALLM_API_KEY = os.getenv("MEGALLM_API_KEY", "sk-mega-3ffa701fd709f9331ad5d276e5a91b04dc3fcd8c33dd4c3d177a2872bb0ba1dd")
MEGALLM_MODEL = os.getenv("MEGALLM_MODEL", "deepseek-r1-distill-llama-70b")
STORAGE_PATH = os.getenv("STORAGE_PATH", "../Aplikasi/storage/app/public/dokumen")
FAISS_INDEX_PATH = "./faiss_index.bin"
FAISS_METADATA_PATH = "./faiss_metadata.pkl"

# Initialize FastAPI
app = FastAPI(title="JDIH AI Assistant API with MegaLLM")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
print("Initializing MegaLLM client...")
llm_client = OpenAI(
    base_url=MEGALLM_BASE_URL,
    api_key=MEGALLM_API_KEY
)

print("Loading embedding model...")
embedder = SentenceTransformer('BAAI/bge-m3')

# Global variables for FAISS
faiss_index = None
documents_metadata = []

class QueryRequest(BaseModel):
    query: str
    k_top: Optional[int] = 5

class QueryResponse(BaseModel):
    answer: str
    sources: List[Dict]
    context_used: int

def load_faiss_index():
    """Load FAISS index and metadata from disk"""
    global faiss_index, documents_metadata
    
    if os.path.exists(FAISS_INDEX_PATH) and os.path.exists(FAISS_METADATA_PATH):
        print("Loading existing FAISS index...")
        faiss_index = faiss.read_index(FAISS_INDEX_PATH)
        with open(FAISS_METADATA_PATH, 'rb') as f:
            documents_metadata = pickle.load(f)
        print(f"✓ Loaded {len(documents_metadata)} documents")
        return True
    return False

def save_faiss_index():
    """Save FAISS index and metadata to disk"""
    if faiss_index is not None:
        faiss.write_index(faiss_index, FAISS_INDEX_PATH)
        with open(FAISS_METADATA_PATH, 'wb') as f:
            pickle.dump(documents_metadata, f)
        print(f"✓ Saved FAISS index with {len(documents_metadata)} documents")

def create_faiss_index(embeddings: np.ndarray):
    """Create FAISS index from embeddings"""
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)
    return index

def search_documents(query: str, k_top: int = 5) -> List[Dict]:
    """Search for relevant documents using FAISS"""
    global faiss_index, documents_metadata
    
    if faiss_index is None or len(documents_metadata) == 0:
        return []
    
    try:
        # Encode query
        query_embedding = embedder.encode([query])
        
        # Search in FAISS
        distances, indices = faiss_index.search(query_embedding, k_top)
        
        # Format results
        documents = []
        for i, idx in enumerate(indices[0]):
            if idx < len(documents_metadata):
                doc = documents_metadata[idx]
                documents.append({
                    'text': doc['text'],
                    'source': doc['source'],
                    'metadata': doc['metadata'],
                    'distance': float(distances[0][i])
                })
        
        return documents
    except Exception as e:
        print(f"Error searching documents: {e}")
        return []

def generate_response(query: str, k_top: int = 5) -> Dict:
    """Generate response using retrieved documents and MegaLLM"""
    # Search for relevant documents
    relevant_docs = search_documents(query, k_top=k_top)
    
    if not relevant_docs:
        return {
            'answer': 'Maaf, tidak ada dokumen referensi yang relevan ditemukan.',
            'sources': [],
            'context_used': 0
        }
    
    # Build context with sources
    context_parts = []
    sources = []
    
    for doc in relevant_docs:
        context_parts.append(f"[Sumber: {doc['source']}]\n{doc['text']}")
        sources.append({
            'filename': doc['source'],
            'distance': doc['distance'],
            'metadata': doc['metadata']
        })
    
    context = "\n\n".join(context_parts)
    
    # Create prompt
    prompt = f"""Berdasarkan dokumen referensi berikut, jawab pertanyaan dengan akurat.

DOKUMEN REFERENSI:
{context}

PERTANYAAN: {query}

INSTRUKSI:
- Jawab berdasarkan informasi dari dokumen referensi
- Jika informasi tidak ada di dokumen, katakan dengan jelas
- Berikan jawaban yang lengkap dan mudah dipahami
- Gunakan bahasa Indonesia yang baik dan benar

JAWABAN:"""
    
    # Generate response using MegaLLM
    try:
        response = llm_client.chat.completions.create(
            model=MEGALLM_MODEL,
            messages=[
                {"role": "system", "content": "Anda adalah asisten AI yang membantu menjawab pertanyaan tentang dokumen JDIH (Jaringan Dokumentasi dan Informasi Hukum). Jawab dengan bahasa Indonesia yang baik dan benar."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        answer = response.choices[0].message.content
    except Exception as e:
        print(f"Error generating response: {e}")
        answer = f"Maaf, terjadi kesalahan saat menghasilkan jawaban: {str(e)}"
    
    return {
        'answer': answer,
        'sources': sources,
        'context_used': len(relevant_docs)
    }

@app.post("/ask", response_model=QueryResponse)
def ask_ai(data: QueryRequest):
    """Main endpoint for asking questions"""
    try:
        result = generate_response(data.query, k_top=data.k_top)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health():
    """Health check endpoint"""
    try:
        doc_count = len(documents_metadata)
        return {
            "status": "healthy",
            "documents_count": doc_count,
            "model": MEGALLM_MODEL,
            "provider": "MegaLLM",
            "vector_db": "FAISS"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

@app.get("/documents")
def list_documents():
    """List all documents in index"""
    try:
        sources = {}
        for doc in documents_metadata:
            source = doc.get('source', 'Unknown')
            sources[source] = sources.get(source, 0) + 1
        
        return {
            "total_chunks": len(documents_metadata),
            "sources": sources
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/reload")
def reload_documents():
    """Reload documents from storage"""
    global faiss_index, documents_metadata
    
    try:
        print("Reloading documents from storage...")
        
        # Load documents
        doc_loader = DocumentLoader(STORAGE_PATH)
        documents = doc_loader.prepare_documents_for_embedding()
        
        if not documents:
            return {
                "status": "warning",
                "message": "No documents found in storage",
                "documents_loaded": 0
            }
        
        # Create embeddings
        print(f"Creating embeddings for {len(documents)} chunks...")
        embeddings_list = []
        documents_metadata = []
        
        for i, doc in enumerate(documents):
            embedding = embedder.encode(doc['text'])
            embeddings_list.append(embedding)
            documents_metadata.append({
                'text': doc['text'],
                'source': doc['source'],
                'metadata': doc['metadata']
            })
            
            if (i + 1) % 10 == 0:
                print(f"Processed {i + 1}/{len(documents)} chunks")
        
        # Create FAISS index
        print("Creating FAISS index...")
        embeddings_array = np.array(embeddings_list).astype('float32')
        faiss_index = create_faiss_index(embeddings_array)
        
        # Save to disk
        save_faiss_index()
        
        print(f"✓ Successfully loaded {len(documents)} document chunks")
        
        return {
            "status": "success",
            "documents_loaded": len(documents)
        }
    except Exception as e:
        print(f"Error reloading documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/documents")
def clear_documents():
    """Clear all documents from index"""
    global faiss_index, documents_metadata
    
    try:
        faiss_index = None
        documents_metadata = []
        
        # Delete files
        if os.path.exists(FAISS_INDEX_PATH):
            os.remove(FAISS_INDEX_PATH)
        if os.path.exists(FAISS_METADATA_PATH):
            os.remove(FAISS_METADATA_PATH)
        
        return {
            "status": "success",
            "message": "All documents cleared"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search")
def search_only(data: QueryRequest):
    """Search documents without generating answer"""
    try:
        results = search_documents(data.query, k_top=data.k_top)
        return {
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/test")
def test_llm():
    """Test MegaLLM connection"""
    try:
        response = llm_client.chat.completions.create(
            model=MEGALLM_MODEL,
            messages=[{"role": "user", "content": "Hello, world!"}],
            max_tokens=50
        )
        return {
            "status": "success",
            "response": response.choices[0].message.content,
            "model": MEGALLM_MODEL
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

if __name__ == "__main__":
    import uvicorn
    
    # Test MegaLLM connection
    print("\n" + "="*60)
    print("Testing MegaLLM connection...")
    try:
        test_response = llm_client.chat.completions.create(
            model=MEGALLM_MODEL,
            messages=[{"role": "user", "content": "Test"}],
            max_tokens=10
        )
        print("✓ MegaLLM connection successful!")
    except Exception as e:
        print(f"✗ MegaLLM connection failed: {e}")
        print("Please check your API key and internet connection")
    print("="*60 + "\n")
    
    # Load existing index or create new one
    if not load_faiss_index():
        print("\n" + "="*60)
        print("No existing index found. Loading documents...")
        print("="*60)
        try:
            doc_loader = DocumentLoader(STORAGE_PATH)
            documents = doc_loader.prepare_documents_for_embedding()
            
            if documents:
                embeddings_list = []
                documents_metadata = []
                
                for i, doc in enumerate(documents):
                    embedding = embedder.encode(doc['text'])
                    embeddings_list.append(embedding)
                    documents_metadata.append({
                        'text': doc['text'],
                        'source': doc['source'],
                        'metadata': doc['metadata']
                    })
                
                embeddings_array = np.array(embeddings_list).astype('float32')
                faiss_index = create_faiss_index(embeddings_array)
                save_faiss_index()
                
                print(f"✓ Loaded {len(documents)} document chunks")
            else:
                print("⚠ No documents found in storage")
        except Exception as e:
            print(f"✗ Error loading documents: {e}")
        
        print("="*60 + "\n")
    
    print(f"\n🚀 Starting JDIH AI Assistant API on http://0.0.0.0:8001")
    print(f"📚 Documents in index: {len(documents_metadata)}")
    print(f"🤖 Using model: {MEGALLM_MODEL}")
    print(f"🌐 Provider: MegaLLM")
    print(f"💾 Vector DB: FAISS\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8001)
