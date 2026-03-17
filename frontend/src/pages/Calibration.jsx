import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { useSpeechSynthesis } from '../hooks/useSpeechSynthesis';

const targets = [
  { id: 'center', x: '50%', y: '50%' },
  { id: 'left', x: '10%', y: '50%' },
  { id: 'right', x: '90%', y: '50%' },
  { id: 'up', x: '50%', y: '10%' },
  { id: 'down', x: '50%', y: '90%' },
];

const Calibration = () => {
  const [currentTarget, setCurrentTarget] = useState(0);
  const navigate = useNavigate();
  const { speak } = useSpeechSynthesis();

  useEffect(() => {
    if (currentTarget < targets.length) {
      speak(`Please look at the dot on the ${targets[currentTarget].id}`);
      
      const timer = setTimeout(() => {
        setCurrentTarget(prev => prev + 1);
      }, 4000); // 4 seconds per target

      return () => clearTimeout(timer);
    } else {
      speak("Calibration complete. Moving to dashboard.");
      setTimeout(() => navigate('/dashboard'), 2000);
    }
  }, [currentTarget, speak, navigate]);

  return (
    <div className="relative min-h-screen bg-slate-900 flex items-center justify-center overflow-hidden">
      <h2 className="absolute top-10 text-4xl text-white font-bold text-center w-full">
        {currentTarget < targets.length ? "Setting up Eye Tracking" : "Setup Complete"}
      </h2>
      
      {currentTarget < targets.length && (
        <motion.div
          key={currentTarget}
          className="absolute w-16 h-16 bg-brand-primary rounded-full shadow-[0_0_40px_rgba(59,130,246,1)] flex items-center justify-center"
          initial={{ scale: 0, left: "50%", top: "50%" }}
          animate={{ 
            scale: [1, 1.5, 1], 
            left: targets[currentTarget].x, 
            top: targets[currentTarget].y 
          }}
          transition={{ 
            scale: { repeat: Infinity, duration: 1 },
            left: { type: "spring", stiffness: 100 },
            top: { type: "spring", stiffness: 100 }
          }}
        >
          <div className="w-4 h-4 bg-white rounded-full"></div>
        </motion.div>
      )}
    </div>
  );
};

export default Calibration;
