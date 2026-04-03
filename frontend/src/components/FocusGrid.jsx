import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

const FocusGridItem = ({ label, icon, colorClass, isFocused, onClick }) => {
  return (
    <motion.div
      className={`relative flex flex-col items-center justify-center p-8 m-2 rounded-2xl cursor-pointer overflow-hidden ${colorClass} ${
        isFocused ? 'ring-8 ring-white scale-105 z-10' : 'opacity-80'
      }`}
      onClick={onClick}
      animate={{
        scale: isFocused ? 1.05 : 1,
        boxShadow: isFocused ? '0px 0px 30px rgba(255, 255, 255, 0.4)' : '0px 0px 0px rgba(0,0,0,0)'
      }}
      whileTap={{ scale: 0.95 }}
    >
      <div className="text-6xl mb-4">{icon}</div>
      <div className="text-3xl font-bold tracking-wider uppercase text-white drop-shadow-md">{label}</div>
      
      {/* Background glow overlay */}
      <div className="absolute inset-0 bg-gradient-to-tr from-black/20 to-transparent pointer-events-none" />
    </motion.div>
  );
};

const FocusGrid = ({ directionEvent, blinkEvent, onActionSelect, speak }) => {
  // A 2x3 grid for primary actions
  // Indices:
  // 0  1  2
  // 3  4  5
  const [focusedIndex, setFocusedIndex] = useState(0);

  const gridItems = [
    { id: 'youtube', label: 'YouTube', icon: '▶️', colorClass: 'bg-red-600' },
    { id: 'music', label: 'Music', icon: '🎵', colorClass: 'bg-green-600' },
    { id: 'help', label: 'Emergency Help', icon: '🚨', colorClass: 'bg-brand-danger' },
    { id: 'caretaker', label: 'Call Caretaker', icon: '👩‍⚕️', colorClass: 'bg-blue-600' },
    { id: 'food', label: 'Food Request', icon: '🍔', colorClass: 'bg-yellow-600' },
    { id: 'keyboard', label: 'Eye Keyboard', icon: '⌨️', colorClass: 'bg-purple-600' },
  ];

  // Handle Voice and External Keyboard fallback
  useEffect(() => {
    const handleKeyDown = (e) => {
      let newIdx = focusedIndex;
      if (e.key === 'ArrowRight') newIdx = (focusedIndex + 1) % 6;
      if (e.key === 'ArrowLeft') newIdx = (focusedIndex - 1 + 6) % 6;
      if (e.key === 'ArrowDown') newIdx = (focusedIndex + 3) % 6;
      if (e.key === 'ArrowUp') newIdx = (focusedIndex - 3 + 6) % 6;
      
      if (e.key === 'Enter') {
        const item = gridItems[focusedIndex];
        onActionSelect(item);
        speak(`${item.label} selected`);
      }

      if (newIdx !== focusedIndex) {
        setFocusedIndex(newIdx);
        speak(`Focus moved to ${gridItems[newIdx].label}`);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [focusedIndex, onActionSelect, speak]);

  // Handle WebSocket Event based navigation
  useEffect(() => {
    if (!directionEvent) return;
    const dir = directionEvent.value;
    
    let newIdx = focusedIndex;
    if (dir === 'right') newIdx = (focusedIndex + 1) % 6;
    if (dir === 'left') newIdx = (focusedIndex - 1 + 6) % 6;
    if (dir === 'down') newIdx = (focusedIndex + 3) % 6;
    if (dir === 'up') newIdx = (focusedIndex - 3 + 6) % 6;
    
    if (newIdx !== focusedIndex && dir !== 'center') {
      setFocusedIndex(newIdx);
      speak(`Focus moved to ${gridItems[newIdx].label}`);
    }
  }, [directionEvent]);

  // Handle Blink selection
  useEffect(() => {
    if (!blinkEvent) return;
    if (blinkEvent.pattern === 'double_blink') {
      const item = gridItems[focusedIndex];
      onActionSelect(item);
      speak(`${item.label} selected`);
    } else if (blinkEvent.pattern === 'long_blink') {
      speak("Going back to main menu");
    }
  }, [blinkEvent]);

  return (
    <div className="w-full max-w-6xl mx-auto h-[80vh] flex flex-col justify-center">
      <div className="grid grid-cols-3 grid-rows-2 gap-6 h-full p-4">
        {gridItems.map((item, idx) => (
          <FocusGridItem
            key={item.id}
            label={item.label}
            icon={item.icon}
            colorClass={item.colorClass}
            isFocused={focusedIndex === idx}
            onClick={() => {
               setFocusedIndex(idx);
               onActionSelect(item);
               speak(`${item.label} selected`);
            }}
          />
        ))}
      </div>
    </div>
  );
};

export default FocusGrid;
