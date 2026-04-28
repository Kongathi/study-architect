import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

print("--- Available Models for your API Key ---")
try:
    for model in client.models.list():
        # Using .name is the safest way to see the ID
        print(f"Model ID: {model.name}")
except Exception as e:
    print(f"Error listing models: {e}")