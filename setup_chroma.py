import chromadb

# 1. Replace this with your actual Render URL (don't include https:// here)
RENDER_URL = "https://my-chroma-db.onrender.com" 

client = chromadb.HttpClient(host=RENDER_URL, port=443, ssl=True)

# 2. This creates the collection (or gets it if it already exists)
collection = client.get_or_create_collection(name="healthcare_docs")

# 3. Print the UUID!
print(f"YOUR COLLECTION ID IS: {collection.id}")
