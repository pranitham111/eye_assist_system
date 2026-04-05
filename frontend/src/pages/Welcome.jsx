import React, { useEffect } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { useSpeechSynthesis } from '../hooks/useSpeechSynthesis';

const Welcome = () => {
  const navigate = useNavigate();
  const { speak } = useSpeechSynthesis();

  useEffect(() => {
    // Speak on component mount
    speak("Welcome to the Eye Assist Communication System. Please select an option below.");
  }, [speak]);

  return (
    <motion.div 
      className="flex flex-col items-center justify-center min-h-screen bg-gradient-to-br from-brand-dark to-slate-800"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0, scale: 0.95 }}
      transition={{ duration: 1 }}
    >
      <motion.div
        initial={{ y: 50, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.5, duration: 1, type: "spring" }}
        className="text-center w-full max-w-4xl px-4"
      >
        <div className="text-8xl mb-8 flex justify-center space-x-6">
          <motion.span animate={{ y: [0, -20, 0] }} transition={{ repeat: Infinity, duration: 2, ease: "easeInOut" }}>👁️</motion.span>
          <motion.span animate={{ y: [0, -20, 0] }} transition={{ repeat: Infinity, duration: 2, delay: 0.3, ease: "easeInOut" }}>🗣️</motion.span>
          <motion.span animate={{ y: [0, -20, 0] }} transition={{ repeat: Infinity, duration: 2, delay: 0.6, ease: "easeInOut" }}>💻</motion.span>
        </div>
        
        <h1 className="text-6xl font-bold tracking-tight text-white mb-6 drop-shadow-lg">
          Eye Assist
        </h1>
        <p className="text-2xl text-slate-300 font-light max-w-2xl mx-auto mb-12">
          Empowering communication through gaze and voice.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-8">
          <motion.button 
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => navigate('/auth')}
            className="p-6 bg-brand-primary rounded-2xl shadow-lg border border-brand-accent/30 hover:bg-brand-primary/80 transition-colors group flex flex-col items-center justify-center"
          >
            <span className="text-5xl mb-4 group-hover:scale-110 transition-transform">👤</span>
            <span className="text-2xl font-semibold">Face Login</span>
          </motion.button>

          <motion.button 
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => navigate('/caretaker-register')}
            className="p-6 bg-slate-800 rounded-2xl shadow-lg border border-slate-600 hover:bg-slate-700 transition-colors group flex flex-col items-center justify-center"
          >
            <span className="text-5xl mb-4 group-hover:scale-110 transition-transform">🧑‍⚕️</span>
            <span className="text-2xl font-semibold">Caretaker Setup</span>
          </motion.button>

          <motion.button 
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => navigate('/patient-register')}
            className="p-6 bg-slate-800 rounded-2xl shadow-lg border border-slate-600 hover:bg-slate-700 transition-colors group flex flex-col items-center justify-center"
          >
            <span className="text-5xl mb-4 group-hover:scale-110 transition-transform">🦽</span>
            <span className="text-2xl font-semibold">Patient Setup</span>
          </motion.button>
        </div>
        
      </motion.div>
    </motion.div>
  );
};

export default Welcome;
