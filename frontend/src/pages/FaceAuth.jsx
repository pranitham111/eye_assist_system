import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { useSpeechSynthesis } from '../hooks/useSpeechSynthesis';

const FaceAuth = () => {
  const navigate = useNavigate();
  const { speak } = useSpeechSynthesis();
  const [status, setStatus] = useState("Analyzing...");

  useEffect(() => {
    // Simulate backend face match call
    const authenticate = async () => {
      try {
        // Normally this is an API call: await fetch("http://localhost:8000/login_face", { method: "POST" })
        await new Promise(r => setTimeout(r, 2000));
        
        // Mock successful login
        const isSuccess = true;
        
        if (isSuccess) {
          setStatus("Authentication Successful");
          speak("Authentication successful. Welcome back.");
          setTimeout(() => navigate('/dashboard'), 2000);
        } else {
          setStatus("Face not recognized.");
          speak("Face not recognized. Please contact the caretaker.");
          setTimeout(() => navigate('/caretaker-register'), 3000);
        }
      } catch (err) {
        console.error(err);
      }
    };
    
    authenticate();
  }, [speak, navigate]);

  return (
    <motion.div 
      className="flex flex-col items-center justify-center min-h-screen bg-brand-dark"
      initial={{ opacity: 0, x: 100 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, scale: 0.9 }}
      transition={{ duration: 0.5 }}
    >
      <div className="relative w-64 h-64 mb-8">
        <motion.div 
          className="absolute inset-0 rounded-full border-8 border-brand-accent opacity-20"
          animate={{ scale: [1, 1.2, 1] }}
          transition={{ repeat: Infinity, duration: 2 }}
        />
        <div className="absolute inset-0 rounded-full border-t-8 border-brand-primary animate-spin" />
        <div className="absolute inset-0 flex items-center justify-center text-7xl">
          👤
        </div>
      </div>
      
      <h2 className="text-4xl font-bold text-white tracking-wide">
        {status}
      </h2>
      <p className="mt-4 text-xl text-slate-400">Position your face in the center of the camera</p>
    </motion.div>
  );
};

export default FaceAuth;
