import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

def get_gemini_response(prompt: str) -> str:
    """
    Uses Google GenAI (Gemini API) to generate a conversational response.
    Expects GEMINI_API_KEY to be set in the environment or .env file.
    Returns a fallback message if the key is missing or an error occurs.
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return "API key not found. Please provide a Google AI Studio API key."

    try:
        client = genai.Client()
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"You are a friendly, helpful AI assistive system for a patient with limited mobility. Keep your response brief, spoken out loud seamlessly. Context: {prompt}"
        )
        return response.text
    except Exception as e:
        print(f"Gemini API Error: {e}")
        return "I'm having trouble connecting to my brain right now."
