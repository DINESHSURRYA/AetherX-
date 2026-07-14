from typing import TypedDict, Dict, Any
from langgraph.graph import StateGraph, END
import ocr_agent
import classifier_agent
import vector_db
from llm_client import call_llm

# 1. Define the State
class WorkflowState(TypedDict):
    file_path: str
    extracted_text: str
    classification: Dict[str, Any]
    medical_data: Dict[str, Any]
    context_id: str
    routing_department: str

# 2. Define the Nodes
def ocr_node(state: WorkflowState) -> WorkflowState:
    """Agent 1: OCR Extraction"""
    text = ocr_agent.extract_text_from_document(state["file_path"])
    return {"extracted_text": text}

def classification_node(state: WorkflowState) -> WorkflowState:
    """Agent 2: Document Classification and Extraction"""
    text = state["extracted_text"]
    classification_res = classifier_agent.classify_document(text)
    extraction_res = classifier_agent.extract_medical_info(text)
    
    return {
        "classification": classification_res,
        "medical_data": extraction_res
    }

def vector_db_node(state: WorkflowState) -> WorkflowState:
    """Agent 3: Embeddings & DB Storage"""
    data_payload = {
        "data": state["medical_data"],
        "classification": {"classification": state["classification"]["document_type"]},
        "domain": {"domain": state["classification"]["clinical_domain"]}
    }
    # Also append the raw text so it gets indexed too
    data_payload["data"]["raw_text"] = state["extracted_text"]
    
    context_id = vector_db.index_document(data_payload)
    return {"context_id": context_id}

def routing_node(state: WorkflowState) -> WorkflowState:
    """Agent 4: Department Routing logic"""
    score = state["classification"]["confidence_score"]
    doc_type = state["classification"]["document_type"]
    
    if score < 0.7:
        department = "Manual Review"
    else:
        system_prompt = "Determine the appropriate hospital department to route this document to based on its classification."
        department = call_llm(system_prompt, f"Classification: {doc_type}")
        
    return {"routing_department": department.strip()}

# 3. Build the Graph
workflow = StateGraph(WorkflowState)

workflow.add_node("ocr", ocr_node)
workflow.add_node("classify", classification_node)
workflow.add_node("vector_db", vector_db_node)
workflow.add_node("route", routing_node)

# Define edges
workflow.set_entry_point("ocr")
workflow.add_edge("ocr", "classify")
workflow.add_edge("classify", "vector_db")
workflow.add_edge("vector_db", "route")
workflow.add_edge("route", END)

# Compile
app_orchestrator = workflow.compile()

def run_pipeline(file_path: str) -> dict:
    """
    Executes the entire orchestrator pipeline.
    """
    initial_state = {
        "file_path": file_path,
        "extracted_text": "",
        "classification": {},
        "medical_data": {},
        "context_id": "",
        "routing_department": ""
    }
    
    # Run the graph
    final_state = app_orchestrator.invoke(initial_state)
    return final_state
