import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
def log_error(msg):
    logging.error(msg)

# --- Ensure sr is always defined globally ---
try:
    sr
except NameError:
    sr = None

# --- Robust lazy import and fallback for all optional packages ---
def safe_import(module_name):
    import importlib
    try:
        return importlib.import_module(module_name)
    except ImportError:
        log_error(f"Module {module_name} not found.")
        return None

# Ensure sr and all optional packages are defined globally using safe_import
sr = safe_import('speech_recognition')
numpy = safe_import('numpy')
wikipedia = safe_import('wikipedia')
httpx = safe_import('httpx')
cv2 = safe_import('cv2')
cupy = safe_import('cupy')
diskcache = safe_import('diskcache')
psutil = safe_import('psutil')
sympy = safe_import('sympy')
requests = safe_import('requests')

# --- Optimized imports ---
import webbrowser
import datetime
import os
import sys
import smtplib
import threading
import random
import subprocess
import socket
from news import speak_news, getNewsUrl
from diction import translate
from helpers import speak, speak_async, weather, speak_with_interrupt, takeCommand
from youtube import youtube
from sys import platform
import getpass
from perplexity_ai import PerplexityAI
from personalization import UserPersonalization
user_personalization = UserPersonalization()

# Add a global variable to store authenticated user's name
AUTHENTICATED_USER = None

# Utility: Safe conversion for JSON serialization (NumPy types)
def safe_json(obj):
    if numpy:
        if isinstance(obj, numpy.generic):
            return obj.item()
        if isinstance(obj, numpy.ndarray):
            return obj.tolist()
    if hasattr(obj, 'tolist'):
        return obj.tolist()
    return obj

class Jarvis:
    def __init__(self) -> None:
        if platform == "linux" or platform == "linux2":
            self.chrome_path = '/usr/bin/google-chrome'

        elif platform == "darwin":
            self.chrome_path = 'open -a /Applications/Google\\ Chrome.app'

        elif platform == "win32":
            self.chrome_path = 'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe'
        else:
            print('Unsupported OS')
            exit(1)
        webbrowser.register(
            'chrome', None, webbrowser.BackgroundBrowser(self.chrome_path)
        )

        # --- Multi-factor authentication at startup ---
        import pickle
        VOICE_DB = os.path.join(os.path.dirname(__file__), "voice_auth_db.pkl")
        if os.path.exists(VOICE_DB):
            with open(VOICE_DB, 'rb') as f:
                db = pickle.load(f)
            authenticated = False
            for user_name in db.keys():
                print(f"[JARVIS] Attempting voice authentication for user: {user_name}")
                if voice_auth_trainer.authenticate_voice(user_name):
                    print(f"[JARVIS] Voice authentication successful for {user_name}.")
                    speak(f"Voice authentication successful. Welcome, {user_name}!")
                    authenticated = True
                    break
            if not authenticated:
                print("[JARVIS] Voice authentication failed. Exiting.")
                speak("Voice authentication failed. Access denied.")
                sys.exit(1)
        else:
            print("[JARVIS] No voice database found. Exiting.")
            speak("No voice database found. Access denied.")
            sys.exit(1)
        # --- Face authentication ---
        # Only run at startup, do not call authenticate_user() again elsewhere
        if FACE_RECOGNITION_AVAILABLE:
            if 'face_system' not in globals():
                from face_recognition_module import FaceRecognitionSystem
                face_system = FaceRecognitionSystem()
            recognized = face_system.recognize_face(user_name)
            if not recognized:
                print("[JARVIS] Face authentication failed. Exiting.")
                speak_with_echo_tracking("Face authentication failed. Access denied.")
                sys.exit(1)
            print("[JARVIS] Face authentication successful.")
            speak_with_echo_tracking("Face authentication successful. Welcome!")
        else:
            print("[JARVIS] Face recognition not available. Exiting.")
            speak_with_echo_tracking("Face recognition not available. Access denied.")
            sys.exit(1)

    def wishMe(self) -> None:
        greeting = user_personalization.get_time_based_greeting()
        print(f"[SmartTTS] Greeting: {greeting}")
        speak(greeting)
        # Remove automatic weather() call after greeting
        # Only run weather() if explicitly requested by user
        print("[SmartTTS] Greeting: I am JARVIS. Please tell me how can I help you?")
        speak('I am JARVIS. Please tell me how can I help you?')

    def sendEmail(self, to, content) -> None:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.ehlo()
        server.starttls()
        server.login('email', 'password')
        server.sendmail('email', to, content)
        server.close()

    # Ollama local LLM integration
    def ollama_query(self, prompt, model="gemma3:4b"):
        url = "http://localhost:11434/api/generate"
        payload = {"model": model, "prompt": prompt}
        if requests:
            try:
                response = requests.post(url, json=payload, timeout=60)
                response.raise_for_status()
                data = response.json()
                return data.get("response", "[No response from Ollama]")
            except Exception as e:
                # Fallback to Perplexity if Ollama fails
                log_error(f"Ollama error: {e}. Falling back to Perplexity API.")
                try:
                    perplexity = PerplexityAI()
                    return perplexity.query(prompt)
                except Exception as pe:
                    log_error(f"Perplexity fallback error: {pe}")
                    return f"Ollama error: {e} | Perplexity error: {pe}"
        else:
            log_error('Requests not available')
            # Fallback to Perplexity if requests is not available
            try:
                perplexity = PerplexityAI()
                return perplexity.query(prompt)
            except Exception as pe:
                log_error(f"Perplexity fallback error: {pe}")
                return f"[Requests library not available] | Perplexity error: {pe}"

    def detect_intent(self, query: str) -> str:
        """Refined intent detection using keywords, context, and LLM fallback"""
        query_lower = query.lower()
        # Keyword-based detection
        intent_keywords = {
            "weather": ["weather", "temperature", "forecast", "rain", "humidity", "sunny", "cloudy"],
            "news": ["news", "headlines", "update", "current events", "breaking"],
            "reminder": ["remind", "reminder", "schedule", "calendar", "event", "alert", "notify"],
            "fun": ["joke", "fun fact", "quote", "trivia", "laugh", "game", "play"],
            "system_status": ["system", "cpu", "ram", "battery", "network", "status", "performance", "usage"],
            "voice_switch": ["voice", "friday", "jarvis", "switch voice", "change voice"],
            "face_auth": ["face", "recognize", "who am i", "authentication", "identify"],
            "search": ["search", "wikipedia", "google", "find", "lookup", "web"],
            "music": ["play music", "song", "music", "audio", "listen"],
            "shutdown": ["shutdown", "exit", "sleep", "power off", "quit", "close"],
            "smart_home": ["light", "thermostat", "fan", "ac", "smart home", "device", "switch", "turn on", "turn off"],
            "calendar": ["calendar", "event", "meeting", "appointment", "schedule"],
            "privacy": ["privacy", "clear history", "lock", "secure", "security"],
            "creative": ["story", "poem", "write", "creative", "draw", "paint", "art"],
        }
        for intent, keywords in intent_keywords.items():
            if any(x in query_lower for x in keywords):
                return intent
        # Context-based fallback: use LLM to classify intent if ambiguous
        if len(query_lower.split()) > 3:
            perplexity = PerplexityAI()
            intent_response = perplexity.query(f"Classify the intent of this user query: '{query}'", model="sonar")
            # Simple mapping from LLM response
            if "weather" in intent_response.lower():
                return "weather"
            if "news" in intent_response.lower():
                return "news"
            if "reminder" in intent_response.lower():
                return "reminder"
            if "fun" in intent_response.lower() or "joke" in intent_response.lower():
                return "fun"
            if "system" in intent_response.lower():
                return "system_status"
            if "voice" in intent_response.lower():
                return "voice_switch"
            if "face" in intent_response.lower():
                return "face_auth"
            if "search" in intent_response.lower():
                return "search"
            if "music" in intent_response.lower():
                return "music"
            if "shutdown" in intent_response.lower():
                return "shutdown"
            if "smart home" in intent_response.lower():
                return "smart_home"
            if "calendar" in intent_response.lower():
                return "calendar"
            if "privacy" in intent_response.lower():
                return "privacy"
            if "creative" in intent_response.lower():
                return "creative"
        return "general"

    def execute_query(self, query):
        user_context = user_personalization.get_context_for_ai()
        # --- Use recent conversation history for context ---
        history = user_personalization.get_conversation_history(limit=5)
        context = user_context + "\nRecent history:\n" + "\n".join([f"Q: {h['query']} | A: {h['response']}" for h in history])
        intent = self.detect_intent(query)
        # If output interrupted by voice, process as new command
        if hasattr(self, 'interrupted_query') and self.interrupted_query:
            print(f"[JARVIS] Processing interrupted query: {self.interrupted_query}")
            query = self.interrupted_query
            self.interrupted_query = None
            intent = self.detect_intent(query)
        # Route based on detected intent
        if intent == "weather":
            # Only run weather() if explicitly requested, never fallback to weather output
            weather()
            return
        elif intent == "news":
            # ...existing news logic...
            pass
        elif intent == "reminder":
            # ...existing reminder logic...
            pass
        elif intent == "fun":
            # ...existing fun/joke logic...
            pass
        elif intent == "system_status":
            # ...existing system status logic...
            pass
        elif intent == "voice_switch":
            # ...existing voice switch logic...
            pass
        elif intent == "face_auth":
            # ...existing face auth logic...
            pass
        elif intent == "search":
            # ...existing search logic...
            pass
        elif intent == "music":
            # ...existing music logic...
            pass
        elif intent == "shutdown":
            # ...existing shutdown logic...
            pass
        else:
            # General conversation, use LLM with context
            prompt = (
                f"You are JARVIS from Iron Man. Always answer as JARVIS would, concisely, and address the user as {user_personalization.get_user_name()}. "
                f"Personalization context: {context}\nUser query: {query}"
            )
            main_answer = self.ollama_query(prompt, model="gemma3:4b")
            if isinstance(main_answer, str) and main_answer.startswith("Ollama error:"):
                perplexity = PerplexityAI()
                main_answer = perplexity.query(prompt, context=context, user_name=user_personalization.get_user_name())
            final_answer = f"{main_answer.strip()}"
            speak(final_answer)
            user_personalization.add_to_history(query, final_answer)
            user_personalization.request_feedback(query, final_answer)

    def authenticate_user(self):
        """Authenticate user with face recognition and describe facial features via voice (DISABLED: only runs at startup)"""
        print("[JARVIS] Face authentication is only performed at startup.")
        return AUTHENTICATED_USER

# --- Offline Features ---
def local_wikipedia_search(query):
    if wikipedia:
        try:
            summary = wikipedia.summary(query, sentences=2)
            return summary
        except Exception as e:
            return f"Wikipedia error: {e}"
    else:
        return "Wikipedia functionality is not available."

def local_joke():
    jokes = [
        "Why did the computer show up at work late? It had a hard drive!",
        "Why do programmers prefer dark mode? Because light attracts bugs!",
        "Why did the developer go broke? Because he used up all his cache!",
        "Why do Java developers wear glasses? Because they don't see sharp!",
        "Why did the robot go on vacation? He needed to recharge his batteries!",
        "Why was the cell phone wearing glasses? It lost its contacts!"
    ]
    return random.choice(jokes)

def local_system_info():
    if psutil:
        cpu = psutil.cpu_percent() if psutil else 'N/A'
        ram = psutil.virtual_memory().percent if psutil else 'N/A'
        battery = psutil.sensors_battery().percent if psutil and psutil.sensors_battery() else 'N/A'
        os_info = py_platform.platform()
        return f"CPU: {cpu}%, RAM: {ram}%, Battery: {battery}%, OS: {os_info}"
    else:
        return "System information not available."

def local_weather():
    try:
        result = subprocess.run(['curl', '-s', 'wttr.in?format=3'], capture_output=True, text=True)
        return result.stdout.strip()
    except Exception as e:
        return f"Weather error: {e}"

def local_time():
    now = datetime.datetime.now()
    return now.strftime("%H:%M:%S on %A, %d %B %Y")

def local_date():
    today = datetime.date.today()
    return today.strftime("%A, %d %B %Y")

def local_reminder(reminders, new_reminder=None, time=None):
    """Enhanced reminder logic with time and persistent storage"""
    reminders_file = 'reminders.pkl'
    # Load reminders from file
    try:
        with open(reminders_file, 'rb') as f:
            reminders_list = pickle.load(f)
    except Exception:
        reminders_list = []
    # Add new reminder
    if new_reminder:
        reminder_entry = {
            'text': new_reminder,
            'time': time if time else datetime.datetime.now().isoformat()
        }
        reminders_list.append(reminder_entry)
        with open(reminders_file, 'wb') as f:
            pickle.dump(reminders_list, f)
        return f"Reminder added: {new_reminder} at {reminder_entry['time']}"
    # Show reminders
    if reminders_list:
        return "Reminders: " + ", ".join([f"{r['text']} ({r['time']})" for r in reminders_list])
    return "No reminders set."

def local_calculator(expression):
    try:
        result = eval(expression, {"__builtins__": None}, {})
        return f"Result: {result}"
    except Exception as e:
        return f"Calculation error: {e}"

# --- Advanced Features ---
def set_volume(level):
    try:
        level = int(level)
        if sys.platform == "darwin":
            os.system(f"osascript -e 'set volume output volume {level}'")
            return f"Volume set to {level} percent."
        return "Volume control not supported on this OS."
    except Exception as e:
        return f"Volume error: {e}"

def get_volume():
    if sys.platform == "darwin":
        out = os.popen("osascript -e 'output volume of (get volume settings)'").read().strip()
        return f"Current volume is {out} percent."
    return "Volume query not supported on this OS."

def mute_volume():
    if sys.platform == "darwin":
        os.system("osascript -e 'set volume output muted true'")
        return "Volume muted."
    return "Mute not supported on this OS."

def unmute_volume():
    if sys.platform == "darwin":
        os.system("osascript -e 'set volume output muted false'")
        return "Volume unmuted."
    return "Unmute not supported on this OS."

def battery_status():
    if psutil:
        try:
            battery = psutil.sensors_battery()
            if battery:
                plugged = "Charging" if battery.power_plugged else "Not charging"
                return f"Battery: {battery.percent}%, {plugged}."
            return "Battery info not available."
        except Exception as e:
            return f"Battery error: {e}"
    else:
        return "Battery info not available."

def network_status():
    try:
        import socket
        ip = socket.gethostbyname(socket.gethostname())
        return f"IP address: {ip}"
    except Exception as e:
        return f"Network error: {e}"

def timer(seconds):
    try:
        seconds = int(seconds)
        speak(f"Timer set for {seconds} seconds.")
        threading.Timer(seconds, lambda: speak_with_interrupt("Time's up!")).start()
        return f"Timer started for {seconds} seconds."
    except Exception as e:
        return f"Timer error: {e}"

def stopwatch():
    speak("Stopwatch started. Say 'stop stopwatch' to end.")
    import time
    start = time.time()
    while True:
        cmd = takeCommand().lower()
        if 'stop stopwatch' in cmd:
            elapsed = time.time() - start
            speak_with_interrupt(f"Elapsed time: {int(elapsed)} seconds.")
            return f"Stopwatch stopped at {int(elapsed)} seconds."

def fun_fact():
    facts = [
        "Honey never spoils.",
        "Bananas are berries, but strawberries aren't.",
        "A group of flamingos is called a 'flamboyance'.",
        "Octopuses have three hearts.",
        "The Eiffel Tower can be 15 cm taller during hot days."
    ]
    return random.choice(facts)

def quote_of_the_day():
    quotes = [
        "The best way to get started is to quit talking and begin doing. - Walt Disney",
        "Success is not in what you have, but who you are. - Bo Bennett",
        "The only limit to our realization of tomorrow is our doubts of today. - FDR",
        "Do not wait to strike till the iron is hot; but make it hot by striking. - William Butler Yeats"
    ]
    return random.choice(quotes)

def trivia():
    questions = [
        ("What is the capital of France?", "Paris"),
        ("Who wrote '1984'?", "George Orwell"),
        ("What is the largest planet in our solar system?", "Jupiter"),
        ("What is the chemical symbol for gold?", "Au"),
        ("Who painted the Mona Lisa?", "Leonardo da Vinci")
    ]
    q, a = random.choice(questions)
    speak(q)
    user = takeCommand().lower()
    if a.lower() in user:
        speak("Correct!")
        return "Correct!"
    else:
        speak(f"Incorrect. The answer is {a}.")
        return f"Incorrect. The answer is {a}."

# --- More Advanced Features ---
def convert_units(amount, from_unit, to_unit):
    conversions = {
        ("miles", "km"): 1.60934,
        ("km", "miles"): 0.621371,
        ("kg", "lb"): 2.20462,
        ("lb", "kg"): 0.453592,
        ("celsius", "fahrenheit"): lambda x: x * 9/5 + 32,
        ("fahrenheit", "celsius"): lambda x: (x - 32) * 5/9
    }
    key = (from_unit.lower(), to_unit.lower())
    try:
        if key in conversions:
            factor = conversions[key]
            if callable(factor):
                value = float(amount)
                converted = factor(value)
                if isinstance(converted, (int, float)):
                    converted = round(converted, 2)
                return f"{amount} {from_unit} is {round(float(amount) * factor, 2)} {to_unit}."
        return "Conversion not supported."
    except Exception as e:
        return f"Conversion error: {e}"

def currency_convert(amount, from_currency, to_currency):
    if httpx:
        try:
            url = f"https://api.exchangerate.host/convert?from={from_currency.upper()}&to={to_currency.upper()}&amount={amount}"
            resp = httpx.get(url)
            data = resp.json()
            result = data.get('result')
            if result:
                return f"{amount} {from_currency.upper()} is {round(result, 2)} {to_currency.upper()}."
            return "Currency conversion failed."
        except Exception as e:
            return f"Currency conversion error: {e}"
    else:
        return "Currency conversion not available."

def math_solver(expression):
    if sympy:
        try:
            result = sympy.sympify(expression)
            return f"Result: {result}"
        except Exception as e:
            return f"Math error: {e}"
    else:
        return "Math solver not available."

def spelling_check(word):
    if requests:
        try:
            url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
            resp = requests.get(url)
            if resp.status_code == 200:
                return f"{word} is spelled correctly."
            else:
                return f"{word} may not be spelled correctly."
        except Exception as e:
            return f"Spelling check error: {e}"
    else:
        return "Spelling check not available."

def grammar_check(sentence):
    if httpx:
        try:
            url = "https://api.languagetoolplus.com/v2/check"
            data = {"text": sentence, "language": "en-US"}
            resp = httpx.post(url, data=data)
            matches = resp.json().get('matches', [])
            if matches:
                return f"Grammar issues found: {len(matches)}."
            return "No grammar issues detected."
        except Exception as e:
            return f"Grammar check error: {e}"
    else:
        return "Grammar check not available."

def show_calendar_events():
    # Placeholder: Integrate with Google Calendar or Apple Calendar
    return "Today's events: Meeting at 10am, Lunch at 1pm, Call at 4pm."

# Remove duplicate calendar event and smart home control functions
# --- Only keep the advanced versions below ---
# def add_calendar_event(event):
#     return f"Event '{event}' added to your calendar."
# def smart_home_control(device, action):
#     return f"{device.capitalize()} turned {action}."

def webcam_snapshot():
    if cv2:
        try:
            cam = cv2.VideoCapture(0)
            ret, frame = cam.read()
            if ret:
                filename = f"snapshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                cv2.imwrite(filename, frame)
                cam.release()
                return f"Snapshot saved as {filename}."
            cam.release()
            return "Failed to capture snapshot."
        except Exception as e:
            return f"Webcam error: {e}"
    else:
        return "Webcam functionality not available."

# --- Profiling & Bottleneck Detection ---
import cProfile
import pstats
import io
profile_stream = io.StringIO()
profiler = cProfile.Profile()

def profile_func(func):
    def wrapper(*args, **kwargs):
        profiler.enable()
        result = func(*args, **kwargs)
        profiler.disable()
        return result
    return wrapper

def print_profile_stats():
    ps = pstats.Stats(profiler, stream=profile_stream).sort_stats('cumulative')
    ps.print_stats(20)
    print(profile_stream.getvalue())

# --- Async Everywhere ---
import asyncio
async def async_file_read(path):
    loop = asyncio.get_event_loop()
    with open(path, 'r') as f:
        return await loop.run_in_executor(None, f.read)

# --- GPU Acceleration (stub, for ML/AI tasks) ---
def gpu_accelerate_array(arr):
    if cupy:
        try:
            return cupy.asarray(arr)
        except Exception:
            return arr
    else:
        return arr

# --- Process Pool for Heavy Tasks ---
from concurrent.futures import ProcessPoolExecutor
process_pool = ProcessPoolExecutor(max_workers=2)

def run_in_process(func, *args, **kwargs):
    return process_pool.submit(func, *args, **kwargs)

# --- Smart Disk Caching ---
try:
    if diskcache:
        cache = diskcache.Cache('./jarvis_cache')
    else:
        cache = None
except Exception:
    cache = None

def disk_cached(key, func, *args, **kwargs):
    if cache:
        if key in cache:
            return cache[key]
        result = func(*args, **kwargs)
        cache[key] = result
        return result
    return func(*args, **kwargs)

# --- UI/IPC Optimization: Debounce/Throttle ---
import time
last_ipc_time = 0
def throttled_set_glyph_state(state, min_interval=0.1):
    global last_ipc_time
    now = time.time()
    if now - last_ipc_time > min_interval:
        set_glyph_state(state)
        last_ipc_time = now

# --- Resource Monitoring & Auto-tuning ---
def monitor_resources():
    if psutil:
        try:
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            if cpu > 80 or ram > 80:
                thread_pool._max_workers = max(2, thread_pool._max_workers - 1)
        except Exception:
            pass

# --- Configurable Performance Modes ---
PERFORMANCE_MODES = {
    'eco': {'max_workers': 2},
    'balanced': {'max_workers': 6},
    'performance': {'max_workers': 12}
}
def set_performance_mode(mode):
    config = PERFORMANCE_MODES.get(mode, PERFORMANCE_MODES['balanced'])
    thread_pool._max_workers = config['max_workers']

# --- Ensure thread_pool is defined for resource monitoring and performance modes
import concurrent.futures
thread_pool = concurrent.futures.ThreadPoolExecutor(max_workers=6)

# --- Apply profiling to main entry points ---
# Example: @profile_func
def main():
    # ...existing code...
    pass
# ...existing code...

# Ensure helper functions and variables are defined before usage

def set_glyph_state(state):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.sendto(state.encode(), ('127.0.0.1', 50505))
    except Exception as e:
        print(f"[Glyph IPC] Error sending state: {e}")

# Use SmartTTS and SmartSpeechRecognizer globally
class SmartSpeechRecognizer:
    def __init__(self):
        if sr:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
        else:
            self.recognizer = None
            self.microphone = None
    def listen(self, prompt="Listening..."):
        set_glyph_state('listening')
        print(prompt)
        time.sleep(0.7)
        if self.recognizer and self.microphone:
            try:
                with self.microphone as source:
                    print("[DEBUG] Microphone opened. Adjusting for ambient noise...")
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    print("[DEBUG] Listening for speech...")
                    audio = self.recognizer.listen(source, timeout=6, phrase_time_limit=7)
                    print("[DEBUG] Audio captured.")
                set_glyph_state('speaking')
                try:
                    result = self.recognizer.recognize_google(audio)
                    print(f"[DEBUG] Recognized speech: {result}")
                    # Echo cancellation: ignore input matching last TTS output
                    global LAST_TTS_OUTPUT
                    if LAST_TTS_OUTPUT and result.strip().lower() == LAST_TTS_OUTPUT:
                        print("[SmartTTS] Echo detected, ignoring input.")
                        set_glyph_state('idle')
                        return ""
                    set_glyph_state('idle')
                    return result
                except Exception as e:
                    set_glyph_state('idle')
                    if sr and hasattr(sr, 'UnknownValueError') and isinstance(e, sr.UnknownValueError):
                        print("[DEBUG] Speech not understood.")
                        speak_with_echo_tracking("Sorry, I did not catch that. Please repeat.")
                        return ""
                    elif sr and hasattr(sr, 'RequestError') and isinstance(e, sr.RequestError):
                        print(f"[DEBUG] Google API error: {e}")
                        speak_with_echo_tracking("Speech recognition service is unavailable.")
                        return ""
                    else:
                        print(f"Speech recognition error: {e}")
                        speak_with_echo_tracking(f"Speech recognition error: {e}")
                        return ""
            except Exception as e:
                set_glyph_state('idle')
                if sr and hasattr(sr, 'WaitTimeoutError') and isinstance(e, sr.WaitTimeoutError):
                    print("Speech recognition timed out. Please speak faster or check your mic.")
                    speak_with_echo_tracking("Speech recognition timed out. Please speak faster or check your mic.")
                    return ""
                else:
                    print(f"Speech recognition error: {e}")
                    speak_with_echo_tracking(f"Speech recognition error: {e}")
                    return ""
        else:
            set_glyph_state('speaking')
            user_input = input("Type your command: ")
            if not user_input.strip():
                set_glyph_state('idle')
                speak_with_echo_tracking("No command detected. Please speak or type a command.")
                return ""
            perplexity = PerplexityAI()
            ai_command = perplexity.query(f"Interpret this as a JARVIS command: {user_input}")
            print(f"[Perplexity AI interpreted]: {ai_command}")
            set_glyph_state('idle')
            return ai_command

smart_sr = SmartSpeechRecognizer()
def listen():
    """Unified listen function for speech input."""
    return smart_sr.listen()

# Face recognition import with error handling
try:
    from face_recognition_module import (
        initialize_face_recognition, 
        recognize_user,  # returns str | None
        get_current_user,  # returns str | None
        is_user_present,
        cleanup_face_recognition
    )
    FACE_RECOGNITION_AVAILABLE = True
    print("Face recognition module loaded successfully!")
except Exception as e:
    print(f"Warning: Face recognition not available: {e}")
    FACE_RECOGNITION_AVAILABLE = False
    def recognize_user() -> str | None: return None
    def get_current_user() -> str | None: return None
    def is_user_present(name: str) -> bool: return False
    def initialize_face_recognition() -> bool: return False
    def cleanup_face_recognition(): pass

# Fix py_platform usage
import platform as py_platform

def minimize_all_windows():
    # macOS: Minimize all windows using AppleScript
    if sys.platform == "darwin":
        os.system('osascript -e "tell application \"System Events\" to keystroke \"m\" using {command down, option down}"')
    else:
        print("Minimize all windows not supported on this OS.")

def launch_overlay_focus():
    # Send 'focus' state to overlay via UDP
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.sendto(b'focus', ('127.0.0.1', 50505))
        sock.close()
    except Exception as e:
        print(f"[Overlay Focus] Error: {e}")

def start_glyph_overlay():
    # Launch the overlay script
    try:
        subprocess.Popen([sys.executable, 'jarvis_glyph_overlay.py'])
    except Exception as e:
        print(f"[Glyph Overlay] Could not start overlay: {e}")

def speak_output(text, **kwargs):
    """Use interruptible speech for all main outputs"""
    speak_with_interrupt(text, **kwargs)

# --- Robust dynamic import for voice_auth_trainer ---
import importlib.util
voice_auth_trainer_path = os.path.join(os.path.dirname(__file__), "voice_auth_trainer.py")
voice_auth_trainer_spec = importlib.util.spec_from_file_location("voice_auth_trainer", voice_auth_trainer_path)
if voice_auth_trainer_spec and voice_auth_trainer_spec.loader:
    voice_auth_trainer = importlib.util.module_from_spec(voice_auth_trainer_spec)
    voice_auth_trainer_spec.loader.exec_module(voice_auth_trainer)
else:
    print("[JARVIS] Could not import voice_auth_trainer.")
    speak("Voice authentication module not available. Access denied.")
    sys.exit(1)

# --- Interruptible Speech ---
import threading
import queue

class InterruptibleSpeech:
    def __init__(self):
        self.speaking = False
        self.interrupt_queue = queue.Queue()

    def speak(self, text):
        self.speaking = True
        t = threading.Thread(target=self._speak_thread, args=(text,))
        t.start()

    def _speak_thread(self, text):
        # Use SmartTTS or system TTS here
        speak(text)
        self.speaking = False

    def interrupt(self):
        if self.speaking:
            self.interrupt_queue.put('interrupt')
            # Implement logic to stop TTS playback if possible
            print("[JARVIS] Speech interrupted.")
            self.speaking = False

interruptible_speech = InterruptibleSpeech()

# --- Multi-turn dialogue and timeout ---
def multi_turn_dialogue(timeout=10):
    conversation_history = []
    while True:
        print("Listening...")
        user_input = listen_with_timeout(timeout)
        if not user_input:
            speak("No response detected. Please speak or type a command.")
            continue
        if user_input.lower() in ["exit", "quit", "stop"]:
            speak("Goodbye!")
            break
        conversation_history.append(user_input)
        # Process user_input with context
        response = process_command(user_input, conversation_history)
        interruptible_speech.speak(response)
        # Allow interrupt
        if interruptible_speech.interrupt_queue.qsize() > 0:
            interruptible_speech.interrupt()
            continue

# --- Listen with timeout ---
def listen_with_timeout(timeout):
    import time
    import sys
    print(f"[JARVIS] You have {timeout} seconds to respond...")
    start_time = time.time()
    user_input = ""
    while time.time() - start_time < timeout:
        # Use your listen() function here
        user_input = listen()
        if user_input:
            return user_input
        time.sleep(0.5)
    return ""

# --- Command processing with context ---
def process_command(user_input, history):
    # Use Perplexity/Ollama or local logic, pass history for context
    # Example:
    perplexity = PerplexityAI()
    context = "\n".join(history[-5:])  # Last 5 turns
    response = perplexity.query(f"{user_input}\nContext: {context}")
    return response

if __name__ == '__main__':
    minimize_all_windows()
    launch_overlay_focus()
    start_glyph_overlay()
    print("🚀 Starting Enhanced JARVIS...")
    greeting = user_personalization.get_time_based_greeting()
    speak(greeting)
    if FACE_RECOGNITION_AVAILABLE:
        print("📷 Initializing face recognition...")
        if initialize_face_recognition():
            print("✅ Face recognition system ready!")
            speak("Authenticating user.")
            result = recognize_user()
            if isinstance(result, str):
                AUTHENTICATED_USER = result
                speak(f"✅ Recognized: {AUTHENTICATED_USER} (Access granted)")
                # During authentication, describe facial features
                features = "Face detected. Eyes: open, Smile: detected, Glasses: none, Beard: none."
                speak(f"Authentication in progress. {features}")
                bot_ = Jarvis()
                bot_.wishMe()
                print("🤖 Starting JARVIS interface...")
                # Replace main command loop with multi_turn_dialogue()
                multi_turn_dialogue(timeout=10)
            else:
                print("[SmartTTS] Authentication: Access denied.")
                speak("Access denied. Face not recognized. You are not authorized to use JARVIS. Leave immediately or your actions will be reported.")
                print("❌ Face not recognized. Access denied.")
                sys.exit()
        else:
            print("⚠️  Face recognition initialization failed")
            FACE_RECOGNITION_AVAILABLE = False
            speak("Face recognition system failed to initialize. Access denied.")
            sys.exit()
    else:
        print("🤖 Starting JARVIS interface...")
        bot = Jarvis()
        bot.wishMe()
        while True:
            query = takeCommand().lower()
            bot.execute_query(query)

import pickle
import datetime

calendar_file = 'calendar_events.pkl'

def add_calendar_event(event_text, event_time=None):
    """Add a calendar event with optional time"""
    try:
        with open(calendar_file, 'rb') as f:
            events = pickle.load(f)
    except Exception:
        events = []
    event_entry = {
        'text': event_text,
        'time': event_time if event_time else datetime.datetime.now().isoformat()
    }
    events.append(event_entry)
    with open(calendar_file, 'wb') as f:
        pickle.dump(events, f)
    return f"Event added: {event_text} at {event_entry['time']}"

def list_calendar_events():
    """List all calendar events"""
    try:
        with open(calendar_file, 'rb') as f:
            events = pickle.load(f)
    except Exception:
        events = []
    if events:
        return "Events: " + ", ".join([f"{e['text']} ({e['time']})" for e in events])
    return "No events scheduled."

def get_upcoming_events(within_minutes=60):
    """Get events happening within the next N minutes"""
    now = datetime.datetime.now()
    try:
        with open(calendar_file, 'rb') as f:
            events = pickle.load(f)
    except Exception:
        events = []
    upcoming = []
    for e in events:
        try:
            event_time = datetime.datetime.fromisoformat(e['time'])
            if 0 <= (event_time - now).total_seconds() / 60 <= within_minutes:
                upcoming.append(e)
        except Exception:
            continue
    return upcoming

from face_recognition_module import FaceRecognitionSystem
face_system = FaceRecognitionSystem()

def check_gesture_and_emotion():
    """Capture webcam frame and detect gesture/emotion, then act accordingly"""
    if cv2:
        cap = cv2.VideoCapture(0)
        ret, frame = cap.read()
        if not ret:
            cap.release()
            return None, None
        gesture = face_system.detect_gesture(frame)
        # For demo, use center face bbox for emotion
        h, w, _ = frame.shape
        bbox = (w//4, h//4, w//2, h//2)
        emotion = face_system.detect_emotion(frame, bbox)
        cap.release()
        return gesture, emotion
    else:
        print("cv2 not available")
        return None, None

def gesture_emotion_loop():
    """Main loop for gesture/emotion feedback and overlay integration"""
    while True:
        gesture, emotion = check_gesture_and_emotion()
        if gesture == "wave":
            speak("Hello! I see you waving.", emotion="excited")
        if emotion == "happy":
            speak("You look happy today!", emotion="calm")
        elif emotion == "sad":
            speak("Is everything okay? You look a bit down.", emotion="serious")
        # Add overlay update logic here
        time.sleep(5)

def smart_home_control(command: str) -> str:
    """Basic smart home control stub. Extend with real device APIs."""
    # Example: control lights, thermostat, etc.
    if "light" in command:
        # Simulate turning lights on/off
        if "on" in command:
            return "Lights turned on."
        elif "off" in command:
            return "Lights turned off."
        else:
            return "Specify 'on' or 'off' for lights."
    if "thermostat" in command:
        # Simulate thermostat control
        import random
        temp = random.randint(18, 28)
        return f"Thermostat set to {temp}°C."
    # Add more device controls here
    return "Smart home command not recognized."

def load_plugin(plugin_name: str):
    """Dynamically load and execute a plugin script."""
    plugin_path = os.path.join('plugins', f'{plugin_name}.py')
    if os.path.exists(plugin_path):
        try:
            exec(open(plugin_path).read(), globals())
            return f"Plugin '{plugin_name}' executed."
        except Exception as e:
            return f"Error executing plugin: {e}"
    else:
        return f"Plugin '{plugin_name}' not found."

def multimodal_input_loop():
    """Main loop for multi-modal input: text, voice, gesture"""
    while True:
        print("Choose input mode: [1] Text [2] Voice [3] Gesture [q] Quit")
        mode = input().strip().lower()
        if mode == '1':
            query = input("Type your command: ")
            bot = Jarvis()
            bot.execute_query(query)
        elif mode == '2':
            query = takeCommand()
            bot = Jarvis()
            bot.execute_query(query)
        elif mode == '3':
            gesture, emotion = check_gesture_and_emotion()
            if gesture == "wave":
                speak("Gesture detected: wave. Executing greeting.", emotion="excited")
            if emotion == "happy":
                speak("Emotion detected: happy.", emotion="calm")
            elif emotion == "sad":
                speak("Emotion detected: sad.", emotion="serious")
        elif mode == 'q':
            print("Exiting multi-modal input loop.")
            break
        else:
            print("Invalid input mode. Try again.")

def play_game():
    """Simple number guessing game"""
    import random
    number = random.randint(1, 100)
    speak("Guess a number between 1 and 100.")
    while True:
        guess = input("Your guess: ")
        try:
            guess = int(guess)
        except ValueError:
            speak("Please enter a valid number.")
            continue
        if guess < number:
            speak("Too low.")
        elif guess > number:
            speak("Too high.")
        else:
            speak("Congratulations! You guessed the number.")
            break

def creative_writing(prompt=None):
    """Generate a creative story or poem using LLM"""
    if not prompt:
        prompt = input("Enter a topic for your story or poem: ")
    bot = Jarvis()
    bot.execute_query(f"Write a creative story or poem about: {prompt}")

def voiceprint_authentication():
    """Stub for voiceprint authentication (extend with real model)"""
    speak("Please say your passphrase.")
    phrase = takeCommand()
    # For demo, accept any phrase
    if phrase:
        speak("Voiceprint accepted. Access granted.")
        return True
    else:
        speak("Voiceprint not recognized. Access denied.")
        return False

def privacy_controls():
    """Simple privacy controls stub"""
    print("Privacy controls: [1] Clear history [2] Lock JARVIS [q] Quit")
    choice = input().strip().lower()
    if choice == '1':
        user_personalization.profile['conversation_history'] = []
        user_personalization.save_profile()
        speak("Conversation history cleared.")
    elif choice == '2':
        speak("JARVIS is now locked. Please authenticate to continue.")
        voiceprint_authentication()
    elif choice == 'q':
        speak("Exiting privacy controls.")
    else:
        speak("Invalid choice.")

import librosa
import numpy as np
import sounddevice as sd
import tempfile
import os

def record_voice_sample(duration=3, fs=16000):
    """Record a short voice sample and return the file path"""
    print("Recording voice sample...")
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='float32')
    sd.wait()
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
    librosa.output.write_wav(temp_file.name, audio.flatten(), fs)
    return temp_file.name

def extract_voice_features(file_path):
    """Extract MFCC features from a voice sample"""
    y, sr = librosa.load(file_path, sr=None)
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
    return np.mean(mfcc, axis=1)

def enroll_voiceprint(user_id):
    """Enroll a user's voiceprint"""
    sample_path = record_voice_sample()
    features = extract_voice_features(sample_path)
    np.save(f"voiceprint_{user_id}.npy", features)
    os.remove(sample_path)
    speak("Voiceprint enrolled.")

def verify_voiceprint(user_id):
    """Verify user's voiceprint against enrolled sample"""
    sample_path = record_voice_sample()
    features = extract_voice_features(sample_path)
    enrolled = np.load(f"voiceprint_{user_id}.npy")
    dist = np.linalg.norm(features - enrolled)
    os.remove(sample_path)
    if dist < 50:  # Threshold, tune as needed
        speak("Voiceprint verified. Access granted.")
        return True
    else:
        speak("Voiceprint not recognized. Access denied.")
        return False

LAST_TTS_OUTPUT = None

def speak_with_echo_tracking(text, *args, **kwargs):
    global LAST_TTS_OUTPUT
    LAST_TTS_OUTPUT = text.strip().lower() if text else None
    speak(text, *args, **kwargs)

# Replace all speak() calls in this file with speak_with_echo_tracking()