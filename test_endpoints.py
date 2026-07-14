import requests
import time

# ⚠️ REPLACE THIS WITH YOUR ACTUAL AZURE URL
BASE_URL = "https://aetherx-a5hubwqchrakf3gp.eastus2-01.azurewebsites.net"

def test_api():
    print(f"Testing Azure Deployment at {BASE_URL}...\n")

    # 1. Test the Root Gateway Endpoint
    try:
        print("1. Testing Root Endpoint (Health Check)")
        response = requests.get(BASE_URL)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}\n")
    except Exception as e:
        print(f"Failed to connect to the root endpoint: {e}")
        return

    # 2. Test the Extraction Endpoint
    try:
        print("2. Testing Extraction Endpoint (POST /extract/download-document)")
        # We pass an empty URL just to see if the endpoint accepts the request
        payload = {"url": "https://example.com/dummy.pdf"}
        response = requests.post(f"{BASE_URL}/extract/download-document", json=payload)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}\n")
    except Exception as e:
        print(f"Failed to test extraction: {e}")

    # 3. Test the Retrieval Endpoint
    try:
        print("3. Testing Retrieval Endpoint (POST /retrieve/search-medical-documents)")
        payload = {"query": "diabetes symptoms", "top_k": 3}
        response = requests.post(f"{BASE_URL}/retrieve/search-medical-documents", json=payload)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}\n")
    except Exception as e:
        print(f"Failed to test retrieval: {e}")

if __name__ == "__main__":
    test_api()
