import os
import io
import json
import uuid
import logging
import requests
import fitz  # pymupdf
import pytesseract
import ollama
import chromadb
from urllib.parse import urlparse, parse_qs
from PIL import Image
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from langchain_text_splitters import RecursiveCharacterTextSplitter
from chromadb import Documents, EmbeddingFunction, Embeddings

import httpx
import asyncio
import hashlib
import base64
from docx import Document
from openpyxl import load_workbook

import sys
from dotenv import load_dotenv

load_dotenv()

# force=True ensures this takes effect even after uvicorn has already
# configured the root logger (basicConfig is normally a no-op if called twice).
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    force=True,
)
logger = logging.getLogger(__name__)

# ---------- CONFIG ----------
DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

from google import genai
import json
import re
import time

GEMINI_API = os.getenv("GEMINI_API_KEY", "your-gemini-api-key")
client = genai.Client(api_key=GEMINI_API)

NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "your-nvidia-api-key")
NVIDIA_INVOKE_URL = "https://integrate.api.nvidia.com/v1/chat/completions"

def call_nvidia_api(prompt: str, img: Image.Image = None) -> str:
    headers = {
        "Authorization": f"Bearer {NVIDIA_API_KEY}",
        "Accept": "application/json"
    }
    if img:
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
        content = [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_str}"}}
        ]
    else:
        content = prompt

    payload = {
        "model": "minimaxai/minimax-m3",
        "messages": [{"role": "user", "content": content}],
        "max_tokens": 8192,
        "temperature": 1.00,
        "top_p": 0.95,
        "stream": False
    }
    response = requests.post(NVIDIA_INVOKE_URL, json=payload, headers=headers, timeout=60)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]

def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    
    response = client.models.embed_content(
        model="gemini-embedding-2",
        contents=texts,
    )
    # The new SDK handles batches and returns a list of embeddings
    return [e.values for e in response.embeddings]

# Connect to your Render hosted Chroma DB
# Note: For local testing, use the external URL (my-chroma-db.onrender.com, port=443, ssl=True)
# For deployment inside Render, switch to the internal service name:
# host="srv-d96bqrkvikkc73bk5q20", port=8000, ssl=False
chroma = chromadb.HttpClient(
    host="my-chroma-db.onrender.com",
    port=443,
    ssl=True
)

collection = chroma.get_or_create_collection(
    name="medical_documents"
)

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- BACKGROUND JOBS TRACKER ----------
job_statuses = {}

class DownloadRequest(BaseModel):
    url: str

class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    message: str
    result: dict | None = None

# ---------- DOCUMENT EXTRACTION (Multi-format + Multimodal) ----------
def extract_content(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    extracted_text = []

    try:
        if ext == ".pdf":
            doc = fitz.open(file_path)
            for page in doc:
                text = page.get_text().strip()
                if len(text) > 50:
                    extracted_text.append(text)
                else:
                    # Complex page, use Gemini Multimodal OCR
                    pix = page.get_pixmap(dpi=300)
                    img = Image.open(io.BytesIO(pix.tobytes("png")))
                    try:
                        logger.info("Trying NVIDIA API for PDF page OCR...")
                        text_resp = call_nvidia_api("Extract all text and tables from this document page exactly as they appear.", img)
                        extracted_text.append(text_resp)
                    except Exception as nvidia_e:
                        logger.warning(f"NVIDIA API failed for PDF page: {nvidia_e}, falling back to Gemini")
                        try:
                            resp = client.models.generate_content(
                                model="gemini-2.0-flash",
                                contents=["Extract all text and tables from this document page exactly as they appear.", img]
                            )
                            extracted_text.append(resp.text)
                        except Exception as e:
                            logger.warning(f"Gemini OCR failed for PDF page, falling back to Tesseract: {e}")
                            extracted_text.append(pytesseract.image_to_string(img))
                        logger.warning(f"Gemini OCR failed for PDF page, falling back to Tesseract: {e}")
                        extracted_text.append(pytesseract.image_to_string(img))
            doc.close()
            
        elif ext in [".docx", ".doc"]:
            doc = Document(file_path)
            for para in doc.paragraphs:
                if para.text.strip():
                    extracted_text.append(para.text.strip())
                    
        elif ext in [".xlsx", ".xls"]:
            wb = load_workbook(filename=file_path, data_only=True)
            for sheet in wb.worksheets:
                for row in sheet.iter_rows(values_only=True):
                    row_text = " | ".join([str(cell) for cell in row if cell is not None])
                    if row_text:
                        extracted_text.append(row_text)
                        
        elif ext in [".png", ".jpg", ".jpeg"]:
            img = Image.open(file_path)
            try:
                logger.info("Trying NVIDIA API for Image OCR...")
                text_resp = call_nvidia_api("Extract all text from this image.", img)
                extracted_text.append(text_resp)
            except Exception as nvidia_e:
                logger.warning(f"NVIDIA API failed for Image OCR: {nvidia_e}, falling back to Gemini")
                try:
                    resp = client.models.generate_content(
                        model="gemini-2.0-flash",
                        contents=["Extract all text from this image.", img]
                    )
                    extracted_text.append(resp.text)
                except Exception as e:
                    logger.warning(f"Gemini OCR failed for Image, falling back to Tesseract: {e}")
                    extracted_text.append(pytesseract.image_to_string(img))
        else:
            # Fallback for unknown text files
            with open(file_path, "r", encoding="utf-8") as f:
                extracted_text.append(f.read())
                
    except Exception as e:
        logger.error(f"Error extracting content from {file_path}: {e}")
        raise RuntimeError(f"Could not extract content: {e}")

    return "\n\n".join(extracted_text)


# ---------- METADATA EXTRACTION (LLM) ----------

def extract_metadata(document_text: str) -> dict:
    prompt = f"""
Extract metadata from the medical document.

Return ONLY valid JSON.

Schema:
{{
    "title": "",
    "document_type": "",
    "specialty": "",
    "disease": [],
    "keywords": [],
    "summary": ""
}}

Document:
{document_text[:12000]}
"""

    last_error = None

    for attempt in range(3):
        try:
            try:
                logger.info("Calling NVIDIA API attempt=%d", attempt + 1)
                content = call_nvidia_api(prompt)
                logger.info("NVIDIA response: %s", content)
            except Exception as nvidia_e:
                logger.warning("NVIDIA attempt=%d failed: %s, falling back to Gemini", attempt + 1, nvidia_e)
                logger.info("Calling Gemini attempt=%d", attempt + 1)
                response = client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents=prompt,
                )
                content = response.text.strip()
                logger.info("Gemini response: %s", content)

            try:
                metadata = json.loads(content)
            except json.JSONDecodeError:
                clean = re.sub(r"```(?:json)?|```", "", content).strip()
                metadata = json.loads(clean)

            # Chroma accepts only primitive metadata values
            for k, v in metadata.items():
                if isinstance(v, list):
                    metadata[k] = ", ".join(map(str, v))

            return metadata

        except Exception as e:
            last_error = e
            logger.warning("Gemini attempt=%d failed: %s", attempt + 1, e)
            time.sleep(15) # Increased sleep to handle 429 rate limits better

    raise RuntimeError("Failed to extract metadata.") from last_error


# ---------- CHUNK + STORE IN CHROMA ----------
def store_document(document_text: str, file_name: str, metadata: dict) -> tuple[str, int]:
    document_id = str(uuid.uuid4())

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150
    )

    chunks = splitter.split_text(document_text)
    embeddings = embed_texts(chunks)

    ids = [f"{document_id}_{i}" for i in range(len(chunks))]

    metadatas = [
        {
            "document_id": document_id,
            "chunk_number": i,
            "file_name": file_name,
            **metadata,
        }
        for i in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    return document_id, len(chunks)

async def process_document_job(job_id: str, url: str):
    try:
        job_statuses[job_id] = {"status": "downloading", "message": "Downloading document..."}
        logger.info("Job %s started for url: %s", job_id, url)

        # Determine download URL
        if "docs.google.com/document" in url:
            doc_id = url.split("/d/")[1].split("/")[0]
            download_url = f"https://docs.google.com/document/d/{doc_id}/export?format=pdf"
        elif "drive.google.com/file/d/" in url:
            file_id = url.split("/d/")[1].split("/")[0]
            download_url = f"https://drive.google.com/uc?export=download&id={file_id}"
        elif "drive.google.com/open" in url and "id=" in url:
            file_id = parse_qs(urlparse(url).query)["id"][0]
            download_url = f"https://drive.google.com/uc?export=download&id={file_id}"
        elif "drive.google.com/uc" in url:
            download_url = url
        else:
            download_url = url

        logger.info("Downloading from: %s", download_url)

        # Async Download
        async with httpx.AsyncClient(timeout=60.0) as http_client:
            response = await http_client.get(download_url, follow_redirects=True)
            response.raise_for_status()
            content = response.content
            
        content_type = response.headers.get("Content-Type", "").lower()
        if "text/html" in content_type:
            raise ValueError("Unable to download the Google Drive file. Ensure it is a direct download link.")

        # Deduplication (Hashing)
        file_hash = hashlib.md5(content).hexdigest()
        job_statuses[job_id] = {"status": "checking_db", "message": "Checking for duplicates..."}
        
        existing = collection.get(where={"file_hash": file_hash}, limit=1)
        if existing and existing["ids"]:
            doc_id = existing["metadatas"][0]["document_id"]
            job_statuses[job_id] = {
                "status": "completed", 
                "message": "Document already exists in database.",
                "result": {"document_id": doc_id, "file_hash": file_hash, "cached": True}
            }
            logger.info("Job %s completed: Document already exists (id=%s)", job_id, doc_id)
            return

        # Generate filename
        filename = os.path.basename(urlparse(download_url).path)
        if not filename or "." not in filename:
            filename = f"{uuid.uuid4()}.pdf"

        file_path = os.path.join(DOWNLOAD_DIR, filename)

        with open(file_path, "wb") as f:
            f.write(content)

        logger.info("Saved file to %s", file_path)

        job_statuses[job_id] = {"status": "extracting_text", "message": "Extracting text and tables..."}
        # Run CPU-bound extraction in a thread
        extracted_text = await asyncio.to_thread(extract_content, file_path)
        
        job_statuses[job_id] = {"status": "extracting_metadata", "message": "Extracting medical metadata..."}
        metadata = await asyncio.to_thread(extract_metadata, extracted_text)
        metadata["file_hash"] = file_hash

        job_statuses[job_id] = {"status": "storing", "message": "Storing chunks in vector database..."}
        document_id, chunk_count = await asyncio.to_thread(store_document, extracted_text, filename, metadata)

        job_statuses[job_id] = {
            "status": "completed",
            "message": "Processing complete.",
            "result": {
                "document_id": document_id,
                "chunks_stored": chunk_count,
                "metadata": metadata,
                "cached": False
            }
        }
        logger.info("Job %s completed successfully", job_id)

    except Exception as e:
        logger.exception("Job %s failed: %s", job_id, e)
        job_statuses[job_id] = {"status": "failed", "message": str(e)}

# ---------- MAIN ENDPOINT ----------
@app.post("/download-document")
async def download_document(request: DownloadRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())
    job_statuses[job_id] = {"status": "pending", "message": "Job queued."}
    
    background_tasks.add_task(process_document_job, job_id, request.url)
    
    return {
        "job_id": job_id, 
        "status": "pending", 
        "message": "Document processing started in the background."
    }

@app.get("/job-status/{job_id}", response_model=JobStatusResponse)
def get_job_status(job_id: str):
    if job_id not in job_statuses:
        raise HTTPException(status_code=404, detail="Job not found")
    
    status_data = job_statuses[job_id]
    return JobStatusResponse(
        job_id=job_id,
        status=status_data.get("status", "unknown"),
        message=status_data.get("message", ""),
        result=status_data.get("result")
    )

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
    uvicorn.run("mentor_main:app", host="127.0.0.1", port=8000, reload=True, log_config=None)