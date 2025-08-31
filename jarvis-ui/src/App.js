import React, { useState } from 'react';
import { Box, Typography, Paper } from '@mui/material';
import NeonCircle from './NeonCircle';
import HolographicAvatar from './components/HolographicAvatar';
import VoiceWaveform from './components/VoiceWaveform';
import StatusPanel from './components/StatusPanel';
import CommandDashboard from './components/CommandDashboard';
import SpeechRecognition, { useSpeechRecognition } from 'react-speech-recognition';
import axios from 'axios';
import ErrorBoundary from './components/ErrorBoundary';
import JarvisGlyph from './components/JarvisGlyph';

function isValidReactChild(child) {
  if (child === null || child === undefined) return true;
  if (typeof child === 'string' || typeof child === 'number') return true;
  if (Array.isArray(child)) return child.every(isValidReactChild);
  if (child.$$typeof) return true; // React element
  return false;
}

function validateChildren(label, children) {
  if (!isValidReactChild(children)) {
    console.error(`Invalid React child detected in ${label}:`, children);
  }
}

function App() {
  const [response, setResponse] = useState('');
  const [listening, setListening] = useState(false);
  const [user, setUser] = useState('');
  const [weather, setWeather] = useState('');
  const [news, setNews] = useState('');
  const [system, setSystem] = useState('OK');
  const [loadingResponse, setLoadingResponse] = useState(false);
  const [errorResponse, setErrorResponse] = useState(null);
  const { transcript, resetTranscript } = useSpeechRecognition();

  const handleVoiceCommand = async () => {
    setListening(true);
    SpeechRecognition.startListening({ continuous: true });
  };

  const handleStop = async () => {
    SpeechRecognition.stopListening();
    setListening(false);
    if (transcript) {
      setLoadingResponse(true);
      setErrorResponse(null);
      try {
        const res = await axios.post('http://localhost:5000/api/query', { query: transcript });
        setResponse(res.data.response);
        if (res.data.user) setUser(sanitize(res.data.user));
        if (res.data.weather) setWeather(sanitize(res.data.weather));
        if (res.data.news) setNews(sanitize(res.data.news));
        if (res.data.system) setSystem(sanitize(res.data.system));
      } catch (err) {
        setErrorResponse('Error connecting to JARVIS backend.');
        setResponse('');
      }
      setLoadingResponse(false);
      resetTranscript();
    }
  };

  const handleCommand = async (cmd) => {
    setLoadingResponse(true);
    setErrorResponse(null);
    try {
      const res = await axios.post('http://localhost:5000/api/command', { command: cmd });
      setResponse(res.data.response);
      if (res.data.user) setUser(sanitize(res.data.user));
      if (res.data.weather) setWeather(sanitize(res.data.weather));
      if (res.data.news) setNews(sanitize(res.data.news));
      if (res.data.system) setSystem(sanitize(res.data.system));
    } catch (err) {
      setErrorResponse('Error connecting to JARVIS backend.');
      setResponse('');
    }
    setLoadingResponse(false);
  };

  const sanitize = (val, fallback = '') => {
    if (val === null || val === undefined) return fallback;
    if (typeof val === 'string' || typeof val === 'number') return val;
    // React element detection (for objects and arrays)
    if (val && typeof val === 'object') {
      if (val.$$typeof) return '[React Element]';
      if (Array.isArray(val)) {
        // If array contains React elements, return a string
        if (val.some(item => item && item.$$typeof)) return '[Array of React Elements]';
        // If array contains only strings/numbers, join them
        if (val.every(item => typeof item === 'string' || typeof item === 'number')) return val.join(', ');
        // Otherwise, stringify
        return JSON.stringify(val);
      }
      // If plain object, stringify
      return JSON.stringify(val);
    }
    return fallback;
  };

  // Debug log for StatusPanel props
  console.log('StatusPanel props:');
  console.dir({ user, weather, news, system });
  try {
    console.log('user:', JSON.stringify(user));
  } catch (e) {
    console.log('user: [Unserializable]', e);
  }
  try {
    console.log('weather:', JSON.stringify(weather));
  } catch (e) {
    console.log('weather: [Unserializable]', e);
  }
  try {
    console.log('news:', JSON.stringify(news));
  } catch (e) {
    console.log('news: [Unserializable]', e);
  }
  try {
    console.log('system:', JSON.stringify(system));
  } catch (e) {
    console.log('system: [Unserializable]', e);
  }

  // Ultra-detailed logging for StatusPanel props
  const logPropDetails = (label, value) => {
    try {
      console.log(`${label}:`, value);
      if (value && typeof value === 'object') {
        if (Array.isArray(value)) {
          value.forEach((v, i) => {
            console.log(`${label}[${i}]:`, v);
            if (v && typeof v === 'object') {
              console.dir(v);
            }
          });
        } else {
          Object.keys(value).forEach(k => {
            console.log(`${label}.${k}:`, value[k]);
            if (value[k] && typeof value[k] === 'object') {
              console.dir(value[k]);
            }
          });
        }
      }
      if (value && value.$$typeof) {
        console.warn(`${label} contains a React element!`, value);
      }
    } catch (e) {
      console.error(`Error logging ${label}:`, e);
    }
  };

  logPropDetails('user', user);
  logPropDetails('weather', weather);
  logPropDetails('news', news);
  logPropDetails('system', system);

  // Validate all top-level children before rendering
  validateChildren('App render', [
    <NeonCircle key="neon" />,
    <HolographicAvatar key="avatar" />,
    <VoiceWaveform key="waveform" listening={listening} />,
    <Paper key="main" elevation={24} sx={{ p: 4, bgcolor: 'rgba(20,30,40,0.95)', borderRadius: 12, boxShadow: '0 0 60px #00ffe7', zIndex: 1, minWidth: 400, maxWidth: 600, backdropFilter: 'blur(8px)' }}>
      <Typography variant="h2" sx={{ fontFamily: 'Orbitron', color: '#00ffe7', mb: 2, textShadow: '0 0 20px #00ffe7' }}>
        J.A.R.V.I.S
      </Typography>
      <Typography variant="body1" sx={{ color: '#fff', mb: 2, fontSize: 18, textShadow: '0 0 8px #00ffe7' }}>
        {listening ? 'Listening...' : 'Press the button and speak your command.'}
      </Typography>
      <ErrorBoundary>
        <StatusPanel
          user={user}
          weather={weather}
          news={news}
          system={system}
        />
      </ErrorBoundary>
      <CommandDashboard onCommand={handleCommand} />
      <Box sx={{ mt: 3 }}>
        {loadingResponse ? (
          <Typography variant="body2" sx={{ color: '#00ffe7', fontSize: 16, textShadow: '0 0 8px #00ffe7' }}>
            Loading response...
          </Typography>
        ) : errorResponse ? (
          <Typography variant="body2" sx={{ color: '#ff4081', fontSize: 16, textShadow: '0 0 8px #ff4081' }}>
            {errorResponse}
          </Typography>
        ) : (
          <Typography variant="body2" sx={{ color: '#00ffe7', fontSize: 16, textShadow: '0 0 8px #00ffe7' }}>
            {response}
          </Typography>
        )}
      </Box>
      <Box sx={{ mt: 2, display: 'flex', gap: 2, justifyContent: 'center' }}>
        <button onClick={handleVoiceCommand} disabled={listening} style={{ marginRight: 10, background: '#00ffe7', color: '#222', fontWeight: 'bold', borderRadius: 8, padding: '12px 28px', boxShadow: '0 0 30px #00ffe7', border: 'none', fontSize: 18 }}>Start Listening</button>
        <button onClick={handleStop} disabled={!listening} style={{ background: 'transparent', color: '#00ffe7', border: '2px solid #00ffe7', fontWeight: 'bold', borderRadius: 8, padding: '12px 28px', marginLeft: 10, fontSize: 18 }}>Stop & Send</button>
      </Box>
    </Paper>
  ]);

  // Diagnostic: log what is being returned from App
  console.log('App render return value:', (
    <Box sx={{ height: '100vh', width: '100vw', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', position: 'relative' }}>
      <NeonCircle />
      <HolographicAvatar />
      <VoiceWaveform listening={listening} />
      <JarvisGlyph speaking={loadingResponse} listening={listening} />
      <Paper elevation={24} sx={{ p: 4, bgcolor: 'rgba(20,30,40,0.95)', borderRadius: 12, boxShadow: '0 0 60px #00ffe7', zIndex: 1, minWidth: 400, maxWidth: 600, backdropFilter: 'blur(8px)' }}>
        <Typography variant="h2" sx={{ fontFamily: 'Orbitron', color: '#00ffe7', mb: 2, textShadow: '0 0 20px #00ffe7' }}>
          J.A.R.V.I.S
        </Typography>
        <Typography variant="body1" sx={{ color: '#fff', mb: 2, fontSize: 18, textShadow: '0 0 8px #00ffe7' }}>
          {listening ? 'Listening...' : 'Press the button and speak your command.'}
        </Typography>
        <ErrorBoundary>
          <StatusPanel
            user={user}
            weather={weather}
            news={news}
            system={system}
          />
        </ErrorBoundary>
        <CommandDashboard onCommand={handleCommand} />
        <Box sx={{ mt: 3 }}>
          {loadingResponse ? (
            <Typography variant="body2" sx={{ color: '#00ffe7', fontSize: 16, textShadow: '0 0 8px #00ffe7' }}>
              Loading response...
            </Typography>
          ) : errorResponse ? (
            <Typography variant="body2" sx={{ color: '#ff4081', fontSize: 16, textShadow: '0 0 8px #ff4081' }}>
              {errorResponse}
            </Typography>
          ) : (
            <Typography variant="body2" sx={{ color: '#00ffe7', fontSize: 16, textShadow: '0 0 8px #00ffe7' }}>
              {response}
            </Typography>
          )}
        </Box>
        <Box sx={{ mt: 2, display: 'flex', gap: 2, justifyContent: 'center' }}>
          <button onClick={handleVoiceCommand} disabled={listening} style={{ marginRight: 10, background: '#00ffe7', color: '#222', fontWeight: 'bold', borderRadius: 8, padding: '12px 28px', boxShadow: '0 0 30px #00ffe7', border: 'none', fontSize: 18 }}>Start Listening</button>
          <button onClick={handleStop} disabled={!listening} style={{ background: 'transparent', color: '#00ffe7', border: '2px solid #00ffe7', fontWeight: 'bold', borderRadius: 8, padding: '12px 28px', marginLeft: 10, fontSize: 18 }}>Stop & Send</button>
        </Box>
      </Paper>
    </Box>
  ));

  return (
    <Box sx={{ height: '100vh', width: '100vw', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', position: 'relative' }}>
      <NeonCircle />
      <HolographicAvatar />
      <VoiceWaveform listening={listening} />
      <JarvisGlyph speaking={loadingResponse} listening={listening} />
      <Paper elevation={24} sx={{ p: 4, bgcolor: 'rgba(20,30,40,0.95)', borderRadius: 12, boxShadow: '0 0 60px #00ffe7', zIndex: 1, minWidth: 400, maxWidth: 600, backdropFilter: 'blur(8px)' }}>
        <Typography variant="h2" sx={{ fontFamily: 'Orbitron', color: '#00ffe7', mb: 2, textShadow: '0 0 20px #00ffe7' }}>
          J.A.R.V.I.S
        </Typography>
        <Typography variant="body1" sx={{ color: '#fff', mb: 2, fontSize: 18, textShadow: '0 0 8px #00ffe7' }}>
          {listening ? 'Listening...' : 'Press the button and speak your command.'}
        </Typography>
        <ErrorBoundary>
          <StatusPanel
            user={user}
            weather={weather}
            news={news}
            system={system}
          />
        </ErrorBoundary>
        <CommandDashboard onCommand={handleCommand} />
        <Box sx={{ mt: 3 }}>
          {loadingResponse ? (
            <Typography variant="body2" sx={{ color: '#00ffe7', fontSize: 16, textShadow: '0 0 8px #00ffe7' }}>
              Loading response...
            </Typography>
          ) : errorResponse ? (
            <Typography variant="body2" sx={{ color: '#ff4081', fontSize: 16, textShadow: '0 0 8px #ff4081' }}>
              {errorResponse}
            </Typography>
          ) : (
            <Typography variant="body2" sx={{ color: '#00ffe7', fontSize: 16, textShadow: '0 0 8px #00ffe7' }}>
              {response}
            </Typography>
          )}
        </Box>
        <Box sx={{ mt: 2, display: 'flex', gap: 2, justifyContent: 'center' }}>
          <button onClick={handleVoiceCommand} disabled={listening} style={{ marginRight: 10, background: '#00ffe7', color: '#222', fontWeight: 'bold', borderRadius: 8, padding: '12px 28px', boxShadow: '0 0 30px #00ffe7', border: 'none', fontSize: 18 }}>Start Listening</button>
          <button onClick={handleStop} disabled={!listening} style={{ background: 'transparent', color: '#00ffe7', border: '2px solid #00ffe7', fontWeight: 'bold', borderRadius: 8, padding: '12px 28px', marginLeft: 10, fontSize: 18 }}>Stop & Send</button>
        </Box>
      </Paper>
    </Box>
  );
}

export default App;
