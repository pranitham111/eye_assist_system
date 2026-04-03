import React from 'react';
import { motion } from 'framer-motion';

export default function CameraPreview() {
  return (
    <motion.div 
      initial={{ opacity: 0, scale: 0.8, x: 20 }}
      animate={{ opacity: 1, scale: 1, x: 0 }}
      transition={{ type: "spring", stiffness: 200, damping: 20 }}
      className="fixed bottom-6 right-6 w-56 h-40 bg-slate-900 rounded-xl overflow-hidden border-2 border-brand-accent shadow-[0_0_20px_rgba(0,0,0,0.5)] z-50 flex flex-col items-center justify-center group"
    >
      {/* Decorative Header */}
      <div className="absolute top-0 w-full h-6 bg-slate-800/80 backdrop-blur-sm flex items-center px-3 z-10 border-b border-brand-accent/30">
        <div className="w-2 h-2 rounded-full bg-red-500 animate-pulse mr-2"></div>
        <span className="text-[10px] uppercase font-bold text-gray-300 tracking-wider">Live Tracking</span>
      </div>

      <img 
        src="http://localhost:8000/video_feed" 
        alt="Camera Feed stream" 
        className="w-full h-full object-cover pt-6"
      />
    </motion.div>
  );
}
