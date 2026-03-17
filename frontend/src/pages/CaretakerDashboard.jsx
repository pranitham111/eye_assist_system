import React, { useState, useEffect } from 'react';

const CaretakerDashboard = () => {
  const [history, setHistory] = useState([]);
  const [shortcuts, setShortcuts] = useState([]);
  const [newShortcut, setNewShortcut] = useState({ phrase: '', icon: '' });

  // Mock patient ID for demo
  const PATIENT_ID = 1;

  const fetchHistory = async () => {
    try {
      const res = await fetch(`http://localhost:8000/message_history/${PATIENT_ID}`);
      const data = await res.json();
      setHistory(data.history || []);
    } catch(e) { console.error(e); }
  };

  const fetchShortcuts = async () => {
    try {
      const res = await fetch(`http://localhost:8000/patient_shortcuts/${PATIENT_ID}`);
      const data = await res.json();
      setShortcuts(data.shortcuts || []);
    } catch(e) { console.error(e); }
  };

  useEffect(() => {
    fetchHistory();
    fetchShortcuts();
  }, []);

  const handleCreateShortcut = async (e) => {
    e.preventDefault();
    try {
      await fetch("http://localhost:8000/create_shortcut", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
          patient_id: PATIENT_ID,
          phrase_text: newShortcut.phrase,
          icon_name: newShortcut.icon || '💬',
          grid_position: 'custom'
        })
      });
      setNewShortcut({ phrase: '', icon: '' });
      fetchShortcuts(); // Refresh list
    } catch(e) { console.error(e); }
  };

  return (
    <div className="min-h-screen bg-slate-100 p-8 text-slate-800">
      <header className="mb-10 border-b pb-4">
        <h1 className="text-4xl font-bold text-brand-dark">Caretaker Dashboard</h1>
        <p className="text-slate-500 text-lg">Manage patient profiles, monitor history, and customize interface.</p>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-7xl mx-auto">
        
        {/* Messages History Panel */}
        <section className="bg-white p-6 rounded-2xl shadow-lg border border-slate-200">
          <h2 className="text-2xl font-bold mb-4 flex items-center"><span className="mr-2">📝</span> Patient Message Log</h2>
          <ul className="space-y-4 max-h-[500px] overflow-y-auto pr-2">
            {history.length === 0 ? <p className="text-slate-400">No messages yet.</p> : null}
            {history.map(msg => (
              <li key={msg.message_id} className="bg-slate-50 p-4 rounded-xl border border-slate-100 flex flex-col">
                <span className="text-slate-400 text-sm mb-1">{new Date(msg.timestamp).toLocaleString()}</span>
                <span className="text-lg font-medium text-brand-dark">Requested: {msg.message_text}</span>
              </li>
            ))}
          </ul>
        </section>

        {/* Shortcuts Management Panel */}
        <section className="bg-white p-6 rounded-2xl shadow-lg border border-slate-200">
          <h2 className="text-2xl font-bold mb-4 flex items-center"><span className="mr-2">⚙️</span> Custom Quick Phrases</h2>
          
          <form onSubmit={handleCreateShortcut} className="mb-6 flex gap-2">
            <input 
              required
              placeholder="E.g., I need my blanket"
              className="flex-1 bg-slate-50 border border-slate-300 rounded-lg p-3 outline-none focus:ring-2 focus:ring-brand-primary"
              value={newShortcut.phrase}
              onChange={e => setNewShortcut({...newShortcut, phrase: e.target.value})}
            />
            <input 
              placeholder="Icon 🧣"
              className="w-24 bg-slate-50 border border-slate-300 rounded-lg p-3 outline-none focus:ring-2 focus:ring-brand-primary text-center"
              value={newShortcut.icon}
              onChange={e => setNewShortcut({...newShortcut, icon: e.target.value})}
            />
            <button className="bg-brand-primary hover:bg-blue-600 text-white font-bold px-6 rounded-lg transition-colors">
              Add
            </button>
          </form>

          <h3 className="text-lg font-semibold text-slate-600 mb-3">Active Shortcuts</h3>
          <ul className="grid grid-cols-2 gap-3">
            {shortcuts.length === 0 ? <p className="text-slate-400 col-span-2">No custom shortcuts added.</p> : null}
            {shortcuts.map(s => (
              <li key={s.shortcut_id} className="bg-slate-100 p-3 rounded-lg flex items-center space-x-3">
                <span className="text-2xl">{s.icon_name}</span>
                <span className="font-medium">{s.phrase_text}</span>
              </li>
            ))}
          </ul>
        </section>

      </div>
    </div>
  );
};

export default CaretakerDashboard;
