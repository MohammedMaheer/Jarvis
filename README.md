# J.A.R.V.I.S: Advanced AI Desktop Assistant

![JARVIS HUD](jarvis.jpg)

## Overview
J.A.R.V.I.S is an advanced AI assistant for macOS, inspired by the Marvel Cinematic Universe's JARVIS. It features:
- Voice control (JARVIS/FRIDAY voices)
- PyQt5-based animated desktop overlay (arc reactor HUD)
- Real-time system status, sound-reactive visuals
- **Multi-factor authentication:** Face and voiceprint required at startup
- Smart intent detection, multi-modal input
- Local LLM (Ollama) and API fallback (Perplexity)
- Productivity, system control, fun/knowledge, personalization

## Recent Updates (September 2025)
- Improved speech concurrency: Only one TTS process runs at a time, preventing overlapping voices.
- Echo cancellation: JARVIS ignores its own TTS output to avoid self-recognition and accidental triggers.
- Face authentication now runs only once at startup (no double prompt).
- Workspace cleanup: Removed unnecessary cache, compiled, and environment folders for a streamlined setup.
- Echo cancellation logic is now consistent across all modules.

## Features
- **HUD Overlay**: Glassy, animated, sound-reactive, never overlays the central arc reactor
- **Voice & UI**: Dynamic voice switching, non-blocking feedback, multi-turn dialogue
- **Authentication**: Legit facial feature detection, multi-user voiceprint, privacy controls
- **System Control**: Volume, battery, network, reminders, calendar, alarms, smart home
- **Knowledge & Fun**: Wikipedia, jokes, facts, quotes, trivia, math solver, spelling/grammar
- **Personalization**: User context, greeting, conversation history, adaptive responses
- **Offline/Local LLM**: Ollama integration, Perplexity API fallback
- **Speech Concurrency & Echo Cancellation**: Only one TTS process at a time; ignores its own speech for robust voice control.

## Installation
1. **Clone the repo:**
   ```sh
   git clone https://github.com/yourusername/J.A.R.V.I.S.git
   cd J.A.R.V.I.S-master
   ```
2. **Install Python dependencies:**
   ```sh
   pip install -r requirements.txt
   pip install numpy sounddevice librosa cv2 pyttsx3
   bash setup_macos.sh  # For macOS
   ```
3. **(Optional) Install Node.js dependencies for UI:**
   ```sh
   cd jarvis-ui
   npm install
   npm run start
   ```
4. **Run JARVIS:**
   ```sh
   python jarvis.py
   ```

### Workspace Cleanup
If you need a fresh start, you can safely delete cache and environment folders:
```sh
rm -rf __pycache__ jarvis-backend/__pycache__ .qodo node_modules .venv
```
Then reinstall dependencies as needed.

## Multi-Factor Authentication
JARVIS requires both face and voice authentication at startup. To set up your voiceprint:

- **Train your voiceprint:**
  ```sh
  python voice_auth_trainer.py train <your_username>
  ```
- **Authenticate your voice:**
  ```sh
  python voice_auth_trainer.py auth <your_username>
  ```
- **List all users:**
  ```sh
  python voice_auth_trainer.py list
  ```
- **Delete a user:**
  ```sh
  python voice_auth_trainer.py delete <your_username>
  ```
- **Set authentication threshold:**
  ```sh
  python voice_auth_trainer.py set-threshold <your_username> --threshold <value>
  ```

Face authentication uses your webcam and matches your face to the registered profile.

## Usage
- **Voice commands:** "Hey JARVIS, what's the weather?", "Set a reminder", "Switch to FRIDAY voice"
- **Overlay:** Launches automatically, shows system status, notifications, and responds to voice
- **Authentication:** Face and voiceprint required for startup and sensitive actions (face authentication only runs once at startup)
- **Personalization:** Greets user, adapts to context, remembers history
- **Speech Concurrency & Echo Cancellation:** Only one TTS process at a time; JARVIS ignores its own TTS output for reliable voice recognition.

## File Structure
- `jarvis.py` — Main assistant logic
- `jarvis_glyph_overlay.py` — HUD overlay (PyQt5)
- `helpers.py` — Utilities, system control, weather, etc.
- `personalization.py` — User context, greeting, history
- `face_recognition_module.py` — Face authentication
- `voice_auth_trainer.py` — Multi-user voiceprint authentication
- `perplexity_ai.py` — Perplexity API integration
- `Face-Recognition/` — Advanced face recognition assets
- `jarvis-ui/` — React UI (optional)

## Troubleshooting
- If you see missing package errors, ensure you are using the correct Python environment and have installed all dependencies.
- For webcam or microphone issues, check device permissions and drivers.
- For authentication failures, retrain your voiceprint or face profile.

## License
MIT License

---

For questions or support, open an issue.
