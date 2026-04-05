import pyttsx3
import threading
import queue

class SpeechEngine:
    def __init__(self):
        # We use a strict single-thread worker queue because pyttsx3's COM objects 
        # on Windows will crash if called from multiple overlapping threads.
        self.q = queue.Queue()
        self.worker_thread = threading.Thread(target=self._speech_worker, daemon=True)
        self.worker_thread.start()

    def _speech_worker(self):
        # Initialize the engine completely inside the worker thread
        engine = pyttsx3.init()
        engine.setProperty('rate', 150)
        
        # Try to find a good female voice
        voices = engine.getProperty('voices')
        for voice in voices:
            if "female" in voice.name.lower() or "zira" in voice.name.lower():
                engine.setProperty('voice', voice.id)
                break
                
        # Constantly pull from the queue and speak
        while True:
            text = self.q.get()
            if text is None: # Graceful shutdown signal
                break
            engine.say(text)
            try:
                engine.runAndWait()
            except RuntimeError:
                pass # Fail gracefully if run loop glitches
            self.q.task_done()

    def speak(self, text: str):
        """Adds text to the speech queue to be spoken globally."""
        if text:
            self.q.put(text)

# Global instance
speech_engine = SpeechEngine()

if __name__ == "__main__":
    speech_engine.speak("Voice system initialized and thread safe.")
    import time
    time.sleep(3) # Wait for thread to empty queue
