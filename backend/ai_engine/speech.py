import pyttsx3
import threading

class SpeechEngine:
    def __init__(self):
        # We need to run pyttsx3 in a separate thread so it doesn't block the async event loop
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)
        
        # Select an appropriate voice if possible
        voices = self.engine.getProperty('voices')
        for voice in voices:
            if "female" in voice.name.lower() or "zira" in voice.name.lower():
                self.engine.setProperty('voice', voice.id)
                break

    def _speak_sync(self, text: str):
        self.engine.say(text)
        self.engine.runAndWait()

    def speak(self, text: str):
        """Speaks the text in a non-blocking background thread."""
        thread = threading.Thread(target=self._speak_sync, args=(text,), daemon=True)
        thread.start()

# Global instance
speech_engine = SpeechEngine()

if __name__ == "__main__":
    speech_engine.speak("Voice system initialized successfully.")
    import time
    time.sleep(2) # Give it time to finish speaking
