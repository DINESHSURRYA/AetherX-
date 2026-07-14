import os
import uuid

# Mock variables to prevent crashes if DB isn't installed
chroma_client = None
collection = None
text_splitter = None

try:
    import chromadb
    from chromadb.utils import embedding_functions
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    
    DB_DIR = os.path.join(os.path.dirname(__file__), "chroma_db")
    chroma_client = chromadb.PersistentClient(path=DB_DIR)
    
    sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    
    COLLECTION_NAME = "healthcare_docs"
    collection = chroma_client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=sentence_transformer_ef
    )
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ".", " ", ""]
    )
except ImportError:
    print("Warning: ChromaDB or LangChain not installed. Vector DB will be mocked.")


def index_document(extracted_data: dict) -> str:
    """
    Chunks the extracted medical text, prepares metadata, and upserts to ChromaDB.
    Returns the document context ID.
    """
    # Create a unique context ID for this document
    context_id = str(uuid.uuid4())
    
    if collection is None or text_splitter is None:
        print("Vector DB mocked. Skipping actual DB indexing.")
        return context_id
        
    # Extract parts from the extracted_data payload
    # For a real pipeline, the OCR text should also be passed in. We'll use the extraction dict directly if text is missing.
    extraction_text = str(extracted_data.get("data", {}))
    classification_dict = extracted_data.get("classification", {})
    domain_dict = extracted_data.get("domain", {})
    
    classification_str = classification_dict.get("classification", "Unknown")
    domain_str = domain_dict.get("domain", "Unknown")
    
    # Chunk the text
    chunks = text_splitter.split_text(extraction_text)
    
    if not chunks:
        # If no chunks were created, just insert a placeholder chunk
        chunks = [extraction_text]
        
    # Prepare IDs, Metadata, and Documents for ChromaDB
    ids = [f"{context_id}_chunk_{i}" for i in range(len(chunks))]
    
    # Metadata helps filter during retrieval (e.g. only search 'Cardiology' docs)
    metadatas = [
        {
            "context_id": context_id,
            "classification": classification_str,
            "domain": domain_str,
            "chunk_index": i
        }
        for i in range(len(chunks))
    ]
    
    # Add to ChromaDB collection
    collection.add(
        documents=chunks,
        metadatas=metadatas,
        ids=ids
    )
    
    return context_id

def search_documents(query: str, n_results: int = 3) -> list:
    """
    Searches the vector database for the most relevant chunks based on a query.
    """
    if collection is None:
        return ["Mocked context chunk: The patient has hypertension and was prescribed Lisinopril 10mg."]
        
    results = collection.query(
        query_texts=[query],
        n_results=n_results
    )
    
    # Return the list of matched documents
    if results and "documents" in results and len(results["documents"]) > 0:
        return results["documents"][0]
    
    return []
