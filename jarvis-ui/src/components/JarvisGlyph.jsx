import React from 'react';
import './JarvisGlyph.css';

export default function JarvisGlyph({ speaking, listening }) {
  // Animation state: speaking = blue pulse, listening = cyan glow
  let glyphClass = 'jarvis-glyph';
  if (speaking) glyphClass += ' speaking';
  else if (listening) glyphClass += ' listening';

  return (
    <div className={glyphClass}>
      {/* Futuristic SVG glyph */}
      <svg width="60" height="60" viewBox="0 0 60 60">
        <circle cx="30" cy="30" r="24" stroke="#00eaff" strokeWidth="3" fill="#101c2c" />
        <circle cx="30" cy="30" r="12" stroke="#00eaff" strokeWidth="2" fill="#1a2a3a" />
        <polygon points="30,10 40,30 30,50 20,30" fill="#00eaff" opacity="0.3" />
        <circle cx="30" cy="30" r="4" fill="#00eaff" />
      </svg>
    </div>
  );
}
