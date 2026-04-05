import React from 'react';
import { BrowserRouter, Routes, Route, useNavigate } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';

// Hooks
import { useTracking } from './hooks/useTracking';
import { useSpeechSynthesis } from './hooks/useSpeechSynthesis';
import { useVoiceCommands } from './hooks/useVoiceCommands';

// Components
import EyeCursor from './components/EyeCursor';

import CameraPreview from './components/CameraPreview';

// Pages
import Welcome from './pages/Welcome';
import FaceAuth from './pages/FaceAuth';
import Dashboard from './pages/Dashboard';
import CaretakerRegister from './pages/CaretakerRegister';
import PatientRegister from './pages/PatientRegister';
import Calibration from './pages/Calibration';
import CaretakerDashboard from './pages/CaretakerDashboard';

function AppContent() {
  const { isConnected, cursorPos, blinkEvent, directionEvent } = useTracking();
  const { speak } = useSpeechSynthesis();
  
  const handleVoiceCommand = (command) => {
    if (command.includes("water")) speak("You need water.");
    if (command.includes("help") || command.includes("emergency")) speak("Calling for help immediately.");
  };
  
  const { isListening } = useVoiceCommands(handleVoiceCommand);

  // Example handling blink anywhere in the app
  React.useEffect(() => {
    if (blinkEvent) {
      if (blinkEvent.pattern === "double_blink") {
        speak("Action Selected");
      } else if (blinkEvent.pattern === "emergency_blink") {
        speak("Emergency Alert Triggered");
      }
    }
  }, [blinkEvent, speak]);

  return (
    <div className="relative min-h-screen overflow-hidden bg-brand-dark text-white">
      {/* Dynamic Voice/Connection Status bar */}
      <div className="absolute top-0 left-0 w-full p-2 flex justify-between text-sm opacity-50 z-50 pointer-events-none text-brand-accent">
        <div>WebSocket: {isConnected ? 'Connected' : 'Disconnected'}</div>
        <div>Voice Mode: {isListening ? 'Listening...' : 'Off'}</div>
      </div>

      <EyeCursor position={cursorPos} isClicking={blinkEvent?.pattern === "double_blink"} />
      <CameraPreview />

      <AnimatePresence mode='wait'>
        <Routes>
          <Route path="/" element={<Welcome />} />
          <Route path="/auth" element={<FaceAuth />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/caretaker-register" element={<CaretakerRegister />} />
          <Route path="/patient-register" element={<PatientRegister />} />
          <Route path="/calibration" element={<Calibration />} />
          <Route path="/caretaker-dashboard" element={<CaretakerDashboard />} />
        </Routes>
      </AnimatePresence>
    </div>
  );
}

function App() {
  return (
    <BrowserRouter>
      <AppContent />
    </BrowserRouter>
  );
}

export default App;
