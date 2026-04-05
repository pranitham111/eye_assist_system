import time
import speech_recognition as sr
from ai_engine.speech import speech_engine  # Original TTS engine
from ai_engine.gemini_client import assistant as gemini # The LLM Rotator

class VoiceAssistant:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        # Adjust mic settings for better ambient noise handling
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True

    def listen_for_command(self) -> str:
        """Listens using the default microphone and transcribes with Google Web Speech API."""
        with sr.Microphone() as source:
            print("\n[Microphone] Adjusting for ambient noise... Please wait.")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            
            print("[Microphone] Listening for your command...")
            # We can use speech_engine to prompt the user
            speech_engine.speak("I am listening.")
            
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                print("[Microphone] Processing speech...")
                
                # Using Google's free online STT by default
                text = self.recognizer.recognize_google(audio)
                print(f"[User] {text}")
                return text
                
            except sr.WaitTimeoutError:
                print("[Microphone] No speech detected within the timeout.")
                return ""
            except sr.UnknownValueError:
                print("[Microphone] Google Speech Recognition could not understand audio.")
                return ""
            except sr.RequestError as e:
                print(f"[Microphone] Could not request results from Google Speech service; {e}")
                return ""

    def process_and_respond(self, command: str):
        """Passes the transcribed text to Gemini, then speaks the answer."""
        if not command:
            return
            
        print("[AI] Thinking...")
        
        # We give Gemini a very strict system prompt tailored for a voice assistant
        system_prompt = f"""
        You are a helpful, very brief voice assistant for a paralyzed patient.
        Keep your responses short (1 or 2 sentences max) so it's easy to read out loud.
        User said: "{command}"
        """
        
        response_text = gemini.ask(system_prompt)
        print(f"[Gemini] {response_text}")
        
        # Let the TTS engine speak it out loud
        speech_engine.speak(response_text)

# Run a single loop test
if __name__ == "__main__":
    print("--- Starting Voice Assistant Test ---")
    assistant = VoiceAssistant()
    
    # Listen
    user_command = assistant.listen_for_command()
    
    # Process
    if user_command:
        assistant.process_and_respond(user_command)
    else:
        print("No command was processed. Ending test.")
        
    print("Test finished. Waiting for speech to finish before closing...")
    time.sleep(10)
