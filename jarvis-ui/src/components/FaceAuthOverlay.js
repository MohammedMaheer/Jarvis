import React from 'react';
import { Box, Typography, CircularProgress } from '@mui/material';

export default function FaceAuthOverlay({ status }) {
  return (
    <Box sx={{ position: 'absolute', top: 0, left: 0, width: '100vw', height: '100vh', bgcolor: 'rgba(0,0,0,0.7)', zIndex: 10, display: status ? 'flex' : 'none', alignItems: 'center', justifyContent: 'center', flexDirection: 'column' }}>
      <CircularProgress size={80} sx={{ color: '#00ffe7', mb: 3 }} />
      <Typography variant="h4" sx={{ color: '#00ffe7', fontFamily: 'Orbitron', mb: 2 }}>
        Authenticating Face...
      </Typography>
      <Typography variant="body1" sx={{ color: '#fff' }}>
        Please look at the camera for secure access.
      </Typography>
    </Box>
  );
}
