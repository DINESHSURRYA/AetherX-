import chromadb
import sys

RENDER_URL = "my-chroma-db.onrender.com"

try:
    print(f"Connecting to {RENDER_URL}...")
    client = chromadb.HttpClient(host=RENDER_URL, port=443, ssl=True)
    
    # List collections
    collections = client.list_collections()
    print(f"Collections: {collections}")
    
    for coll in collections:
        print(f"\n--- Collection: {coll.name} ---")
        collection = client.get_collection(name=coll.name)
        count = collection.count()
        print(f"Document count: {count}")
        
        if count > 0:
            print("First 5 documents:")
            # Get first 5
            docs = collection.peek(limit=5)
            for i, doc in enumerate(docs['documents']):
                print(f"  [{i+1}] {doc[:200]}...")
except Exception as e:
    print(f"Error connecting to Chroma DB: {e}")
    sys.exit(1)
