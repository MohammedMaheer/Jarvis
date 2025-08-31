import React from 'react';
import { Paper, Typography } from '@mui/material';

export default function PersonalizationPanel({ profile }) {
  return (
    <Paper elevation={8} sx={{ p: 2, bgcolor: 'rgba(20,30,40,0.85)', borderRadius: 4, boxShadow: '0 0 20px #00ffe7', mt: 2, zIndex: 1 }}>
      <Typography variant="h6" sx={{ color: '#00ffe7', fontFamily: 'Orbitron' }}>Personalization</Typography>
      <Typography variant="body2" sx={{ color: '#fff' }}>{profile ? JSON.stringify(profile) : 'No profile loaded.'}</Typography>
    </Paper>
  );
}
