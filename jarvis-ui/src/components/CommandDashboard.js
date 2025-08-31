import React from 'react';
import { Box, Button, Typography } from '@mui/material';

const commands = [
  { label: 'Weather', action: 'weather' },
  { label: 'News', action: 'news' },
  { label: 'YouTube', action: 'youtube' },
  { label: 'System Stats', action: 'system' },
  { label: 'Perplexity AI', action: 'ai' },
];

export default function CommandDashboard({ onCommand }) {
  return (
    <Box sx={{ display: 'flex', gap: 2, mt: 3, justifyContent: 'center' }}>
      {commands.map(cmd => (
        <Button key={cmd.action} variant="contained" sx={{ bgcolor: '#00ffe7', color: '#222', fontWeight: 'bold', boxShadow: '0 0 10px #00ffe7' }} onClick={() => onCommand(cmd.action)}>
          {cmd.label}
        </Button>
      ))}
    </Box>
  );
}
