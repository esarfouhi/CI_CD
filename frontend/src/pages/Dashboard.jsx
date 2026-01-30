import React, { useState, useEffect } from 'react';

const Dashboard = () => {
    const [projects, setProjects] = useState([]);
    const [newUrl, setNewUrl] = useState('');
    const [loading, setLoading] = useState(false);
    const userId = localStorage.getItem('user_id') || 1;

    useEffect(() => {
        fetchProjects();
    }, []);

    const fetchProjects = async () => {
        try {
            const response = await fetch(`http://localhost:7860/api/projects?user_id=${userId}`);
            const data = await response.json();
            setProjects(data);
        } catch (err) {
            console.error(err);
        }
    };

    const handleDeploy = async () => {
        if (!newUrl) return;

        // Step 1: Testing
        setLoading("Testing...");
        // Simulate Testing Delay
        await new Promise(r => setTimeout(r, 2000));

        // Step 2: Deploying
        setLoading("Deploying...");
        // Minimize delay, start request

        try {
            const response = await fetch('http://localhost:7860/api/projects', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name: `Project ${projects.length + 1}`, github_url: newUrl, user_id: userId })
            });

            const data = await response.json();

            if (response.ok) {
                // Step 3: Deployment Success
                setLoading("Deployed!");
                await new Promise(r => setTimeout(r, 1000));

                // Show URL in alert
                const deployedUrl = data.project.url;
                alert(`${data.message}\n\nAccess your app here:\n${deployedUrl}`);

                fetchProjects();
            } else {
                alert('Deployment failed: ' + (data.error || data.message || 'Unknown error'));
            }
        } catch (err) {
            console.error('Connection error:', err);
            alert("Error connecting to server. Make sure the backend is running on port 7860.");
        }
        setLoading(false);
        setNewUrl('');
    };

    return (
        <div style={{ paddingTop: '100px', paddingLeft: '30px', paddingRight: '30px', maxWidth: '1200px', margin: '0 auto', zIndex: 1, position: 'relative' }}>
            <h1 style={{ marginBottom: '20px' }}>My Projects</h1>

            <div className="glass-panel" style={{ padding: '30px', marginBottom: '40px' }}>
                <h3 style={{ marginBottom: '15px' }}>Deploy New Project</h3>
                <div style={{ display: 'flex', gap: '10px' }}>
                    <input
                        className="input-field"
                        style={{ marginBottom: 0 }}
                        placeholder="https://github.com/username/repository"
                        value={newUrl}
                        onChange={(e) => setNewUrl(e.target.value)}
                    />
                    <button className="btn-primary" onClick={handleDeploy} disabled={!!loading} style={{ minWidth: '120px' }}>
                        {loading ? loading : 'Deploy'}
                    </button>
                </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '20px' }}>
                {projects.map(p => (
                    <div key={p.id} className="glass-panel" style={{ padding: '20px' }}>
                        <h3>{p.name}</h3>
                        <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '10px' }}>{p.github_url}</p>

                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '20px' }}>
                            <span style={{
                                color: p.status === 'Deployed' ? 'var(--primary)' : 'orange',
                                fontWeight: 'bold'
                            }}>
                                {p.status}
                            </span>
                            {p.url && (
                                <a href={p.url} target="_blank" rel="noreferrer" style={{ color: 'var(--accent-blue)' }}>View App</a>
                            )}
                        </div>
                    </div>
                ))}

                {projects.length === 0 && (
                    <div className="glass-panel" style={{ padding: '30px', textAlign: 'center', gridColumn: '1 / -1' }}>
                        <p>No projects deployed yet. Start your first deployment above!</p>
                    </div>
                )}
            </div>
        </div>
    );
};

export default Dashboard;
