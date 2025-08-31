import requests
import json
import pyttsx3
import sys

# Initialize text-to-speech engine with error handling
try:
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)
except Exception as e:
    print(f"Warning: Text-to-speech initialization failed: {e}")
    print("Speech functionality will be limited.")
    engine = None


def speak(audio):
    if engine:
        engine.say(audio)
        engine.runAndWait()
    else:
        print(f"[SPEECH]: {audio}")  # Fallback to print if TTS fails


LAST_TTS_OUTPUT = None

def speak_with_echo_tracking(audio):
    global LAST_TTS_OUTPUT
    LAST_TTS_OUTPUT = audio.strip().lower() if audio else None
    speak(audio)


def speak_news():
    url = 'http://newsapi.org/v2/top-headlines?sources=the-times-of-india&apiKey=yourapikey'
    news = requests.get(url).text
    news_dict = json.loads(news)
    arts = news_dict['articles']
    speak_with_echo_tracking('Source: The Times Of India')
    speak_with_echo_tracking('Todays Headlines are..')
    for index, articles in enumerate(arts):
        speak_with_echo_tracking(articles['title'])
        if index == len(arts)-1:
            break
        speak_with_echo_tracking('Moving on the next news headline..')
    speak_with_echo_tracking('These were the top headlines, Have a nice day Sir!!..')

def getNewsUrl():
    return 'http://newsapi.org/v2/top-headlines?sources=the-times-of-india&apiKey=yourapikey'

if __name__ == '__main__':
    speak_news()
