const express = require('express');
const { handleUserQuery } = require('../agents/orchestrator');

const router = express.Router();

router.post('/', async (req, res) => {
    try {
        const { message, sessionId } = req.body;
        
        if (!message) {
            return res.status(400).json({ error: 'Message is required' });
        }

        const sId = sessionId || 'default-session';
        const result = await handleUserQuery(sId, message);

        res.json(result);
    } catch (error) {
        console.error("Chat error:", error);
        res.status(500).json({ error: error.message });
    }
});

module.exports = router;
