import pandas as pd
import requests
import time
import os

BASE_URL = "http://127.0.0.1:8000"
DATASET_PATH = os.path.join(os.path.dirname(__file__), "dataset", "medical_documents_dataset.csv")

def populate_db(limit=50):
    if not os.path.exists(DATASET_PATH):
        print(f"Dataset not found at {DATASET_PATH}")
        return

    print(f"Reading dataset from {DATASET_PATH}...")
    df = pd.read_csv(DATASET_PATH)
    
    df_subset = df.head(limit)
    print(f"Processing {len(df_subset)} records for bulk ingestion...")

    for index, row in df_subset.iterrows():
        text = str(row['text'])
        
        try:
            # 1. Classify
            class_res = requests.post(f"{BASE_URL}/classify", json={"text": text}).json()
            domain_info = class_res.get("classification_result", {})
            
            # 2. Extract
            extract_res = requests.post(f"{BASE_URL}/extract", json={"text": text}).json()
            extract_info = extract_res.get("extracted_info", {})
            
            # 3. Index
            index_payload = {
                "extracted_data": {
                    "data": text, 
                    "classification": {"classification": domain_info.get("document_type", "Unknown")},
                    "domain": {"domain": domain_info.get("clinical_domain", "Unknown")},
                    "extractions": extract_info
                }
            }
            index_res = requests.post(f"{BASE_URL}/index", json=index_payload).json()
            print(f"[{index+1}/{limit}] Indexed context_id: {index_res.get('context_id')}")
            
        except Exception as e:
            print(f"[{index+1}/{limit}] Error processing row: {e}")
            
        time.sleep(1) # Small delay to respect LLM rate limits

if __name__ == "__main__":
    populate_db(limit=50)
