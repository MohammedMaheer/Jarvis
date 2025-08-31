def safe_import(module_name):
    import importlib
    try:
        return importlib.import_module(module_name)
    except ImportError:
        print(f"[Import] {module_name} not available.")
        return None

pyttsx3 = safe_import('pyttsx3')
pyautogui = safe_import('pyautogui')
psutil = safe_import('psutil')
pyjokes = safe_import('pyjokes')
sr = safe_import('speech_recognition')
json_mod = safe_import('json')
requests = safe_import('requests')
geocoder = safe_import('geocoder')

from difflib import get_close_matches
import subprocess
import sys
import os
import threading


# Initialize text-to-speech engine with enhanced error handling
try:
    if pyttsx3:
        engine = pyttsx3.init()
        voices = engine.getProperty('voices')
        if voices:
            # Print available voices for reference
            print("Available pyttsx3 voices:")
            for idx, voice in enumerate(voices):
                print(f"  [{idx}] {voice.id} - {voice.name} ({voice.languages})")
            # Set preferred JARVIS-like voice by user selection
            preferred_voice_idx = 113  # User selected index
            if 0 <= preferred_voice_idx < len(voices):
                preferred_voice = voices[preferred_voice_idx].id
            else:
                preferred_voice = voices[0].id
            engine.setProperty('voice', preferred_voice)
            print(f"[SmartTTS] Using pyttsx3 voice: {preferred_voice}")
        
        # Optimize speech settings
        rate = engine.getProperty('rate')
        engine.setProperty('rate', max(150, rate - 50))  # Slower, more natural
        
        volume = engine.getProperty('volume')
        engine.setProperty('volume', min(1.0, volume + 0.1))  # Slightly louder
        
        print("Text-to-speech initialized successfully")
    
    else:
        engine = None
except Exception as e:
    print(f"Warning: Text-to-speech initialization failed: {e}")
    print("Will use fallback speech methods.")
    engine = None

if geocoder:
    g = geocoder.ip('me')
else:
    g = None
try:
    if json_mod:
        with open('data.json') as f:
            data = json_mod.load(f)
    else:
        data = {"users": [], "settings": {}, "history": []}
        print("Warning: json module not available. Initialized with default structure.")
except (FileNotFoundError, Exception):
    data = {"users": [], "settings": {}, "history": []}
    print("Warning: data.json missing or malformed. Initialized with default structure.")

_speech_lock = threading.Lock()

def stop_speech():
    """Stop any ongoing speech (macOS only)."""
    if sys.platform == "darwin":
        try:
            subprocess.run(["killall", "say"], check=False)
        except Exception as e:
            print(f"[SmartTTS] Failed to stop speech: {e}")


def speak(audio, voice=None, emotion=None, accent=None) -> None:
    """Advanced TTS: switch voice, accent, and emotional tone dynamically. Prevent overlapping speech."""
    if not audio or not audio.strip():
        print("[SmartTTS] No audio to speak.")
        return
    audio = audio.strip()
    print(f"[SmartTTS] Attempting to speak: '{audio}'")
    with _speech_lock:
        stop_speech()  # Interrupt any ongoing speech
        # Voice selection logic
        env_voice = os.environ.get('JARVIS_VOICE', '').strip().upper()
        if voice:
            env_voice = voice.strip().upper()
        accent_map = {
            'british': 'Daniel',
            'american': 'Alex',
            'female': 'Samantha',
            'male': 'Alex',
            'friday': 'Samantha',
            'jarvis': 'Alex'
        }
        emotion_map = {
            'calm': '-r 150',
            'excited': '-r 220',
            'serious': '-r 180',
            'default': '-r 180'
        }
        if sys.platform == "darwin":
            try:
                if env_voice == 'FRIDAY' or (voice and voice.lower() == 'friday'):
                    preferred_voice = accent_map['friday']
                elif env_voice == 'JARVIS' or (voice and voice.lower() == 'jarvis'):
                    preferred_voice = accent_map['jarvis']
                elif accent and accent.lower() in accent_map:
                    preferred_voice = accent_map[accent.lower()]
                else:
                    preferred_voice = 'Alex'
                rate_flag = emotion_map.get(emotion, emotion_map['default']) if emotion else emotion_map['default']
                print(f"[SmartTTS] Using macOS 'say' with voice: {preferred_voice}, emotion: {emotion}, accent: {accent}")
                subprocess.run([
                    'say',
                    '-v', preferred_voice,
                    *rate_flag.split(),
                    audio
                ], check=True, timeout=30)
                print("[SmartTTS] macOS 'say' playback successful.")
                return
            except subprocess.TimeoutExpired:
                print("[SmartTTS] Speech timeout - text too long")
            except Exception as e:
                print(f"[SmartTTS] macOS say command failed: {e}")
        print("\n" + "="*50)
        print(f"🎤 JARVIS: {audio}")
        print("="*50 + "\n")


def speak_async(audio) -> None:
    """Speak text asynchronously without blocking, with debug logging. Prevent overlapping speech."""
    print(f"[SmartTTS] speak_async called for: '{audio}'")
    thread = threading.Thread(target=speak, args=(audio,))
    thread.daemon = True
    thread.start()

def set_speech_rate(rate: int) -> bool:
    """Set speech rate (words per minute)"""
    if engine:
        try:
            engine.setProperty('rate', rate)
            return True
        except:
            pass
    return False

def set_speech_volume(volume: float) -> bool:
    """Set speech volume (0.0 to 1.0)"""
    if engine:
        try:
            engine.setProperty('volume', max(0.0, min(1.0, volume)))
            return True
        except:
            pass
    return False

def get_available_voices() -> list:
    if engine:
        try:
            voices = engine.getProperty('voices')
            return [(voice.id, voice.name) for voice in voices] if voices else []
        except:
            pass
    return []

def set_voice(voice_id: str) -> bool:
    """Set specific voice by ID"""
    if engine:
        try:
            engine.setProperty('voice', voice_id)
            return True
        except:
            pass
    return False

def screenshot() -> None:
    if pyautogui:
        img = pyautogui.screenshot()
        img.save('path of folder you want to save/screenshot.png')
    else:
        print("pyautogui not available. Cannot take screenshot.")

def cpu() -> None:
    if psutil:
        usage = str(psutil.cpu_percent())
        speak("CPU is at"+usage)
        battery = psutil.sensors_battery()
        if battery:
            speak("battery is at")
            speak(battery.percent)
        else:
            speak("Battery info not available.")
    else:
        speak("psutil not available. Cannot get CPU info.")

def joke() -> None:
    if pyjokes:
        for i in range(5):
            speak(pyjokes.get_jokes()[i])
    else:
        speak("pyjokes not available. Cannot tell jokes.")

def takeCommand() -> str:
    if sr:
        r = sr.Recognizer()
        with sr.Microphone() as source:
            print('Listening...')
            r.pause_threshold = 1
            r.energy_threshold = 494
            r.adjust_for_ambient_noise(source, duration=1.5)
            audio = r.listen(source)
        try:
            print('Recognizing..')
            query = r.recognize_google(audio, language='en-in')
            print(f'User said: {query}\n')
        except Exception as e:
            print('Say that again please...')
            return 'None'
        return query
    else:
        print("SpeechRecognition not available. Cannot take command.")
        return 'None'

def weather():
    try:
        api_url = "https://fcc-weather-api.glitch.me/api/current?lat=" + \
            str(g.latlng[0]) + "&lon=" + str(g.latlng[1])

        data = requests.get(api_url, timeout=10)
        
        if data.status_code != 200:
            speak("Weather service is not available right now")
            return
            
        data_json = data.json()
        
        if data_json.get('cod') == 200:
            main = data_json['main']
            wind = data_json['wind']
            weather_desc = data_json['weather'][0]
            speak(f"Current location is {data_json['name']}, {data_json['sys']['country']}")
            speak(f"Temperature is {main['temp']} degrees celsius")
            speak(f"Weather description: {weather_desc['description']}")
            speak(f"Wind speed is {wind['speed']} meters per second")
        else:
            speak("Unable to get weather information")
    except Exception as e:
        print(f"Weather API error: {e}")
        speak("Sorry, I cannot get weather information right now")
        speak('weather type ' + weather_desc['main'])
        speak('Wind speed is ' + str(wind['speed']) + ' metre per second')
        speak('Temperature: ' + str(main['temp']) + 'degree celcius')
        speak('Humidity is ' + str(main['humidity']))


def translate(word):
    word = word.lower()
    if word in data:
        speak(data[word])
    elif len(get_close_matches(word, data.keys())) > 0:
        x = get_close_matches(word, data.keys())[0]
        speak('Did you mean ' + x +
              ' instead,  respond with Yes or No.')
        ans = takeCommand().lower()
        if 'yes' in ans:
            speak(data[x])
        elif 'no' in ans:
            speak("Word doesn't exist. Please make sure you spelled it correctly.")
        else:
            speak("We didn't understand your entry.")

    else:
        speak("Word doesn't exist. Please double check it.")

def speak_with_interrupt(audio, voice=None, emotion=None, accent=None, listen_timeout=2) -> None:
    """Speak output, pause if voice detected during playback, listen, then continue or resume. Prevent overlapping speech."""
    import threading
    import time
    interrupted = [False]
    result = [None]
    def listen_during_speak():
        # Listen for voice during output
        if sr:
            r = sr.Recognizer()
            with sr.Microphone() as source:
                print('[SmartTTS] Listening for interruption...')
                r.adjust_for_ambient_noise(source, duration=0.5)
                try:
                    audio_data = r.listen(source, timeout=listen_timeout, phrase_time_limit=listen_timeout)
                    print('[SmartTTS] Interruption detected, recognizing...')
                    query = r.recognize_google(audio_data, language='en-in')
                    print(f'[SmartTTS] Interrupt query: {query}')
                    interrupted[0] = True
                    result[0] = query
                except Exception as e:
                    print('[SmartTTS] No valid interruption, continuing output.')
        else:
            print('[SmartTTS] SpeechRecognition not available for interruption.')
    listen_thread = threading.Thread(target=listen_during_speak)
    listen_thread.daemon = True
    listen_thread.start()
    speak(audio, voice=voice, emotion=emotion, accent=accent)
    listen_thread.join(timeout=listen_timeout+1)
    if interrupted[0] and result[0] and result[0].lower() != 'none':
        print(f'[SmartTTS] Paused for user input: {result[0]}')
    else:
        print('[SmartTTS] No interruption, output complete.')

LAST_TTS_OUTPUT = None

def speak_with_echo_tracking(text, *args, **kwargs):
    global LAST_TTS_OUTPUT
    LAST_TTS_OUTPUT = text.strip().lower() if text else None
    speak(text, *args, **kwargs)
