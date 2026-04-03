import os
import time
from google import genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class GeminiAssistant:
    def __init__(self):
        # Read keys from environment
        key1 = os.getenv("GEMINI_API_KEY_1")
        key2 = os.getenv("GEMINI_API_KEY_2")
        
        self.api_keys = []
        if key1: self.api_keys.append(key1)
        if key2: self.api_keys.append(key2)
            
        if not self.api_keys:
            print("[Warning] No Gemini API keys found in .env file!")
            
        self.current_key_index = 0
        if self.api_keys:
            self._set_current_key()
        
    def _set_current_key(self):
        """Configures the new Google GenAI Client with the active key."""
        if not self.api_keys:
            return
            
        active_key = self.api_keys[self.current_key_index]
        self.client = genai.Client(api_key=active_key)
        # Using Gemini 2.0 Flash since 1.5 threw a 404 for this specific API key
        self.model_name = 'gemini-2.0-flash'
        print(f"[AI] Connected using Gemini Key #{self.current_key_index + 1}")

    def _rotate_key(self):
        """Switches to the next available API key in the list."""
        if len(self.api_keys) <= 1:
            print("\n[WARNING] Rate limit hit, but no backup API keys are available!")
            return False
            
        self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
        print(f"\n[WARNING] Rate limit hit! Rotating to Key #{self.current_key_index + 1}...")
        self._set_current_key()
        return True

    def ask(self, prompt: str) -> str:
        """Sends a prompt to Gemini 2.0 and automatically handles rate limits."""
        if not self.api_keys:
            return "Error: No API keys configured."
            
        max_retries = len(self.api_keys)
        
        for attempt in range(max_retries):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt
                )
                return response.text
                
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "quota" in error_str.lower():
                    print(f"\n[AI Debug] Google returned an error. Exact message: {error_str}")
                    rotated = self._rotate_key()
                    if rotated:
                        time.sleep(1)
                    else:
                        break
                else:
                    print(f"[AI Error] {error_str}")
                    return f"Error connecting to AI: {error_str}"
                    
        return "Error: All API keys have exceeded their rate limits or are invalid."

# Global instance
assistant = GeminiAssistant()

if __name__ == "__main__":
    print("Testing the standard GenAI Assistant...")
    print(assistant.ask("Hello! Quick mic check, do you see this?"))
