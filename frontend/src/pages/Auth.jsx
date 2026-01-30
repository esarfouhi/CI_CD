import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

const Auth = () => {
    const [isLogin, setIsLogin] = useState(true);
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        const email = e.target[0].value;
        const password = e.target[1].value;
        const endpoint = isLogin ? '/api/login' : '/api/register';

        try {
            const res = await fetch(`http://localhost:7860${endpoint}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password })
            });
            const data = await res.json();

            if (res.ok) {
                if (isLogin) {
                    localStorage.setItem('user_id', data.user_id);
                    navigate('/dashboard');
                } else {
                    alert('Registration successful! Please login.');
                    setIsLogin(true);
                }
            } else {
                alert(data.error || 'Authentication failed');
            }
        } catch (err) {
            alert('Server error: Ensure Backend is running on port 7860');
        }
    };

    return (
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh', zIndex: 1, position: 'relative' }}>
            <div className="glass-panel" style={{ padding: '40px', width: '100%', maxWidth: '400px', animation: 'fadeIn 0.5s ease' }}>
                <h2 style={{ textAlign: 'center', marginBottom: '30px' }}>
                    {isLogin ? 'Welcome Back' : 'Join the Magic'}
                </h2>

                <form onSubmit={handleSubmit}>
                    <div style={{ marginBottom: '20px' }}>
                        <label style={{ display: 'block', marginBottom: '8px', color: 'var(--text-secondary)' }}>Email</label>
                        <input type="email" className="input-field" placeholder="you@example.com" required />
                    </div>

                    <div style={{ marginBottom: '30px' }}>
                        <label style={{ display: 'block', marginBottom: '8px', color: 'var(--text-secondary)' }}>Password</label>
                        <input type="password" className="input-field" placeholder="••••••••" required />
                    </div>

                    <button type="submit" className="btn-primary" style={{ width: '100%' }}>
                        {isLogin ? 'Login' : 'Sign Up'}
                    </button>
                </form>

                <p style={{ textAlign: 'center', marginTop: '20px', color: 'var(--text-secondary)' }}>
                    {isLogin ? "Don't have an account? " : "Already have an account? "}
                    <button
                        type="button"
                        onClick={() => setIsLogin(!isLogin)}
                        style={{ background: 'none', border: 'none', color: 'var(--primary)', cursor: 'pointer', fontWeight: 'bold' }}
                    >
                        {isLogin ? 'Sign Up' : 'Login'}
                    </button>
                </p>
            </div>
        </div>
    );
};

export default Auth;
