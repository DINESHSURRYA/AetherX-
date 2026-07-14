const { ChromaClient } = require('chromadb');

let chromaClient = null;

async function initChroma() {
    chromaClient = new ChromaClient();
    try {
        await chromaClient.listCollections();
    } catch (error) {
        console.warn("WARNING: Could not connect to ChromaDB server. Please ensure you have run `chroma run --path ./chroma_db` or via Docker. The server will start, but Document functionalities will fail until ChromaDB is running.");
    }
    return chromaClient;
}

function getChromaClient() {
    if (!chromaClient) {
        throw new Error("ChromaDB client is not initialized.");
    }
    return chromaClient;
}

module.exports = {
    initChroma,
    getChromaClient
};
