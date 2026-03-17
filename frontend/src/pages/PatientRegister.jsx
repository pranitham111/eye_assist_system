import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { useSpeechSynthesis } from '../hooks/useSpeechSynthesis';

const PatientRegister = () => {
  const [formData, setFormData] = useState({ name: '', age: '', condition: '' });
  const [isCapturing, setIsCapturing] = useState(false);
  const navigate = useNavigate();
  const { speak } = useSpeechSynthesis();

  // On mount
  useEffect(() => {
    speak("Please enter patient details. After submission, we will capture face images for login.");
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsCapturing(true);

    try {
      // 1. Register Patient details
      const res = await fetch("http://localhost:8000/register_patient", {
         method: "POST",
         headers: {"Content-Type": "application/json"},
         body: JSON.stringify({
            caretaker_id: 1, // hardcoded for demo
            name: formData.name,
            age: parseInt(formData.age), 
            condition: formData.condition
         })
      });

      if (res.ok) {
        const data = await res.json();
        
        speak("Capturing face data. Please remain still.");
        // 2. Trigger Face Capturing logic on backend
        // Simulated
        setTimeout(async () => {
           await fetch(`http://localhost:8000/train_face_model?patient_id=${data.patient_id}`, { method: 'POST' });
           speak("Patient registration completed successfully.");
           setIsCapturing(false);
           navigate('/calibration');
        }, 3000);
      }
    } catch (e) {
      console.error(e);
      speak("Error connecting to system.");
      setIsCapturing(false);
    }
  };

  return (
    <motion.div 
      className="min-h-screen flex items-center justify-center p-6 relative"
      initial={{ opacity: 0, x: 100 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, scale: 0.9 }}
    >
      <div className="bg-slate-800 p-10 rounded-3xl shadow-2xl max-w-xl w-full border border-slate-700">
        <h2 className="text-4xl font-bold mb-6 text-brand-accent">Register Patient</h2>
        
        {isCapturing ? (
           <div className="flex flex-col items-center justify-center py-10">
              <div className="w-48 h-48 border-4 border-dashed border-brand-primary rounded-full animate-spin-slow flex items-center justify-center mb-6">
                 <div className="text-6xl">📸</div>
              </div>
              <h3 className="text-3xl text-white font-bold animate-pulse">Scanning Face...</h3>
           </div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-6 text-xl">
            <div>
              <label className="block text-slate-300 mb-2">Patient Name</label>
              <input 
                required
                type="text" 
                className="w-full bg-slate-900 border border-slate-600 rounded-xl p-4 text-white focus:border-brand-accent focus:ring-1 focus:ring-brand-accent outline-none"
                onChange={e => setFormData({...formData, name: e.target.value})}
              />
            </div>
            <div>
              <label className="block text-slate-300 mb-2">Age</label>
              <input 
                required
                type="number" 
                className="w-full bg-slate-900 border border-slate-600 rounded-xl p-4 text-white focus:border-brand-accent focus:ring-1 focus:ring-brand-accent outline-none"
                onChange={e => setFormData({...formData, age: e.target.value})}
              />
            </div>
            <div>
              <label className="block text-slate-300 mb-2">Medical Condition</label>
              <input 
                required
                type="text" 
                className="w-full bg-slate-900 border border-slate-600 rounded-xl p-4 text-white focus:border-brand-accent focus:ring-1 focus:ring-brand-accent outline-none"
                onChange={e => setFormData({...formData, condition: e.target.value})}
              />
            </div>
            <button 
              type="submit" 
              className="w-full py-4 bg-brand-accent hover:bg-emerald-500 rounded-xl text-white font-bold tracking-wide transition-colors"
            >
              Start Face Setup
            </button>
          </form>
        )}
      </div>
    </motion.div>
  );
};

export default PatientRegister;
