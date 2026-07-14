import os
from google import genai
import os
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY", "your-gemini-api-key"))
for m in client.models.list():
    if "embed" in m.name.lower():
        print(f"Model: {m.name}, Supported Actions: {m.supported_actions}")
