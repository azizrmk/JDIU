import ollama
from fastapi import FastAPI
from pydantic import BaseModel
import json
from sentence_transformers import SentenceTransformer
from document_loader import DocumentLoader
from typing import List, Dict
import numpy as np

# Configuration
OLLAMA_HOST = "http://localhost:11434"
OLLAMA_MODEL = "deepseek-coder:6.7b"
STORAGE_PATH = "../Aplikasi/storage"

# Initialize
app = FastAPI()
print("Initializing Ollama client...")
llm_agent = ollama.Client(host=OLLAMA_HOST)

print("Loading embedding model...")
embedder = SentenceTransformer('BAAI/bge-m3')

# Load documents from storage
print("Loading documents from storage...")
doc_loader = DocumentLoader(STORAGE_PATH)
documents = doc_loader.prepare_documents_for_embedding()

# Create embeddings for all documents
print("Creating embeddings...")
document_embeddings = []
for doc in documents:
    embedding = embedder.encode(doc['text'])
    document_embeddings.append({
        'text': doc['text'],
        'source': doc['source'],
        'metadata': doc['metadata'],
        'embedding': embedding
    })

print(f"✓ Loaded {len(document_embeddings)} document chunks")

class QueryRequest(BaseModel):
    query: str

def search_documents(query: str, k_top: int = 3) -> List[Dict]:
    """Search for relevant documents using cosine similarity"""
    if not document_embeddings:
        return []
    
    # Encode query
    query_embedding = embedder.encode(query)
    
    # Calculate cosine similarity
    results = []
    for doc in document_embeddings:
        # Cosine similarity
        similarity = np.dot(query_embedding, doc['embedding']) / (
            np.linalg.norm(query_embedding) * np.linalg.norm(doc['embedding'])
        )
        
        results.append({
            'text': doc['text'],
            'source': doc['source'],
            'metadata': doc['metadata'],
            'similarity': float(similarity)
        })
    
    # Sort by similarity (descending)
    results.sort(key=lambda x: x['similarity'], reverse=True)
    
    return results[:k_top]

def generate_response(query: str) -> Dict:
    """Generate response using retrieved documents"""
    # Search for relevant documents
    relevant_docs = search_documents(query, k_top=3)
    
    if not relevant_docs:
        return {
            'answer': 'Maaf, saya tidak menemukan dokumen referensi yang relevan. Silakan tambahkan dokumen ke folder Laravel/storage/app/public/documents',
            'sources': []
        }
    
    # Build context from retrieved documents
    context_parts = []
    for doc in relevant_docs:
        context_parts.append(f"[Sumber: {doc['source']}]\n{doc['text']}")
    
    context = "\n\n".join(context_parts)
    
    # Create prompt
    prompt = f"""Berdasarkan dokumen referensi berikut, jawab pertanyaan dengan akurat dan informatif.

DOKUMEN REFERENSI:
{context}

PERTANYAAN: {query}

INSTRUKSI:
- Jawab berdasarkan informasi dari dokumen referensi
- Jika informasi tidak ada di dokumen, katakan dengan jelas
- Sebutkan sumber dokumen yang digunakan jika relevan
- Berikan jawaban yang lengkap dan mudah dipahami
- Gunakan bahasa Indonesia yang baik

JAWABAN:"""
    
    # Generate response using Ollama
    try:
        response = llm_agent.chat(model=OLLAMA_MODEL, messages=[
            {
                'role': 'user',
                'content': prompt
            }
        ])
        
        answer = response['message']['content']
    except Exception as e:
        answer = f"Error generating response: {str(e)}"
    
    # Prepare sources
    sources = [
        {
            'filename': doc['source'],
            'similarity': doc['similarity'],
            'preview': doc['text'][:200] + '...'
        }
        for doc in relevant_docs
    ]
    
    return {
        'answer': answer,
        'sources': sources
    }

@app.post("/ask")
def ask_ai(data: QueryRequest):
    """Main endpoint for asking questions"""
    try:
        result = generate_response(data.query)
        return result
    except Exception as e:
        return {
            'answer': f"Error: {str(e)}",
            'sources': []
        }

@app.get("/health")
def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "documents_loaded": len(document_embeddings),
        "model": OLLAMA_MODEL,
        "storage_path": STORAGE_PATH
    }

@app.get("/documents")
def list_documents():
    """List all loaded documents"""
    doc_list = {}
    for doc in document_embeddings:
        source = doc['source']
        if source not in doc_list:
            doc_list[source] = 0
        doc_list[source] += 1
    
    return {
        "total_chunks": len(document_embeddings),
        "documents": doc_list
    }

@app.post("/reload")
def reload_documents():
    """Reload documents from storage"""
    global documents, document_embeddings
    
    try:
        print("Reloading documents...")
        documents = doc_loader.prepare_documents_for_embedding()
        
        document_embeddings = []
        for doc in documents:
            embedding = embedder.encode(doc['text'])
            document_embeddings.append({
                'text': doc['text'],
                'source': doc['source'],
                'metadata': doc['metadata'],
                'embedding': embedding
            })
        
        return {
            "status": "success",
            "documents_loaded": len(document_embeddings)
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
