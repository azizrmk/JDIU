import ollama
from fastapi import FastAPI
from pydantic import BaseModel
import json
from sentence_transformers import SentenceTransformer
from document_loader import DocumentLoader
from typing import List, Dict
import numpy as np

# Configuration - OPTIMIZED FOR SPEED
OLLAMA_HOST = "http://localhost:11434"
OLLAMA_MODEL = "llama3.2:1b"  # Model lebih kecil = lebih cepat (ganti jika ada)
STORAGE_PATH = "../Aplikasi/storage"
MAX_DOCS = 2  # Kurangi dari 3 ke 2 dokumen
MAX_CONTEXT_LENGTH = 800  # Batasi panjang context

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

def search_documents(query: str, k_top: int = MAX_DOCS) -> List[Dict]:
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
            'text': doc['text'][:MAX_CONTEXT_LENGTH],  # Batasi panjang
            'source': doc['source'],
            'metadata': doc['metadata'],
            'similarity': float(similarity)
        })
    
    # Sort by similarity (descending)
    results.sort(key=lambda x: x['similarity'], reverse=True)
    
    return results[:k_top]

def generate_response(query: str) -> Dict:
    """Generate response using retrieved documents - OPTIMIZED"""
    # Search for relevant documents
    relevant_docs = search_documents(query, k_top=MAX_DOCS)
    
    if not relevant_docs:
        return {
            'answer': 'Maaf, tidak ada dokumen referensi yang relevan.',
            'sources': []
        }
    
    # Build context - SIMPLIFIED
    context = "\n\n".join([doc['text'] for doc in relevant_docs])
    
    # Create prompt - SHORTER & SIMPLER
    prompt = f"""Jawab singkat berdasarkan dokumen berikut:

{context}

Pertanyaan: {query}

Jawaban (singkat dan jelas):"""
    
    # Generate response using Ollama
    try:
        response = llm_agent.chat(
            model=OLLAMA_MODEL, 
            messages=[{'role': 'user', 'content': prompt}],
            options={
                'temperature': 0.3,  # Lebih rendah = lebih fokus
                'num_predict': 200,  # Batasi panjang response
                'top_k': 20,
                'top_p': 0.9
            }
        )
        
        answer = response['message']['content']
    except Exception as e:
        answer = f"Error: {str(e)}"
    
    # Prepare sources
    sources = [
        {
            'filename': doc['source'],
            'similarity': doc['similarity']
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
        "mode": "FAST",
        "max_docs": MAX_DOCS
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
