from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Import the individual service apps
from extraction_service import app as extraction_app
from retrieval_service import app as retrieval_app

# Initialize the main Gateway App
app = FastAPI(
    title="AetherX API Gateway",
    description="Unified API Gateway routing to Extraction and Retrieval microservices."
)

# Add CORS so any website can call it
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount the microservices under distinct paths
app.mount("/extract", extraction_app)
app.mount("/retrieve", retrieval_app)

@app.get("/")
def root():
    return {"message": "AetherX API Gateway is running. Access /extract or /retrieve for agent endpoints."}

if __name__ == "__main__":
    # Run the gateway on port 8000
    uvicorn.run("api_gateway:app", host="0.0.0.0", port=8000, reload=True)
