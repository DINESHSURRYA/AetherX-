import json
from pydantic import BaseModel, Field
from typing import List
from llm_client import call_llm

class DocumentClassification(BaseModel):
    document_type: str = Field(description="e.g., Prescription, Lab Report, Discharge Summary, Medical Certificate")
    clinical_domain: str = Field(description="e.g., Cardiology, Neurology, Oncology, Orthopedics")
    confidence_score: float = Field(description="A confidence score between 0.0 and 1.0")

class MedicalExtraction(BaseModel):
    diagnoses: List[str] = Field(default_factory=list, description="List of medical diagnoses found in the text")
    medications: List[str] = Field(default_factory=list, description="List of prescribed medications found in the text")
    icd_codes: List[str] = Field(default_factory=list, description="List of identified ICD diagnosis codes")

def classify_document(text: str) -> dict:
    """
    Team 2: Classification Agent
    Determines document type and domain.
    """
    system_prompt = (
        "You are a healthcare document classifier. "
        "Analyze the text and return a JSON object exactly matching this schema:\n"
        "{\n"
        '  "document_type": "string",\n'
        '  "clinical_domain": "string",\n'
        '  "confidence_score": 0.0\n'
        "}\n"
        "Output ONLY valid JSON."
    )
    
    response = call_llm(system_prompt, f"Text to classify:\n{text}")
    try:
        # Attempt to parse the JSON string response
        parsed = json.loads(response.strip().strip("```json").strip("```"))
        validated = DocumentClassification(**parsed)
        return validated.model_dump()
    except Exception as e:
        print(f"Failed to parse classification: {e}")
        return {"document_type": "Unknown", "clinical_domain": "Unknown", "confidence_score": 0.5}

def extract_medical_info(text: str) -> dict:
    """
    Team 2: Extraction Agent
    Extracts Diagnoses, Medications, and ICD Codes.
    """
    system_prompt = (
        "You are a medical data extraction bot. "
        "Analyze the text and return a JSON object exactly matching this schema:\n"
        "{\n"
        '  "diagnoses": ["string"],\n'
        '  "medications": ["string"],\n'
        '  "icd_codes": ["string"]\n'
        "}\n"
        "Output ONLY valid JSON."
    )
    
    response = call_llm(system_prompt, f"Text to extract from:\n{text}")
    try:
        parsed = json.loads(response.strip().strip("```json").strip("```"))
        validated = MedicalExtraction(**parsed)
        return validated.model_dump()
    except Exception as e:
        print(f"Failed to parse extraction: {e}")
        return {"diagnoses": [], "medications": [], "icd_codes": []}
