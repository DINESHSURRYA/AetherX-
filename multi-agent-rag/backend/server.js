require('dotenv').config();
const express = require('express');
const cors = require('cors');
const chatRoutes = require('./routes/chat');
const uploadRoutes = require('./routes/upload');
const { initChroma } = require('./services/chromadb');

const app = express();
app.use(cors());
app.use(express.json());

// Initialize ChromaDB connection
initChroma().then(() => {
    console.log('ChromaDB initialized successfully.');
}).catch(err => {
    console.error('Failed to initialize ChromaDB:', err);
});

// Routes
app.use('/api/chat', chatRoutes);
app.use('/api/upload', uploadRoutes);

const PORT = process.env.PORT || 3001;
app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});
