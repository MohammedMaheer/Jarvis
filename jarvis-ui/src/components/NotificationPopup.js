import React from 'react';
import { Snackbar, Alert } from '@mui/material';

export default function NotificationPopup({ open, message, severity, onClose }) {
  return (
    <Snackbar open={open} autoHideDuration={4000} onClose={onClose} anchorOrigin={{ vertical: 'top', horizontal: 'center' }}>
      <Alert onClose={onClose} severity={severity || 'info'} sx={{ width: '100%', bgcolor: '#222', color: '#00ffe7', border: '2px solid #00ffe7', fontFamily: 'Orbitron' }}>
        {message}
      </Alert>
    </Snackbar>
  );
}
