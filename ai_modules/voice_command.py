import speech_recognition as sr

def listen_command():

    r = sr.Recognizer()

    with sr.Microphone() as source:

        print("Listening...")

        r.adjust_for_ambient_noise(source)

        audio = r.listen(source)

    try:
        command = r.recognize_google(audio)
        command = command.lower()

        print("Command:",command)

        return command

    except:
        return None
