import winsound
from services.speech import speak

def send_alert():

    print("Alert sent to caretaker")
    
    # Beep sound (Frequency: 1000Hz, Duration: 1000ms)
    winsound.Beep(1000, 1000)

    speak("Caretaker has been notified")
