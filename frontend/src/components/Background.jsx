import React, { useEffect, useState } from 'react';

const Background = () => {
    const [particles, setParticles] = useState([]);

    useEffect(() => {
        const particleCount = 20;
        const newParticles = [];
        const colors = ['#00ffa3', '#d53f8c', '#00d2ff', '#ffffff', '#ffd700'];

        for (let i = 0; i < particleCount; i++) {
            newParticles.push({
                id: i,
                x: Math.random() * 100,
                y: Math.random() * 100,
                size: Math.random() * 6 + 2, // 2px to 8px
                color: colors[Math.floor(Math.random() * colors.length)],
                duration: Math.random() * 20 + 10,
                delay: Math.random() * 5
            });
        }
        setParticles(newParticles);
    }, []);

    return (
        <div className="magic-bg">
            {particles.map((p) => (
                <div
                    key={p.id}
                    className="particle"
                    style={{
                        left: `${p.x}%`,
                        top: `${p.y}%`,
                        width: `${p.size}px`,
                        height: `${p.size}px`,
                        backgroundColor: p.color,
                        animationDuration: `${p.duration}s`,
                        animationDelay: `-${p.delay}s`
                    }}
                />
            ))}
        </div>
    );
};

export default Background;
