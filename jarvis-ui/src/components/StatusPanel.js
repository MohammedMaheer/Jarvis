import React, { useEffect, useState } from 'react';
import { Box, Typography, Paper, CircularProgress } from '@mui/material';

export default function StatusPanel({ user, weather, news, system }) {
  const [unknownFaces, setUnknownFaces] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let isMounted = true;
    setLoading(true);
    setError(null);
    fetch('http://localhost:5000/api/unknown-faces')
      .then(res => {
        if (!res.ok) throw new Error('Network error');
        return res.json();
      })
      .then(data => {
        if (isMounted) {
          setUnknownFaces(data.unknown_faces || []);
          setLoading(false);
        }
      })
      .catch(err => {
        if (isMounted) {
          setError('Could not fetch unknown faces. Backend may be offline.');
          setLoading(false);
        }
      });
    return () => { isMounted = false; };
  }, [user]);

  // Add runtime logging for unknownFaces rendering
  useEffect(() => {
    if (!loading && !error && unknownFaces.length > 0) {
      console.log('Rendering unknownFaces:', unknownFaces);
      unknownFaces.forEach((face, idx) => {
        if (typeof face !== 'object' || Array.isArray(face)) {
          console.warn(`Face at index ${idx} is not a plain object:`, face);
        }
      });
    }
  }, [unknownFaces, loading, error]);

  function isReactElement(obj) {
    return obj && typeof obj === 'object' && obj.$$typeof;
  }

  function renderSafe(value) {
    if (isReactElement(value)) {
      // If it's a React element, render it directly
      return value;
    }
    if (Array.isArray(value)) {
      // If it's an array, check if all are React elements
      if (value.every(isReactElement)) {
        return <>{value}</>;
      }
      // Otherwise, render each item safely
      return <>{value.map((v, i) => <span key={i}>{renderSafe(v)}</span>)}</>;
    }
    if (typeof value === 'object' && value !== null) {
      // If it's a plain object, render its JSON string
      return <pre>{JSON.stringify(value, null, 2)}</pre>;
    }
    // For primitives, render as text
    return value;
  }

  // Runtime check for invalid children
  function safeRenderChild(label, value) {
    if (typeof value === 'object' && !isReactElement(value) && !Array.isArray(value)) {
      console.warn(`StatusPanel prop '${label}' is a plain object, not a valid React child:`, value);
    }
    if (Array.isArray(value) && value.some(v => typeof v === 'object' && !isReactElement(v))) {
      console.warn(`StatusPanel prop '${label}' contains array with invalid child:`, value);
    }
    return renderSafe(value);
  }

  // Sanitize unknownFaces before rendering
  function sanitizeFace(face) {
    if (!face || typeof face !== 'object' || Array.isArray(face) || face.$$typeof) {
      return { timestamp: '[Invalid]', bbox: '[Invalid]' };
    }
    // If bbox is a React element or array of React elements, replace
    let bbox = face.bbox;
    if (bbox && typeof bbox === 'object' && bbox.$$typeof) {
      bbox = '[React Element]';
    } else if (Array.isArray(bbox) && bbox.some(item => item && item.$$typeof)) {
      bbox = '[Array of React Elements]';
    }
    return { ...face, bbox };
  }

  return (
    <Paper elevation={24} sx={{ p: 3, bgcolor: 'rgba(20,30,40,0.95)', borderRadius: 8, boxShadow: '0 0 40px #00ffe7', mt: 2, zIndex: 2 }}>
      <Typography variant="h6" sx={{ color: '#00ffe7', fontFamily: 'Orbitron', mb: 1 }}>Status</Typography>
      <Box sx={{ mt: 1 }}>
        <Typography variant="body2" sx={{ color: '#fff' }}>
          User: {safeRenderChild('user', user)}
        </Typography>
        <Typography variant="body2" sx={{ color: '#fff' }}>
          Weather: {safeRenderChild('weather', weather)}
        </Typography>
        <Typography variant="body2" sx={{ color: '#fff' }}>
          News: {safeRenderChild('news', news)}
        </Typography>
        <Typography variant="body2" sx={{ color: '#fff' }}>
          System: {safeRenderChild('system', system)}
        </Typography>
        {loading && <CircularProgress size={24} sx={{ color: '#00ffe7', mt: 2 }} />}
        {error && <Typography variant="body2" sx={{ color: '#ff4081', mt: 2 }}>{error}</Typography>}
        {!loading && !error && unknownFaces.length > 0 && (
          <Box sx={{ mt: 2, bgcolor: 'rgba(255,64,129,0.08)', p: 2, borderRadius: 4 }}>
            <Typography variant="body2" sx={{ color: '#ff4081', fontWeight: 'bold' }}>
              Unknown faces detected:
            </Typography>
            {unknownFaces.map((face, idx) => {
              const safeFace = sanitizeFace(face);
              return (
                <Typography key={idx} variant="body2" sx={{ color: '#ff4081' }}>
                  At {safeFace.timestamp}, position: {JSON.stringify(safeFace.bbox)}
                </Typography>
              );
            })}
          </Box>
        )}
        {!loading && !error && unknownFaces.length === 0 && (
          <Box sx={{ mt: 2, bgcolor: 'rgba(20,30,40,0.85)', p: 2, borderRadius: 4, boxShadow: '0 0 10px #00ffe7' }}>
            <Typography variant="body2" sx={{ color: '#00ffe7', fontWeight: 'bold', mb: 1 }}>
              No unknown faces detected.
            </Typography>
          </Box>
        )}
      </Box>
    </Paper>
  );
}
