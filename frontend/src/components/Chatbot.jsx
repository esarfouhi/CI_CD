import React, { useState } from 'react';
import { MessageCircle, X, Send } from 'lucide-react';

const Chatbot = () => {
    const [isOpen, setIsOpen] = useState(false);
    const [messages, setMessages] = useState([{ text: "Hi! Need help deploying?", isBot: true }]);
    const [input, setInput] = useState("");

    const handleSend = async () => {
        if (!input.trim()) return;
        const userMsg = input;
        setMessages([...messages, { text: userMsg, isBot: false }]);
        setInput("");

        try {
            const res = await fetch('http://localhost:7860/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: userMsg })
            });
            const data = await res.json();
            setMessages(prev => [...prev, { text: data.response, isBot: true }]);
        } catch (err) {
            setMessages(prev => [...prev, { sender: "bot", text: "Error connecting to chatbot server (Port 7860)." }]);
        }
    };

    return (
        <div style={{ position: 'fixed', bottom: '30px', right: '30px', zIndex: 1000 }}>
            {!isOpen && (
                <button onClick={() => setIsOpen(true)} className="btn-primary"
                    style={{ borderRadius: '50%', width: '60px', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <MessageCircle size={30} />
                </button>
            )}

            {isOpen && (
                <div className="glass-panel" style={{ width: '300px', height: '400px', display: 'flex', flexDirection: 'column' }}>
                    <div style={{ padding: '15px', borderBottom: '1px solid var(--glass-border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <span style={{ fontWeight: 'bold' }}>Support Bot</span>
                        <button onClick={() => setIsOpen(false)} style={{ background: 'none', border: 'none', color: 'white', cursor: 'pointer' }}><X size={20} /></button>
                    </div>

                    <div style={{ flex: 1, padding: '15px', overflowY: 'auto' }}>
                        {messages.map((m, i) => (
                            <div key={i} style={{
                                textAlign: m.isBot ? 'left' : 'right',
                                marginBottom: '10px'
                            }}>
                                <div style={{
                                    display: 'inline-block',
                                    padding: '8px 12px',
                                    borderRadius: '12px',
                                    background: m.isBot ? 'rgba(255,255,255,0.1)' : 'var(--primary)',
                                    color: m.isBot ? 'white' : 'black',
                                    maxWidth: '80%'
                                }}>
                                    {m.text}
                                </div>
                            </div>
                        ))}
                    </div>

                    <div style={{ padding: '15px', borderTop: '1px solid var(--glass-border)', display: 'flex', gap: '5px' }}>
                        <input
                            type="text"
                            className="input-field"
                            style={{ marginBottom: 0 }}
                            placeholder="Ask a question..."
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            onKeyPress={(e) => e.key === 'Enter' && handleSend()}
                        />
                        <button onClick={handleSend} style={{ background: 'var(--primary)', border: 'none', borderRadius: '8px', padding: '0 10px', cursor: 'pointer' }}>
                            <Send size={18} />
                        </button>
                    </div>
                </div>
            )}
        </div>
    );
};

export default Chatbot;
