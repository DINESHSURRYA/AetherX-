import logging
import chromadb
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from chromadb import Documents, EmbeddingFunction, Embeddings
from google import genai
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    force=True,
)
logger = logging.getLogger(__name__)

# ---------- CONFIG ----------
import os
GEMINI_API = os.getenv("GEMINI_API_KEY", "your-gemini-api-key")
client = genai.Client(api_key=GEMINI_API)

def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    
    response = client.models.embed_content(
        model="gemini-embedding-2",
        contents=texts,
    )
    return [e.values for e in response.embeddings]

chroma = chromadb.HttpClient(
    host="my-chroma-db.onrender.com",
    port=443,
    ssl=True
)

collection = chroma.get_or_create_collection(
    name="medical_documents"
)

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Retrieval Microservice")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- API ENDPOINTS ----------
class SearchRequest(BaseModel):
    query: str
    top_k: int = 5

@app.post("/search-medical-documents")
def search_medical_documents(request: SearchRequest):
    try:
        query_embedding = embed_texts([request.query])[0]

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=request.top_k,
            include=["documents", "metadatas", "distances"]
        )
        documents = []

        for doc, meta, distance in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            documents.append({
                "score": round(1 - distance, 4),   # optional similarity score
                "metadata": meta,
                "content": doc,
            })

        return {
            "query": request.query,
            "count": len(documents),
            "results": documents,
        }

    except Exception as e:
        logger.exception("Medical document search failed")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("retrieval_service:app", host="127.0.0.1", port=8002, reload=True, log_config=None)
