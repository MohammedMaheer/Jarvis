import React, { useEffect, useRef } from 'react';

export default function VoiceWaveform({ listening }) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    let animationId;
    function draw() {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      for (let i = 0; i < 100; i++) {
        const x = i * 3;
        const y = 50 + Math.sin(i / 5 + Date.now() / 200) * (listening ? 30 : 10);
        ctx.beginPath();
        ctx.arc(x, y, listening ? 4 : 2, 0, 2 * Math.PI);
        ctx.fillStyle = listening ? '#00ffe7' : '#444';
        ctx.fill();
      }
      animationId = requestAnimationFrame(draw);
    }
    draw();
    return () => cancelAnimationFrame(animationId);
  }, [listening]);

  return <canvas ref={canvasRef} width={300} height={100} style={{ background: 'transparent', display: 'block', margin: '0 auto' }} />;
}
