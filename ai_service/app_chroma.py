import ollama
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from document_loader import DocumentLoader
from typing import List, Dict, Optional
import os

# Configuration
OLLAMA_HOST = "http://localhost:11434"
OLLAMA_MODEL = "deepseek-coder:6.7b"
STORAGE_PATH = "../Aplikasi/storage/app/public/dokumen"
CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "jdih_documents"

# Initialize FastAPI
app = FastAPI(title="JDIH AI Assistant API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
print("Initializing Ollama client...")
llm_agent = ollama.Client(host=OLLAMA_HOST)

print("Loading embedding model...")
embedder = SentenceTransformer('BAAI/bge-m3')

print("Initializing ChromaDB...")
chroma_client = chromadb.PersistentClient(
    path=CHROMA_PATH,
    settings=Settings(anonymized_telemetry=False)
)

# Get or create collection
try:
    collection = chroma_client.get_collection(name=COLLECTION_NAME)
    print(f"✓ Loaded existing collection: {COLLECTION_NAME}")
except:
    collection = chroma_client.create_collection(
        name=COLLECTION_NAME,
        metadata={"description": "JDIH Document Collection"}
    )
    print(f"✓ Created new collection: {COLLECTION_NAME}")

class QueryRequest(BaseModel):
    query: str
    k_top: Optional[int] = 5

class DocumentUploadRequest(BaseModel):
    filename: str
    content: str
    metadata: Optional[Dict] = None

class QueryResponse(BaseModel):
    answer: str
    sources: List[Dict]
    context_used: int

def search_documents(query: str, k_top: int = 5) -> List[Dict]:
    """Search for relevant documents using ChromaDB"""
    try:
        # Encode query
        query_embedding = embedder.encode(query).tolist()
        
        # Search in ChromaDB
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=k_top,
            include=['documents', 'metadatas', 'distances']
        )
        
        # Format results
        documents = []
        if results['documents'] and len(results['documents']) > 0:
            for i in range(len(results['documents'][0])):
                documents.append({
                    'text': results['documents'][0][i],
                    'source': results['metadatas'][0][i].get('source', 'Unknown'),
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i]
                })
        
        return documents
    except Exception as e:
        print(f"Error searching documents: {e}")
        return []

def generate_response(query: str, k_top: int = 5) -> Dict:
    """Generate response using retrieved documents"""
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
    
    # Generate response using Ollama
    try:
        response = llm_agent.chat(
            model=OLLAMA_MODEL,
            messages=[{'role': 'user', 'content': prompt}],
            options={
                'temperature': 0.7,
                'num_predict': 500,
            }
        )
        
        answer = response['message']['content']
    except Exception as e:
        answer = f"Error generating response: {str(e)}"
    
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
        doc_count = collection.count()
        return {
            "status": "healthy",
            "documents_count": doc_count,
            "model": OLLAMA_MODEL,
            "collection": COLLECTION_NAME,
            "vector_db": "ChromaDB"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

@app.get("/documents")
def list_documents():
    """List all documents in collection"""
    try:
        doc_count = collection.count()
        
        # Get sample documents
        sample = collection.get(limit=10, include=['metadatas'])
        
        sources = {}
        if sample['metadatas']:
            for meta in sample['metadatas']:
                source = meta.get('source', 'Unknown')
                sources[source] = sources.get(source, 0) + 1
        
        return {
            "total_chunks": doc_count,
            "sample_sources": sources,
            "collection_name": COLLECTION_NAME
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/reload")
def reload_documents():
    """Reload documents from storage"""
    try:
        print("Reloading documents from storage...")
        
        # Clear existing collection
        chroma_client.delete_collection(name=COLLECTION_NAME)
        new_collection = chroma_client.create_collection(
            name=COLLECTION_NAME,
            metadata={"description": "JDIH Document Collection"}
        )
        
        # Load documents
        doc_loader = DocumentLoader(STORAGE_PATH)
        documents = doc_loader.prepare_documents_for_embedding()
        
        if not documents:
            return {
                "status": "warning",
                "message": "No documents found in storage",
                "documents_loaded": 0
            }
        
        # Prepare data for ChromaDB
        ids = []
        embeddings = []
        metadatas = []
        documents_text = []
        
        print(f"Processing {len(documents)} document chunks...")
        for i, doc in enumerate(documents):
            # Create embedding
            embedding = embedder.encode(doc['text']).tolist()
            
            ids.append(f"doc_{i}")
            embeddings.append(embedding)
            documents_text.append(doc['text'])
            metadatas.append({
                'source': doc['source'],
                'chunk': doc['metadata']['chunk'],
                'total_chunks': doc['metadata']['total_chunks']
            })
            
            if (i + 1) % 10 == 0:
                print(f"Processed {i + 1}/{len(documents)} chunks")
        
        # Add to ChromaDB
        print("Adding documents to ChromaDB...")
        new_collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents_text,
            metadatas=metadatas
        )
        
        # Update global collection
        global collection
        collection = new_collection
        
        print(f"✓ Successfully loaded {len(documents)} document chunks")
        
        return {
            "status": "success",
            "documents_loaded": len(documents),
            "collection_name": COLLECTION_NAME
        }
    except Exception as e:
        print(f"Error reloading documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/documents")
def clear_documents():
    """Clear all documents from collection"""
    try:
        global collection
        chroma_client.delete_collection(name=COLLECTION_NAME)
        collection = chroma_client.create_collection(
            name=COLLECTION_NAME,
            metadata={"description": "JDIH Document Collection"}
        )
        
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

if __name__ == "__main__":
    import uvicorn
    
    # Auto-load documents on startup if collection is empty
    if collection.count() == 0:
        print("\n" + "="*60)
        print("Collection is empty. Loading documents...")
        print("="*60)
        try:
            doc_loader = DocumentLoader(STORAGE_PATH)
            documents = doc_loader.prepare_documents_for_embedding()
            
            if documents:
                ids = []
                embeddings = []
                metadatas = []
                documents_text = []
                
                for i, doc in enumerate(documents):
                    embedding = embedder.encode(doc['text']).tolist()
                    ids.append(f"doc_{i}")
                    embeddings.append(embedding)
                    documents_text.append(doc['text'])
                    metadatas.append({
                        'source': doc['source'],
                        'chunk': doc['metadata']['chunk'],
                        'total_chunks': doc['metadata']['total_chunks']
                    })
                
                collection.add(
                    ids=ids,
                    embeddings=embeddings,
                    documents=documents_text,
                    metadatas=metadatas
                )
                
                print(f"✓ Loaded {len(documents)} document chunks")
            else:
                print("⚠ No documents found in storage")
        except Exception as e:
            print(f"✗ Error loading documents: {e}")
        
        print("="*60 + "\n")
    
    print(f"\n🚀 Starting JDIH AI Assistant API on http://0.0.0.0:8001")
    print(f"📚 Documents in collection: {collection.count()}")
    print(f"🤖 Using model: {OLLAMA_MODEL}")
    print(f"💾 Vector DB: ChromaDB at {CHROMA_PATH}\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8001)
