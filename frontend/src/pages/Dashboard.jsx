import React from 'react';
import { motion } from 'framer-motion';
import FocusGrid from '../components/FocusGrid';
import { useSpeechSynthesis } from '../hooks/useSpeechSynthesis';
import { useTracking } from '../hooks/useTracking';

const Dashboard = () => {
  const { speak } = useSpeechSynthesis();
  const { directionEvent, blinkEvent } = useTracking();

  const handleAction = async (item) => {
    // Optionally log to backend history
    try {
      fetch('http://localhost:8000/message_send', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ patient_id: 1, message_text: item.label })
      }).catch(err => console.error("History logging failed", err));
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <motion.div 
      className="min-h-screen bg-brand-dark flex flex-col p-8"
      initial={{ opacity: 0, y: 50 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.8 }}
    >
      <header className="mb-6 flex justify-between items-end border-b pb-4 border-slate-700">
        <div>
          <h1 className="text-5xl font-bold text-white mb-2">Assistive Dashboard</h1>
          <p className="text-2xl text-slate-400">Double blink to select. Look around to navigate.</p>
        </div>
        <div className="bg-slate-800 p-4 rounded-xl flex items-center space-x-4">
          <div className="w-16 h-16 bg-brand-primary rounded-full flex items-center justify-center text-3xl">👤</div>
          <div>
            <div className="text-2xl text-white font-bold">John Doe</div>
            <div className="text-brand-accent">Active Profile</div>
          </div>
        </div>
      </header>

      <main className="flex-1 flex items-center justify-center">
        <FocusGrid 
          directionEvent={directionEvent} 
          blinkEvent={blinkEvent} 
          onActionSelect={handleAction} 
          speak={speak} 
        />
      </main>
    </motion.div>
  );
};

export default Dashboard;
