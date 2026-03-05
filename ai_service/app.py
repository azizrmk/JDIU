import ollama
from fastapi import FastAPI
from pydantic import BaseModel
import os
# from pget_response import response_query # Asumsikan fungsi dipindah ke modul
import mysql.connector
import json
from sentence_transformers import SentenceTransformer
# ... (copy setup database dan model dari ai_asistant.py Anda)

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
    SELECT text , vec_cosine_distance(embedding,%s) AS distance
    FROM dokumen
    ORDER BY distance ASC
    LIMIT {k_top}
    """

    curr.execute(sql_query,(query_embedding_str,))
    search_results = curr.fetchall()
    database.commit()
    curr.close()

    for row in search_results:
        text,distance = row
        results.append({
            'text':text,
            'distance':float(distance)
        })
    return results

def response_query(database,query):
    retrieved_doc = search_dokumen(database,query)

    context = "\n".join(doc['text']for doc in retrieved_doc)
    prompt = f"Answer The following question based on the provided context {context} \n\nquestion:{query}"
    response = llm_agent.chat(model=OLLAMA_MODEL, messages=[
        {
            'role' : 'user',
            'content': prompt
        }
    ])

    return response['message']['content']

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


app = FastAPI()

class QueryRequest(BaseModel):
    query: str

@app.post("/ask")
def ask_ai(data: QueryRequest):
    try:
        result = response_query(database=db, query=data.query)
        return result
    except Exception as e:
        return {
            "answer": f"Error: {str(e)}",
            "sources": []
        }

@app.get("/health")
def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)