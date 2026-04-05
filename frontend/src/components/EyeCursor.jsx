import React from 'react';
import { motion } from 'framer-motion';

const EyeCursor = ({ position, isClicking }) => {
  // Guard against uninitialized position
  if (!position) return null;

  return (
    <motion.div
      className="fixed top-0 left-0 w-12 h-12 rounded-full border-4 border-brand-accent shadow-[0_0_15px_rgba(16,185,129,0.8)] pointer-events-none z-[100]"
      animate={{
        x: position.x - 24, // Center the cursor (w-12 is 48px, half is 24)
        y: position.y - 24,
        scale: isClicking ? 0.5 : 1,
        borderColor: isClicking ? '#ef4444' : '#10b981', // Brand danger on click
      }}
      transition={{
        type: 'spring',
        stiffness: 800,
        damping: 30,
        mass: 0.5,
      }}
    >
      <div 
        className="absolute inset-0 m-auto w-3 h-3 bg-brand-primary rounded-full"
        style={{
          boxShadow: isClicking ? '0 0 20px #ef4444' : '0 0 10px #3b82f6'
        }}
      />
    </motion.div>
  );
};

export default EyeCursor;
