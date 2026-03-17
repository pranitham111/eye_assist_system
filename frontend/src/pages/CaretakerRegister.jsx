import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { useSpeechSynthesis } from '../hooks/useSpeechSynthesis';

const CaretakerRegister = () => {
  const [formData, setFormData] = useState({ name: '', email: '', password: '', phone: '' });
  const navigate = useNavigate();
  const { speak } = useSpeechSynthesis();

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch("http://localhost:8000/register_caretaker", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(formData)
      });
      if (res.ok) {
        speak("Caretaker account successfully created.");
        navigate('/patient-register'); // Move to patient registration
      } else {
        speak("Registration failed. Please check details.");
      }
    } catch (err) {
      console.error(err);
      speak("Network error. Could not connect to server.");
    }
  };

  return (
    <motion.div 
      className="min-h-screen flex items-center justify-center p-6"
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, x: -100 }}
    >
      <div className="bg-slate-800 p-10 rounded-3xl shadow-2xl max-w-xl w-full border border-slate-700">
        <h2 className="text-4xl font-bold mb-6 text-brand-primary">Register Caretaker</h2>
        <form onSubmit={handleSubmit} className="space-y-6 text-xl">
          <div>
            <label className="block text-slate-300 mb-2">Full Name</label>
            <input 
              required
              type="text" 
              className="w-full bg-slate-900 border border-slate-600 rounded-xl p-4 text-white focus:border-brand-accent focus:ring-1 focus:ring-brand-accent outline-none"
              onChange={e => setFormData({...formData, name: e.target.value})}
            />
          </div>
          <div>
            <label className="block text-slate-300 mb-2">Email Address</label>
            <input 
              required
              type="email" 
              className="w-full bg-slate-900 border border-slate-600 rounded-xl p-4 text-white focus:border-brand-accent focus:ring-1 focus:ring-brand-accent outline-none"
              onChange={e => setFormData({...formData, email: e.target.value})}
            />
          </div>
          <div>
            <label className="block text-slate-300 mb-2">Password</label>
            <input 
              required
              type="password" 
              className="w-full bg-slate-900 border border-slate-600 rounded-xl p-4 text-white focus:border-brand-accent focus:ring-1 focus:ring-brand-accent outline-none"
              onChange={e => setFormData({...formData, password: e.target.value})}
            />
          </div>
          <button 
            type="submit" 
            className="w-full py-4 bg-brand-primary hover:bg-blue-600 rounded-xl text-white font-bold tracking-wide transition-colors"
          >
            Create Account
          </button>
        </form>
      </div>
    </motion.div>
  );
};

export default CaretakerRegister;
