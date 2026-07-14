const express = require('express');
const multer = require('multer');
const { extractText, chunkText } = require('../services/documentParser');
const { processDocument } = require('../agents/classifier');
const fs = require('fs');

const router = express.Router();
const upload = multer({ dest: 'uploads/' });

router.post('/', upload.single('file'), async (req, res) => {
    try {
        if (!req.file) {
            return res.status(400).json({ error: 'No file uploaded' });
        }

        const filePath = req.file.path;
        const mimeType = req.file.mimetype;
        const filename = req.file.originalname;

        // 1. Extract Text
        const text = await extractText(filePath, mimeType);
        
        // 2. Chunk Text
        const chunks = chunkText(text);

        // 3. Classify and Store via Classifier Agent
        const result = await processDocument(filename, chunks);

        // Clean up temp file
        fs.unlinkSync(filePath);

        res.json({
            success: true,
            filename: filename,
            pages: Math.ceil(text.length / 3000), // rough estimate
            chunks: result.chunksSaved,
            collection: result.collectionName,
            category: result.category
        });

    } catch (error) {
        console.error("Upload error:", error);
        res.status(500).json({ error: error.message });
    }
});

module.exports = router;
