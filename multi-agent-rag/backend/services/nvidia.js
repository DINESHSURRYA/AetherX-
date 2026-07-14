const axios = require('axios');
const dotenv = require('dotenv');
dotenv.config();

const INVOKE_URL = "https://integrate.api.nvidia.com/v1/chat/completions";
const NVIDIA_API_KEY = process.env.NVIDIA_API_KEY;
// Using meta/llama-3.1-70b-instruct as the standard orchestrator and RAG model
const MODEL_NAME = "meta/llama-3.1-70b-instruct"; 

async function getLLMResponse(messages, stream = false) {
    const headers = {
        "Authorization": `Bearer ${NVIDIA_API_KEY}`,
        "Accept": stream ? "text/event-stream" : "application/json"
    };

    const payload = {
        model: MODEL_NAME,
        messages: messages,
        max_tokens: 4096,
        temperature: 0.1, // low temperature for RAG
        top_p: 0.9,
        stream: stream
    };

    try {
        const response = await axios.post(INVOKE_URL, payload, { 
            headers: headers, 
            responseType: stream ? 'stream' : 'json' 
        });
        return response.data;
    } catch (error) {
        console.error("Error calling NVIDIA LLM API:", error.response?.data || error.message);
        throw error;
    }
}

async function getNVIDIAEmbeddings(texts) {
    const EMBED_URL = "https://integrate.api.nvidia.com/v1/embeddings";
    const headers = {
        "Authorization": `Bearer ${NVIDIA_API_KEY}`,
        "Accept": "application/json"
    };
    
    // The API accepts an array of strings
    const payload = {
        input: texts,
        model: "nvidia/nv-embedqa-e5-v5",
        input_type: "passage",
        encoding_format: "float",
        truncate: "NONE"
    };

    try {
        const response = await axios.post(EMBED_URL, payload, { headers });
        // response.data.data is an array of objects with `.embedding`
        return response.data.data.map(item => item.embedding);
    } catch (error) {
        console.error("Error calling NVIDIA Embeddings API:", error.response?.data || error.message);
        throw error;
    }
}

module.exports = {
    getLLMResponse,
    getNVIDIAEmbeddings,
    MODEL_NAME
};
