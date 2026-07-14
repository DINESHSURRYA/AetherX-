const fs = require('fs');
const pdfParse = require('pdf-parse');
const mammoth = require('mammoth');
const xlsx = require('xlsx');
const Tesseract = require('tesseract.js');

async function extractText(filePath, mimeType) {
    let text = "";
    try {
        if (mimeType === 'application/pdf') {
            const dataBuffer = fs.readFileSync(filePath);
            const data = await pdfParse(dataBuffer);
            text = data.text;
        } else if (mimeType === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document') {
            const result = await mammoth.extractRawText({ path: filePath });
            text = result.value;
        } else if (mimeType === 'text/plain' || mimeType === 'text/markdown') {
            text = fs.readFileSync(filePath, 'utf8');
        } else if (mimeType === 'text/csv' || mimeType === 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' || mimeType === 'application/vnd.ms-excel') {
            const workbook = xlsx.readFile(filePath);
            const sheetNames = workbook.SheetNames;
            for (const sheet of sheetNames) {
                text += `\\n--- Sheet: ${sheet} ---\\n`;
                text += xlsx.utils.sheet_to_csv(workbook.Sheets[sheet]);
            }
        } else if (mimeType === 'image/png' || mimeType === 'image/jpeg') {
            console.log(`Running OCR on image: ${filePath}...`);
            const { data: { text: ocrText } } = await Tesseract.recognize(filePath, 'eng');
            text = ocrText;
        } else {
            throw new Error(`Unsupported file type: ${mimeType}`);
        }
    } catch (error) {
        console.error("Error extracting text:", error);
        throw error;
    }
    return text;
}

function chunkText(text, chunkSize = 1000, overlap = 200) {
    const words = text.split(/\s+/);
    const chunks = [];
    
    for (let i = 0; i < words.length; i += (chunkSize - overlap)) {
        const chunk = words.slice(i, i + chunkSize).join(' ');
        chunks.push(chunk);
    }
    return chunks;
}

module.exports = {
    extractText,
    chunkText
};
