import React from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { Rocket, LogIn, LogOut } from 'lucide-react';

const Navbar = () => {
    const navigate = useNavigate();
    const location = useLocation();
    const isLoggedIn = !!localStorage.getItem('user_id');
    const isAuthPage = location.pathname === '/' || location.pathname === '/auth';

    // If on auth page, show nothing or simple branding
    // User requested "Login should not appear on dashboard" -> Implicitly means Logout should appear on dashboard
    // And Login should appear on Landing/Auth if needed, or just hidden if already on it.

    const handleLogout = () => {
        localStorage.removeItem('user_id');
        navigate('/auth');
    };

    return (
        <nav className="glass-panel" style={{
            position: 'fixed', top: '20px', left: '50%', transform: 'translateX(-50%)',
            width: '90%', maxWidth: '1200px', padding: '10px 30px', zIndex: 100,
            display: 'flex', justifyContent: 'space-between', alignItems: 'center'
        }}>
            <Link to="/" style={{ textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '10px' }}>
                <Rocket color="var(--primary)" size={28} />
                <span style={{ fontSize: '1.5rem', fontWeight: 700, color: 'white' }}>DeployFlow</span>
            </Link>

            <div style={{ display: 'flex', gap: '20px' }}>
                {isLoggedIn && !isAuthPage ? (
                    <>
                        <Link to="/dashboard" style={{ color: 'white', textDecoration: 'none', display: 'flex', alignItems: 'center' }}>Dashboard</Link>
                        <button onClick={handleLogout} className="btn-primary" style={{ textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '8px' }}>
                            <LogOut size={18} /> Logout
                        </button>
                    </>
                ) : (
                    !isAuthPage && (
                        <Link to="/auth" className="btn-primary" style={{ textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '8px' }}>
                            <LogIn size={18} /> Login
                        </Link>
                    )
                )}
            </div>
        </nav>
    );
};

export default Navbar;
