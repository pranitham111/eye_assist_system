import { useState, useEffect } from 'react';

export function useVoiceCommands(onCommandDetected) {
  const [isListening, setIsListening] = useState(false);
  const [transcript, setTranscript] = useState('');
  
  useEffect(() => {
    // Check if browser supports SpeechRecognition
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      console.warn("Speech Recognition API not supported in this browser.");
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onstart = () => {
      setIsListening(true);
    };

    recognition.onresult = (event) => {
      const current = event.resultIndex;
      const result = event.results[current][0].transcript.trim().toLowerCase();
      setTranscript(result);
      
      // Pass the detected command to the callback
      if (onCommandDetected) {
        onCommandDetected(result);
      }
    };

    recognition.onerror = (event) => {
      console.error("Speech recognition error:", event.error);
    };

    recognition.onend = () => {
      // Auto-restart listening if it was unintentionally stopped
      if (isListening) {
        try {
          recognition.start();
        } catch(e) {
          console.error(e);
        }
      } else {
        setIsListening(false);
      }
    };

    try {
      recognition.start();
    } catch(e) {
      console.error("Failed to start recognition:", e);
    }

    return () => {
      setIsListening(false);
      recognition.stop();
    };
  }, [onCommandDetected]);

  return { isListening, transcript };
}
