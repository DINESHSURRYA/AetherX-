# How to Run: Intelligent Document Classification System

This project contains the Backend API (FastAPI), which handles the AI processing, OCR, classification, embeddings, and routing endpoints.

You can run this component locally on your machine.

---

## 1. Running the Backend API

The backend is built with Python and FastAPI. It requires Python 3.8+.

### Setup Instructions

1. **Open a terminal** and navigate to the project root:
   ```bash
   cd e:\iLINK
   ```

2. **(Optional but recommended) Create a virtual environment:**
   ```bash
   python -m venv venv
   # Activate it on Windows:
   .\venv\Scripts\activate
   ```

3. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure your Environment Variables:**
   - Rename `.env.example` to `.env`
   - Open the `.env` file and replace `your_openai_api_key_here` with your actual OpenAI API key (or the key for your GPT 4.5 platform).

### Starting the Server

Run the following command to start the FastAPI server:
```bash
uvicorn main:app --reload
```

- The server will start at: `http://127.0.0.1:8000`
- **To test the API:** Open `http://127.0.0.1:8000/docs` in your browser. This opens the interactive Swagger UI where you can test all the endpoints (like `/upload`, `/orchestrate`, etc.).

---

## 2. Running the Frontend UI

This project also includes a Streamlit frontend that provides an interactive UI for document upload and the RAG Q&A chat.

### Starting the Frontend

1. Ensure your virtual environment is activated.
2. Ensure the FastAPI backend server is already running on port 8000.
3. Open a **new terminal window** in the project root (`e:\iLINK`).
4. Activate the virtual environment again if needed:
   ```bash
   .\venv\Scripts\activate
   ```
5. Run the following command:
   ```bash
   streamlit run frontend.py
   ```

- The UI will automatically open in your default browser at: `http://localhost:8501`
