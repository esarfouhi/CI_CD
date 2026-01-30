import React from 'react';
import { BrowserRouter as Router, Routes, Route, useLocation } from 'react-router-dom';
import Background from './components/Background';
import Navbar from './components/Navbar';
import Chatbot from './components/Chatbot';
import Auth from './pages/Auth';
import Dashboard from './pages/Dashboard';

const Layout = () => {
  const location = useLocation();
  const hideChat = location.pathname === '/' || location.pathname === '/auth';

  return (
    <>
      <Background />
      <Navbar />
      {!hideChat && <Chatbot />}
      <Routes>
        <Route path="/" element={<Auth />} />
        <Route path="/auth" element={<Auth />} />
        <Route path="/dashboard" element={<Dashboard />} />
      </Routes>
    </>
  );
};

function App() {
  return (
    <Router>
      <Layout />
    </Router>
  );
}

export default App;
