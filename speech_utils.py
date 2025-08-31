import subprocess
import sys
import os

def speak_macos(text):
    """Use macOS built-in say command for text-to-speech"""
    try:
        subprocess.run(['say', text], check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def speak_fallback(text):
    """Fallback speech function that tries multiple methods"""
    # Try macOS say command first
    if sys.platform == "darwin" and speak_macos(text):
        return
    
    # Try pyttsx3 if available
    try:
        import pyttsx3
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
        return
    except:
        pass
    
    # Final fallback - just print
    print(f"[JARVIS SAYS]: {text}")

# Test the speech system
if __name__ == "__main__":
    speak_fallback("Hello, this is a test of the speech system.")
