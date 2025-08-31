from pytube import YouTube
import tkinter as tk
from tkinter import filedialog, messagebox
from threading import Thread
from perplexity_ai import PerplexityAI
import re
import os

perplexity = PerplexityAI()
file_size = 0


def speak(audio):
    print(audio)
    try:
        import pyttsx3
        engine = pyttsx3.init()
        voices = engine.getProperty('voices')
        engine.setProperty('voice', voices[0].id)
        engine.say(audio)
        engine.runAndWait()
    except Exception as e:
        print(f"TTS unavailable: {e}")


def is_valid_youtube_url(url):
    pattern = r"^(https?://)?(www\.)?(youtube\.com|youtu\.?be)/.+$"
    return re.match(pattern, url)


def progress(stream=None, chunk=None, remaining=None):
    global file_size
    file_downloaded = (file_size - remaining) if remaining is not None else 0
    per = round((file_downloaded/file_size)*100, 1) if file_size else 0
    main.after(0, lambda: dBtn.config(text=f'{per}% downloaded'))


def startDownload():
    global file_size
    try:
        URL = urlField.get()
        if not is_valid_youtube_url(URL):
            speak("Invalid YouTube URL.")
            messagebox.showerror("Error", "Invalid YouTube URL.")
            dBtn.config(text='Start Download', state=tk.NORMAL)
            return
        dBtn.config(text='Please wait...')
        dBtn.config(state=tk.DISABLED)
        path_save = filedialog.askdirectory()
        if not path_save:
            speak("No download folder selected.")
            dBtn.config(text='Start Download', state=tk.NORMAL)
            return
        try:
            ob = YouTube(URL, on_progress_callback=progress)
        except Exception as e:
            speak(f"Error initializing YouTube: {e}")
            messagebox.showerror("Error", f"Error initializing YouTube: {e}")
            dBtn.config(text='Start Download', state=tk.NORMAL)
            return
        strm = ob.streams.get_highest_resolution() or ob.streams.first()
        if not strm:
            speak("No downloadable stream found.")
            messagebox.showerror("Error", "No downloadable stream found.")
            dBtn.config(text='Start Download', state=tk.NORMAL)
            return
        file_size = strm.filesize or 0
        dfile_size = file_size / 1000000 if file_size else 0
        dfile_size = round(dfile_size, 2)
        main.after(0, lambda: label.config(text='Size: ' + str(dfile_size) + ' MB'))
        main.after(0, lambda: label.pack(side=tk.TOP, pady=10))
        main.after(0, lambda: desc.config(text=ob.title + '\n\n' + 'Label: ' + ob.author + '\n\n' + 'length: ' + str(round(ob.length/60, 1)) + ' mins\n\n' + 'Views: ' + str(round(ob.views/1000000, 2)) + 'M'))
        main.after(0, lambda: desc.pack(side=tk.TOP, pady=10))
        try:
            strm.download(path_save, strm.title)
        except Exception as e:
            speak(f"Error downloading: {e}")
            messagebox.showerror("Error", f"Error downloading: {e}")
            dBtn.config(text='Start Download', state=tk.NORMAL)
            return
        main.after(0, lambda: dBtn.config(state=tk.NORMAL))
        main.after(0, lambda: messagebox.showinfo("Download Finished", 'Downloaded Successfully'))
        speak(f"Downloaded {ob.title} by {ob.author}. Length: {round(ob.length/60, 1)} mins. Views: {round(ob.views/1000000, 2)}M.")
        def ai_summary():
            try:
                ai_info = perplexity.query(f"Give me a summary and review for the YouTube video titled '{ob.title}' by {ob.author}.")
                speak(f"Perplexity AI summary: {ai_info}")
            except Exception as e:
                speak(f"Error getting AI summary: {e}")
        Thread(target=ai_summary).start()
        main.after(0, lambda: urlField.delete(0, tk.END))
        main.after(0, lambda: label.pack_forget())
        main.after(0, lambda: desc.pack_forget())
        main.after(0, lambda: dBtn.config(text='Start Download'))
    except Exception as e:
        print(e)
        speak(f"Error downloading video: {e}")
        main.after(0, lambda: dBtn.config(text='Start Download', state=tk.NORMAL))


def startDownloadthread():
    thread = Thread(target=startDownload)
    thread.start()


main = tk.Tk()

main.title("My YouTube Downloader")
main.config(bg='#3498DB')

try:
    main.iconbitmap('images/youtube-ios-app.ico')
except Exception as e:
    print(f"Icon not loaded: {e}")
main.geometry("500x600")
try:
    file = tk.PhotoImage(
        file='images/photo.png')
    headingIcon = tk.Label(main, image=file)
    headingIcon.pack(side=tk.TOP)
except Exception as e:
    print(f"Image not loaded: {e}")
urlField = tk.Entry(main, font=("Times New Roman", 18), justify=tk.CENTER)

urlField.pack(side=tk.TOP, fill=tk.X, padx=10, pady=15)


dBtn = tk.Button(main, text="Start Download", font=(
    "Times New Roman", 18), relief='ridge', activeforeground='red', command=startDownloadthread)
dBtn.pack(side=tk.TOP)
label = tk.Label(main, text='')
desc = tk.Label(main, text='')
author = tk.Label(main, text="@G.S.")
author.config(font=("Courier", 18))
author.pack(side=tk.BOTTOM)
main.mainloop()
