const { getChromaClient } = require('../services/chromadb');
const { getLLMResponse, getNVIDIAEmbeddings } = require('../services/nvidia');

async function generateEmbeddings(texts) {
    // Max batch size is usually around 50-100 for NVIDIA, but we'll send it all 
    // and let the API handle it or fail. If it fails, we can add batching later.
    return await getNVIDIAEmbeddings(texts);
}

async function classifyDocument(text) {
    // We use the LLM to classify the text into one of the requested categories
    const prompt = `Classify the following text into exactly one of these categories: 
Resume, Research Paper, Invoice, Academic, Legal, Medical, Financial, Government, Technical Documentation, Notes, Books, General Documents.
Respond ONLY with the category name. Do not add any extra text or punctuation.

Text (first 1000 chars):
${text.substring(0, 1000)}`;

    try {
        const response = await getLLMResponse([{ role: "user", content: prompt }]);
        const category = response.choices[0].message.content.trim().replace(/[^a-zA-Z\s]/g, '');
        return category;
    } catch (e) {
        console.error("Classification failed, defaulting to General Documents", e);
        return "General Documents";
    }
}

function sanitizeCollectionName(name) {
    return `collection_${name.toLowerCase().replace(/[^a-z0-9]/g, '_')}`;
}

async function processDocument(filename, chunks) {
    const chroma = getChromaClient();
    
    // 1. Classify
    const category = await classifyDocument(chunks[0] || "");
    const collectionName = sanitizeCollectionName(category);

    try {
        // 2. Get or create collection
        const collection = await chroma.getOrCreateCollection({ name: collectionName });

        // 3. Generate embeddings
        const embeddings = await generateEmbeddings(chunks);

        // 4. Store in ChromaDB
        const ids = chunks.map((_, i) => `${filename}_chunk_${i}`);
        const metadatas = chunks.map((_, i) => ({
            filename: filename,
            category: category,
            chunk_index: i,
            upload_timestamp: new Date().toISOString()
        }));

        await collection.add({
            ids: ids,
            embeddings: embeddings,
            metadatas: metadatas,
            documents: chunks
        });
    } catch (e) {
        console.warn("Could not save to ChromaDB. Ensure ChromaDB is running locally.", e.message);
    }

    return {
        category,
        collectionName,
        chunksSaved: chunks.length
    };
}

async function retrieveRelevantChunks(query, collectionName = null, topK = 3) {
    const chroma = getChromaClient();
    
    let collectionsToSearch = [];
    let allResults = [];
    try {
        if (collectionName) {
            collectionsToSearch = [collectionName];
        } else {
            const allColls = await chroma.listCollections();
            collectionsToSearch = allColls.map(c => c.name);
        }

        const queryEmbedding = (await generateEmbeddings([query]))[0];
        
        for (const collName of collectionsToSearch) {
            try {
                const collection = await chroma.getCollection({ name: collName });
                const results = await collection.query({
                    queryEmbeddings: [queryEmbedding],
                    nResults: topK
                });
                
                if (results.documents[0] && results.documents[0].length > 0) {
                    for (let i = 0; i < results.documents[0].length; i++) {
                        allResults.push({
                            document: results.documents[0][i],
                            metadata: results.metadatas[0][i],
                            distance: results.distances[0][i]
                        });
                    }
                }
            } catch (e) {
                console.error(`Error querying collection ${collName}:`, e.message);
            }
        }
    } catch (e) {
        console.warn("Could not query ChromaDB (Ensure it is running):", e.message);
    }

    allResults.sort((a, b) => a.distance - b.distance);
    return allResults.slice(0, topK);
}

async function getDatabaseStatus() {
    try {
        const chroma = getChromaClient();
        const collections = await chroma.listCollections();
        if (!collections || collections.length === 0) {
            return "The database is currently empty. No documents have been uploaded.";
        }
        
        let statusString = "The database currently contains the following document collections:\\n";
        for (const c of collections) {
            try {
                const collection = await chroma.getCollection({ name: c.name });
                const count = await collection.count();
                statusString += `- ${c.name} (${count} retrieved text chunks)\\n`;
            } catch (err) {
                statusString += `- ${c.name}\\n`;
            }
        }
        return statusString;
    } catch (e) {
        return "The database is currently offline or unreachable.";
    }
}

module.exports = {
    processDocument,
    retrieveRelevantChunks,
    getDatabaseStatus
};
