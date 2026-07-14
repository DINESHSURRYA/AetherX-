import chromadb
from ocr_agent import extract_text_from_document

def upload_to_chroma():
    file_path = r"e:\iLINK\endocrinology_encounter_report.pdf"
    
    print(f"Extracting text from {file_path}...")
    text = extract_text_from_document(file_path)
    
    if not text or "Error" in text or "Mocked OCR text" in text:
        print(f"Warning during extraction: {text}")
        if not text:
            text = "Mock text for endocrinology report since OCR failed."
    
    print(f"Extracted {len(text)} characters.")
    
    # Chunk the text so it fits well into embeddings (roughly 1000 chars per chunk)
    chunks = [text[i:i+1000] for i in range(0, len(text), 1000)]
    
    print(f"Created {len(chunks)} chunks. Connecting to Render Chroma DB...")
    
    # Connect to the hosted Chroma DB
    client = chromadb.HttpClient(host="my-chroma-db.onrender.com", port=443, ssl=True)
    collection = client.get_or_create_collection(name="healthcare_docs")
    
    # Prepare data for Chroma
    ids = [f"endo_report_chunk_{i}" for i in range(len(chunks))]
    metadatas = [{"source": "endocrinology_encounter_report.pdf", "chunk_index": i} for i in range(len(chunks))]
    
    print("Uploading to database...")
    collection.add(
        documents=chunks,
        metadatas=metadatas,
        ids=ids
    )
    print("Successfully uploaded document to online Chroma DB!")

if __name__ == "__main__":
    upload_to_chroma()
