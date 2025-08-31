import requests
from bs4 import BeautifulSoup
import pyttsx3
import smtplib
from perplexity_ai import PerplexityAI
import re

engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)
perplexity = PerplexityAI()


def speak(audio):
    engine.say(audio)
    engine.runAndWait()
    print(audio)


def send_email():
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.ehlo()
    server.starttls()
    server.login('sendersemail', 'password')
    subject = 'Price fell down!'
    body = 'https://www.amazon.in/WOW-Brightening-Vitamin-Face-Wash/dp/B07SZ243VZ/ref=sr_1_6?dchild=1&keywords=wow+face+wash&qid=1594306550&smid=A27LPMZIGZ21IK&sr=8-6'
    content = f'Subject: {subject}\n\n{body}'
    server.sendmail('email', 'receiver email', content)
    server.close()


URL = 'https://www.amazon.in/WOW-Brightening-Vitamin-Face-Wash/dp/B07SZ243VZ/ref=sr_1_6?dchild=1&keywords=wow+face+wash&qid=1594306550&smid=A27LPMZIGZ21IK&sr=8-6'
headers = {
    "User-Agent": 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/83.0.4103.116 Safari/537.36'}

page = requests.get(URL, headers=headers)
soup = BeautifulSoup(page.content, 'html.parser')
title = soup.find(id='productTitle')
product_title = title.get_text().strip() if title else "Unknown product"
if product_title:
    ai_info = perplexity.query(f"Give me a summary and review for {product_title} from Amazon.")
    speak(f"Perplexity AI summary: {ai_info}")

price_element = soup.find(id='priceblock_dealprice') or \
                soup.find(id='priceblock_ourprice') or \
                soup.find(class_='a-price-whole') or \
                soup.find(class_='a-offscreen')

if price_element:
    price = price_element.get_text().strip()
    speak(price)
    price_match = re.search(r'[\d,]+\.?\d*', price.replace(',', ''))
    if price_match:
        price_num = float(price_match.group())
        speak(f"Current price is ${price_num}")
        ai_price = perplexity.query(f"Is {product_title} at price {price_num} a good deal? Should I buy it?")
        speak(f"Perplexity AI advice: {ai_price}")
    else:
        speak("Could not extract price")
        price_num = 0
else:
    speak("Price not found")
    price_num = 0

if price_num > 0:
    send_email()
    speak("Email sent about price drop.")
