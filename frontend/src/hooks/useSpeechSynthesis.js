import { useCallback } from 'react';

export function useSpeechSynthesis() {
  const speak = useCallback((text) => {
    if (!("speechSynthesis" in window)) {
      console.warn("Speech Synthesis API not supported here.");
      return;
    }

    // Cancel any ongoing speech
    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    // Optional: configuring voice, pitch, rate
    utterance.rate = 1.0;
    utterance.pitch = 1.0;
    
    window.speechSynthesis.speak(utterance);
  }, []);

  return { speak };
}
