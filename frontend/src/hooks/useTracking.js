import { useState, useEffect, useRef } from 'react';

const WEBSOCKET_URL = "ws://localhost:8000/ws";

export function useTracking() {
  const [isConnected, setIsConnected] = useState(false);
  const [cursorPos, setCursorPos] = useState({ x: window.innerWidth / 2, y: window.innerHeight / 2 });
  const [blinkEvent, setBlinkEvent] = useState(null);
  const [directionEvent, setDirectionEvent] = useState(null);
  const ws = useRef(null);

  useEffect(() => {
    ws.current = new WebSocket(WEBSOCKET_URL);

    ws.current.onopen = () => {
      console.log("WebSocket Connected");
      setIsConnected(true);
    };

    ws.current.onclose = () => {
      console.log("WebSocket Disconnected");
      setIsConnected(false);
      // Optional: Add reconnection logic here
      setTimeout(() => {
        // Simple manual reconnect logic if needed
      }, 5000);
    };

    ws.current.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === "tracking") {
          setCursorPos({ x: data.x, y: data.y });
        } else if (data.type === "blink") {
          setBlinkEvent({ pattern: data.pattern, timestamp: Date.now() });
        } else if (data.type === "direction") {
          setDirectionEvent({ value: data.value, timestamp: Date.now() });
        } else if (data.type === "emergency") {
          setBlinkEvent({ pattern: "emergency", timestamp: Date.now() });
        }
      } catch (err) {
        console.error("Error parsing websocket message:", err);
      }
    };

    return () => {
      if (ws.current) {
        ws.current.close();
      }
    };
  }, []);

  return { isConnected, cursorPos, blinkEvent, directionEvent };
}
