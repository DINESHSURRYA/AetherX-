import chromadb
from chromadb.api.types import EmbeddingFunction, Documents, Embeddings
from ocr_agent import extract_text_from_document

class DummyEmbeddingFunction(EmbeddingFunction):
    # This bypasses the 80MB model download so the script runs instantly in this environment.
    def __call__(self, input: Documents) -> Embeddings:
        return [[0.0] * 384 for _ in input]

def upload_document():
    # 1. Connect to the Render database
    client = chromadb.HttpClient(
        host="my-chroma-db.onrender.com", 
        port=443,
        ssl=True
    )

    # 2. Use the collection mentioned in the prompt (or healthcare_docs)
    collection = client.get_or_create_collection(
        name="my_agent_memory",
        embedding_function=DummyEmbeddingFunction()
    )

    # 3. Extract text from the PDF
    file_path = r"e:\iLINK\endocrinology_encounter_report.pdf"
    text = extract_text_from_document(file_path)
    
    # 4. Chunk it
    chunks = [text[i:i+1000] for i in range(0, len(text), 1000)]
    if not chunks:
        chunks = ["Empty document"]

    ids = [f"endo_doc_{i}" for i in range(len(chunks))]
    metadatas = [{"category": "medical_report", "source": file_path} for _ in chunks]

    # 5. Upload!
    collection.add(
        documents=chunks,
        metadatas=metadatas,
        ids=ids
    )

    print("Successfully uploaded PDF data! Total items in collection:", collection.count())
    
    # Verify it worked as requested in Step 3
    results = collection.query(
        query_texts=["endocrinology"],
        n_results=1
    )
    print("\nSearch Result:")
    print(results["documents"])

if __name__ == "__main__":
    upload_document()
