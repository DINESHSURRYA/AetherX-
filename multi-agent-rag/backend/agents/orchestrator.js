const { getLLMResponse, MODEL_NAME } = require('../services/nvidia');
const { retrieveRelevantChunks, getDatabaseStatus } = require('./classifier');

const SYSTEM_PROMPT = `You are the Orchestrator Agent of a multi-agent AI system.
Your job is to answer user queries thoughtfully.
You will be provided with retrieved context from documents if relevant, as well as the current status of the database.
If the context contains the answer, use it and cite it implicitly.
If the user asks about what documents or information you have, use the Database Status to tell them what collections/documents are currently indexed.
If the context does not contain the answer, and it is a question about the documents, clearly state that the requested information is not available in the indexed documents instead of hallucinating.
If it is a general conversational question, you can answer it normally.`;

// In-memory conversation history store
const conversationHistory = {};

async function handleUserQuery(sessionId, query) {
    if (!conversationHistory[sessionId]) {
        conversationHistory[sessionId] = [
            { role: "system", content: SYSTEM_PROMPT }
        ];
    }

    // 1. Get DB Status
    const dbStatus = await getDatabaseStatus();

    // 2. Ask Classifier to retrieve relevant chunks (RAG)
    const contextChunks = await retrieveRelevantChunks(query);
    
    let contextString = `\\n\\n--- DATABASE STATUS ---\\n${dbStatus}\\n---------------------------\\n`;
    if (contextChunks && contextChunks.length > 0) {
        contextString += "\\n--- RETRIEVED CONTEXT ---\\n";
        contextChunks.forEach((chunk, i) => {
            contextString += `[Document: ${chunk.metadata.filename}, Category: ${chunk.metadata.category}]\\n${chunk.document}\\n\\n`;
        });
        contextString += "---------------------------\\n";
    }

    // 3. Formulate message for LLM
    const userMessage = {
        role: "user",
        content: `${contextString}User Question: ${query}`
    };

    conversationHistory[sessionId].push(userMessage);

    // 3. Call NVIDIA LLM
    try {
        const response = await getLLMResponse(conversationHistory[sessionId]);
        const aiMessage = response.choices[0].message.content;
        
        // Save assistant response
        conversationHistory[sessionId].push({
            role: "assistant",
            content: aiMessage
        });

        return {
            reply: aiMessage,
            contextUsed: contextChunks.map(c => ({
                filename: c.metadata.filename,
                category: c.metadata.category
            }))
        };
    } catch (error) {
        console.error("Orchestrator error:", error);
        throw error;
    }
}

module.exports = {
    handleUserQuery
};
