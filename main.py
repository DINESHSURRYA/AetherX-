import os
from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Dict, Any

# Import the individual agents built by the teams
import ocr_agent
import classifier_agent
import vector_db
import orchestrator
from llm_client import call_llm

app = FastAPI(
    title="Intelligent Document Classification API",
    description="API for the Intelligent Document Classification system using specialized AI Agents",
    version="2.0.0"
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/files", StaticFiles(directory=UPLOAD_DIR), name="files")

# Models for Request/Response
class OCRRequest(BaseModel):
    document_path: str

class ClassificationRequest(BaseModel):
    text: str

class ExtractionRequest(BaseModel):
    text: str

class IndexRequest(BaseModel):
    extracted_data: Dict[str, Any]

class RAGRequest(BaseModel):
    question: str

# 1. Upload Document
@app.post("/upload")
async def upload_document(request: Request, file: UploadFile = File(...)):
    # Save the file to disk in the uploads directory
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())
    
    base_url = str(request.base_url).rstrip("/")
    download_url = f"{base_url}/files/{file.filename}"
    return {"message": "File uploaded successfully", "file_path": file_path, "download_url": download_url}

# 1b. Upload Page UI
@app.get("/upload_page", response_class=HTMLResponse)
async def upload_page():
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Document Upload for iGentic</title>
        <style>
            body { font-family: sans-serif; padding: 2rem; background: #f8fafc; color: #0f172a; }
            .container { max-width: 600px; margin: 0 auto; background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1); }
            h1 { font-size: 1.5rem; margin-bottom: 1rem; }
            .upload-form { display: flex; flex-direction: column; gap: 1rem; }
            input[type="file"] { padding: 0.5rem; border: 1px solid #ccc; border-radius: 4px; }
            button { background: #3b82f6; color: white; border: none; padding: 0.5rem 1rem; border-radius: 4px; cursor: pointer; }
            button:hover { background: #2563eb; }
            #result { margin-top: 1rem; padding: 1rem; border: 1px solid #22c55e; background: #dcfce7; border-radius: 4px; display: none; }
            #link { font-weight: bold; color: #15803d; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Upload Document for iGentic</h1>
            <p>Upload a file here to get a direct public URL that you can provide to the iGentic agent.</p>
            <form class="upload-form" id="uploadForm">
                <input type="file" id="fileInput" name="file" required>
                <button type="submit">Upload & Get URL</button>
            </form>
            <div id="result">
                <p>File uploaded successfully! Provide this link to the agent:</p>
                <a id="link" href="" target="_blank"></a>
            </div>
        </div>
        <script>
            document.getElementById('uploadForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const fileInput = document.getElementById('fileInput');
                const formData = new FormData();
                formData.append('file', fileInput.files[0]);
                
                const response = await fetch('/upload', { method: 'POST', body: formData });
                const data = await response.json();
                
                if(data.download_url) {
                    const resultDiv = document.getElementById('result');
                    const link = document.getElementById('link');
                    link.href = data.download_url;
                    link.textContent = data.download_url;
                    resultDiv.style.display = 'block';
                } else {
                    alert('Upload failed.');
                }
            });
        </script>
    </body>
    </html>
    """
    return html_content

# 2. OCR (Team 1)
@app.post("/ocr")
async def ocr(request: OCRRequest):
    extracted_text = ocr_agent.extract_text_from_document(request.document_path)
    return {"extracted_text": extracted_text}

# 3. Document Classification (Team 2)
@app.post("/classify")
async def classify(request: ClassificationRequest):
    classification = classifier_agent.classify_document(request.text)
    return {"classification_result": classification}

# 4. Medical Extraction (Team 2)
@app.post("/extract")
async def extract_info(request: ExtractionRequest):
    extracted_data = classifier_agent.extract_medical_info(request.text)
    return {"extracted_info": extracted_data}

# 5. Vector Database Indexing (Team 3)
@app.post("/index")
async def index_vector_db(request: IndexRequest):
    try:
        context_id = vector_db.index_document(request.extracted_data)
        return {"message": "Data indexed in Vector DB successfully", "context_id": context_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Indexing failed: {e}")

# 6. RAG-based Question Answering (Team 4)
@app.post("/rag")
async def rag_qa(request: RAGRequest):
    relevant_chunks = vector_db.search_documents(request.question)
    context_str = "\n".join(relevant_chunks) if relevant_chunks else "No relevant context found."
    
    system_prompt = "You are a medical assistant answering questions based on the provided document context."
    answer = call_llm(system_prompt, f"Context:\n{context_str}\n\nQuestion: {request.question}")
    return {"answer": answer, "retrieved_context": relevant_chunks}

# 7. Orchestrator Endpoint (Team 4)
@app.post("/orchestrate")
async def orchestrate_pipeline(request: Request, file: UploadFile = File(...)):
    """Runs the entire pipeline end-to-end using LangGraph Orchestrator"""
    try:
        # Step 1: Upload (outside of graph to handle bytes)
        upload_res = await upload_document(request, file)
        file_path = upload_res["file_path"]
        
        # Step 2: Trigger the LangGraph Orchestrator
        final_state = orchestrator.run_pipeline(file_path)
        
        return {
            "status": "success",
            "pipeline_results": final_state,
            "download_url": upload_res.get("download_url")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
