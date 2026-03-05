import os
import json
from pathlib import Path
from typing import List, Dict
import PyPDF2
import docx

class DocumentLoader:
    """Load and process documents from Laravel storage folder"""
    
    def __init__(self, storage_path: str):
        self.storage_path = Path(storage_path)
        # Langsung gunakan path yang diberikan, bukan subfolder
        self.documents_path = self.storage_path
        
        # Create documents folder if not exists
        self.documents_path.mkdir(parents=True, exist_ok=True)
    
    def load_txt_file(self, file_path: Path) -> str:
        """Load text file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error loading {file_path}: {e}")
            return ""
    
    def load_pdf_file(self, file_path: Path) -> str:
        """Load PDF file"""
        try:
            text = ""
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text
        except Exception as e:
            print(f"Error loading PDF {file_path}: {e}")
            return ""
    
    def load_docx_file(self, file_path: Path) -> str:
        """Load DOCX file"""
        try:
            doc = docx.Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text
        except Exception as e:
            print(f"Error loading DOCX {file_path}: {e}")
            return ""
    
    def load_all_documents(self) -> List[Dict[str, str]]:
        """Load all documents from storage folder"""
        documents = []
        
        if not self.documents_path.exists():
            print(f"Documents folder not found: {self.documents_path}")
            return documents
        
        # Supported file extensions
        supported_extensions = {
            '.txt': self.load_txt_file,
            '.pdf': self.load_pdf_file,
            '.docx': self.load_docx_file,
            '.doc': self.load_docx_file,
            '.md': self.load_txt_file,
        }
        
        # Scan all files in documents folder
        for file_path in self.documents_path.rglob('*'):
            if file_path.is_file():
                ext = file_path.suffix.lower()
                
                if ext in supported_extensions:
                    print(f"Loading: {file_path.name}")
                    content = supported_extensions[ext](file_path)
                    
                    if content.strip():
                        documents.append({
                            'filename': file_path.name,
                            'path': str(file_path),
                            'content': content,
                            'extension': ext
                        })
        
        print(f"Loaded {len(documents)} documents")
        return documents
    
    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Split text into chunks with overlap"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk = ' '.join(words[i:i + chunk_size])
            if chunk.strip():
                chunks.append(chunk)
        
        return chunks
    
    def prepare_documents_for_embedding(self) -> List[Dict[str, str]]:
        """Load and chunk all documents"""
        documents = self.load_all_documents()
        chunked_docs = []
        
        for doc in documents:
            chunks = self.chunk_text(doc['content'])
            
            for i, chunk in enumerate(chunks):
                chunked_docs.append({
                    'text': chunk,
                    'source': doc['filename'],
                    'chunk_id': i,
                    'metadata': {
                        'filename': doc['filename'],
                        'path': doc['path'],
                        'chunk': i,
                        'total_chunks': len(chunks)
                    }
                })
        
        return chunked_docs

if __name__ == "__main__":
    # Test the loader
    loader = DocumentLoader("../Aplikasi/storage")
    docs = loader.prepare_documents_for_embedding()
    
    print(f"\nTotal chunks: {len(docs)}")
    if docs:
        print(f"\nFirst chunk example:")
        print(f"Source: {docs[0]['source']}")
        print(f"Text preview: {docs[0]['text'][:200]}...")
