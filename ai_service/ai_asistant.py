import mysql.connector
import json
import ollama
from sentence_transformers import SentenceTransformer

OLLAMA_HOST = "http://localhost:11434"
OLLAMA_MODEL = "deepseek-coder:6.7b"

llm_agent = ollama.Client(host=OLLAMA_HOST)
embedder = SentenceTransformer('BAAI/bge-m3')

db = mysql.connector.connect(
  host = "gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
  port = 4000,
  user = "2XXhLgJmfeG3miY.root",
  password = "e30iivNPS2hnVLSi",
  database = "RAG",
  ssl_disabled = False,
  ssl_verify_cert = False,
  ssl_verify_identity = False
)

def search_dokumen(database,query,k_top=5):
    results = []
    query_embedding_list = embedder.encode(query).tolist()
    query_embedding_str = json.dumps(query_embedding_list)

    curr = database.cursor()
    
    sql_query = f"""
    SELECT text, source, metadata, vec_cosine_distance(embedding,%s) AS distance
    FROM dokumen
    ORDER BY distance ASC
    LIMIT {k_top}
    """

    curr.execute(sql_query,(query_embedding_str,))
    search_results = curr.fetchall()
    database.commit()
    curr.close()

    for row in search_results:
        text, source, metadata, distance = row
        results.append({
            'text': text,
            'source': source if source else 'Unknown',
            'metadata': metadata,
            'distance': float(distance)
        })
    return results

def response_query(database,query):
    retrieved_doc = search_dokumen(database,query)

    # Build context with sources
    context_parts = []
    sources = []
    
    for doc in retrieved_doc:
        context_parts.append(f"[Sumber: {doc['source']}]\n{doc['text']}")
        sources.append({
            'filename': doc['source'],
            'distance': doc['distance']
        })
    
    context = "\n\n".join(context_parts)
    
    prompt = f"""Berdasarkan dokumen referensi berikut, jawab pertanyaan dengan akurat.

DOKUMEN REFERENSI:
{context}

PERTANYAAN: {query}

INSTRUKSI:
- Jawab berdasarkan informasi dari dokumen referensi
- Jika informasi tidak ada di dokumen, katakan dengan jelas
- Berikan jawaban yang lengkap dan mudah dipahami

JAWABAN:"""
    
    response = llm_agent.chat(model=OLLAMA_MODEL, messages=[
        {
            'role': 'user',
            'content': prompt
        }
    ])

    return {
        'answer': response['message']['content'],
        'sources': sources
    }

if __name__ == "__main__":
    print("Assistan Ai Dimulai")
    while True:
        query_text = input("Prompt: ")

        if query_text.lower() in ['exit','quit','q']:
            print("Closing Assistan Ai.....")
            break
        response = response_query(database=db,query=query_text)
        print("Ai: ",response)

print("Assistan Ai Selesai...")
