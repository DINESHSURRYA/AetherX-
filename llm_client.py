import os
from openai import OpenAI
from pydantic import BaseModel

# Initialize the OpenAI client
# It automatically picks up OPENAI_API_KEY and OPENAI_BASE_URL if set in environment variables
api_key = os.getenv("OPENAI_API_KEY", "dummy_key_if_testing")
base_url = os.getenv("OPENAI_BASE_URL")

client = OpenAI(
    api_key=api_key,
    base_url=base_url if base_url else None
)

MODEL = os.getenv("LLM_MODEL", "gpt-4.5-preview")

def call_llm(system_prompt: str, user_prompt: str) -> str:
    """
    Helper function to call the LLM model.
    """
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error calling LLM: {e}")
        return f"Mocked response (Error: {e})"
