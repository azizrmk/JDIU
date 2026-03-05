import json
import mysql.connector
from sentence_transformers import SentenceTransformer
from document_loader import DocumentLoader

# Membuat instance untuk embedder
print("Loading embedding model...")
embedder = SentenceTransformer('BAAI/bge-m3')

# Koneksi ke database
print("Connecting to database...")
db = mysql.connector.connect(
    host="gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
    port=4000,
    user="2XXhLgJmfeG3miY.root",
    password="e30iivNPS2hnVLSi",
    database="RAG",
    ssl_disabled=False,
    ssl_verify_cert=False,
    ssl_verify_identity=False
)

curr = db.cursor()

# Hapus data lama (opsional - uncomment jika ingin clear database)
# print("Clearing old data...")
# curr.execute("DELETE FROM dokumen")
# db.commit()

# Load dokumen dari folder storage
print("\nLoading documents from storage...")
STORAGE_PATH = "../Aplikasi/storage"
doc_loader = DocumentLoader(STORAGE_PATH)
documents = doc_loader.prepare_documents_for_embedding()

print(f"Found {len(documents)} document chunks to process\n")

# Proses setiap dokumen
success_count = 0
error_count = 0

for index, doc in enumerate(documents):
    text = doc['text']
    source = doc['source']
    metadata = json.dumps(doc['metadata'])
    
    try:
        # Create embedding
        embedding_list = embedder.encode(text).tolist()
        embedding_str = json.dumps(embedding_list)
        
        # Insert ke database
        sql_query = """
            INSERT INTO dokumen (text, embedding, source, metadata) 
            VALUES (%s, %s, %s, %s)
        """
        curr.execute(sql_query, (text, embedding_str, source, metadata))
        
        success_count += 1
        print(f"✓ [{index+1}/{len(documents)}] {source} - chunk {doc['metadata']['chunk']} berhasil")
        
    except Exception as e:
        error_count += 1
        print(f"✗ [{index+1}/{len(documents)}] {source} - Error: {e}")

# Commit dan tutup koneksi
db.commit()
curr.close()
db.close()

print("\n" + "="*60)
print("EMBEDDING SELESAI")
print("="*60)
print(f"Total chunks: {len(documents)}")
print(f"Berhasil: {success_count}")
print(f"Gagal: {error_count}")
print("="*60)
