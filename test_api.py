import requests

BASE_URL = "http://127.0.0.1:8000"

def test_api():
    print("Testing /classify...")
    sample_text = "Patient John Doe, 45M. Diagnosis: Acute Bronchitis. Prescribed Amoxicillin 500mg. ICD-10: J20.9"
    try:
        resp = requests.post(f"{BASE_URL}/classify", json={"text": sample_text})
        print("Classify Response:", resp.json())
    except Exception as e:
        print("Failed to call /classify:", e)
    
    print("\nTesting /extract...")
    try:
        resp = requests.post(f"{BASE_URL}/extract", json={"text": sample_text})
        print("Extract Response:", resp.json())
    except Exception as e:
        print("Failed to call /extract:", e)
    
    print("\nTesting /rag...")
    try:
        resp = requests.post(f"{BASE_URL}/rag", json={"question": "What medication was prescribed for Acute Bronchitis?"})
        print("RAG Response:", resp.json())
    except Exception as e:
        print("Failed to call /rag:", e)
    
    print("\nAll tests finished. (Make sure backend is running first!)")

if __name__ == "__main__":
    test_api()
