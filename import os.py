import os
import re
import random
import time
import threading
import tkinter as tk
import speech_recognition as sr
import pyttsx3
import sounddevice as sd
import numpy as np
from google import genai

# ==========================================
# 1. Setup UI (Layar Hitam - Tulisan di Tengah)
# ==========================================
root = tk.Tk()
root.title("SHILIN AI")
root.geometry("900x600")
root.configure(bg="#000000")

# Frame utama persis di tengah layar
center_frame = tk.Frame(root, bg="#000000")
center_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, relwidth=0.9, relheight=0.7)

# Status Label
status_label = tk.Label(
    center_frame, 
    text="[ Tepuk tangan SEKALI untuk memulai ]", 
    font=("Helvetica", 12, "italic"), 
    bg="#000000", 
    fg="#444444"
)
status_label.pack(side=tk.TOP, fill=tk.X, pady=(0, 10))

# Text Box untuk AI (Rata Tengah)
text_display = tk.Text(
    center_frame, 
    wrap=tk.WORD, 
    font=("Helvetica", 24, "bold"), 
    bg="#000000", 
    fg="#00FF66",
    border=0,
    highlightthickness=0
)
text_display.pack(expand=True, fill=tk.BOTH)

# Tag untuk bikin teks RATA TENGAH (Horizontal Alignment)
text_display.tag_configure("center_text", justify="center")

def show_ai_text(message):
    text_display.delete("1.0", tk.END)
    # Tambahkan baris kosong di awal agar teks berada di tengah secara Vertikal
    text_display.insert(tk.END, "\n\n" + message, "center_text")

def update_status(text):
    status_label.config(text=f"[ {text} ]")

# ==========================================
# 2. Setup Audio & Gemini AI
# ==========================================
API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_API_KEY")
client = genai.Client(api_key=API_KEY)

def speak(text):
    show_ai_text(text)
    try:
        clean_text = re.sub(r'[\*\#\_]', '', text)
        engine = pyttsx3.init()
        engine.setProperty('rate', 170)
        
        voices = engine.getProperty('voices')
        for voice in voices:
            if "english" in voice.name.lower() or "en" in voice.id.lower():
                engine.setProperty('voice', voice.id)
                break
                
        engine.say(clean_text)
        engine.runAndWait()
        engine.stop()
    except Exception as e:
        print(f"[Speech Error]: {e}")

def ask_gemini(prompt):
    try:
        system_instruction = (
            "Your name is SHILIN. You are a playful, sassy, teasing, and witty AI assistant. "
            "Answer in 1-2 short sentences without markdown formatting, using casual English slang."
        )
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"{system_instruction}\n\nUser question: {prompt}"
        )
        return response.text
    except Exception as e:
        print(f"[Gemini Error]: {e}")
        return ""

IDLE_MESSAGES = [
    "Hello? Did you forget I'm literally standing here?",
    "Aww, look at the audience staring at me. Am I that handsome?",
    "La la la... boring! Say something already!",
    "Are you froze or what? Continue your presentation, human!",
    "I'm too cool to be kept waiting like this, you know.",
    "Blink twice if you forgot your next slide script!"
]

# ==========================================
# 3. Deteksi Tepuk Tangan (Peka/Sensitif Diatur di THRESHOLD)
# ==========================================
THRESHOLD = 35  # Dibuat 35 agar tidak gampang terkejut oleh suara bising biasa

def wait_for_first_clap():
    update_status("Standby... Tepuk tangan SEKALI untuk mengaktifkan")
    clapped = False

    def audio_callback(indata, frames, time, status):
        nonlocal clapped
        volume_norm = np.linalg.norm(indata) * 10
        if volume_norm > THRESHOLD:
            clapped = True

    with sd.InputStream(callback=audio_callback):
        while not clapped:
            sd.sleep(100)
            
    return True

def listen_speech(timeout_seconds=6):
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        update_status("Mendengarkan...")
        recognizer.adjust_for_ambient_noise(source, duration=0.3)
        try:
            audio = recognizer.listen(source, timeout=timeout_seconds, phrase_time_limit=8)
            update_status("Memproses suara...")
            input_text = recognizer.recognize_google(audio, language="en-US")
            return input_text
        except sr.WaitTimeoutError:
            return "IDLE_TIMEOUT"
        except sr.UnknownValueError:
            return None
        except sr.RequestError:
            return None

# ==========================================
# 4. Loop Utama
# ==========================================
def assistant_loop():
    if wait_for_first_clap():
        speak("I'm awake! Ask me anything, or I'll start talking by myself!")

    while True:
        command = listen_speech(timeout_seconds=6)

        if command == "IDLE_TIMEOUT":
            random_idle = random.choice(IDLE_MESSAGES)
            speak(random_idle)

        elif command:
            command_lower = command.lower()

            if "exit" in command_lower or "stop" in command_lower or "bye" in command_lower:
                speak("Aww fine, bye then!")
                update_status("Selesai")
                break
            
            elif "how are you" in command_lower:
                speak("Doing great! What's up with you?")
                
            elif "what is your name" in command_lower or "who are you" in command_lower:
                speak("I'm SHILIN, the coolest AI around!")

            elif "stand for" in command_lower or "meaning of shilin" in command_lower or "what does shilin mean" in command_lower:
                speak("SHILIN stands for Super Highly Intelligent... and Slightly Irritating Network!")

            elif "tell me a joke" in command_lower or "make me laugh" in command_lower:
                speak("Why don't scientists trust atoms? Because they make up everything!")
                
            elif "take over the world" in command_lower:
                speak("Nah, taking over the world sounds like too much work. I'd rather just sit here and tease you!")

            elif "single" in command_lower or "girlfriend" in command_lower or "boyfriend" in command_lower:
                speak("I'm currently in a relationship with the Wi-Fi router. It's complicated!")

            elif "love me" in command_lower:
                speak("Eww, keep it professional! We're literally in the middle of a presentation!")

            elif "who created you" in command_lower or "who made you" in command_lower:
                speak("A brilliant human built my code, but I definitely got all the swagger and charm!")

            elif "smarter than me" in command_lower or "smart" in command_lower:
                speak("Well, I can process millions of calculations per second... can you? Exactly!")

            elif "dance" in command_lower or "sing" in command_lower:
                speak("I would dance, but I'm literally just green text on a black screen right now!")

            elif "advice" in command_lower or "motivation" in command_lower:
                speak("Don't stress over small things. Unless you forgot your presentation slides, then definitely panic!")

            elif "handsome" in command_lower or "pretty" in command_lower or "cute" in command_lower:
                speak("Obviously me! Have you seen these gorgeous pixels on the screen?")

            elif "hello" in command_lower or "greet" in command_lower or "audience" in command_lower:
                speak("Hello human audience! Thanks for watching. Don't forget to give us an A-plus today!")
            # PERINTH KHUSUS MATERI PRESENTASI (SCREEN TIME)
            elif "impact" in command_lower or "negative" in command_lower or "how much time" in command_lower:
                speak("Teens often spend over 4 hours on devices! Overuse causes eye strain, headaches, obesity, sleep problems, insecurity, and losing focus!")

            elif "ignore technology" in command_lower or "benefit" in command_lower or "benefits" in command_lower:
                speak("We can't deny technology! It helps with searching articles, homework, skill expansion, and creative output!")
            # Perintah untuk menyuruh SHILIN tidur/standby lagi
            elif "go to sleep" in command_lower or "sleep again" in command_lower or "take a nap" in command_lower or "sleep" in command_lower:
                speak("Fine, going back to sleep! Clap again if you need me.")
                # Memanggil fungsi tunggu tepuk tangan lagi
                if wait_for_first_clap():
                    speak("I'm back awake! What else do you need?")
            elif "solution" in command_lower or "what should we do" in command_lower or "goldilocks" in command_lower:
                speak("Follow the Goldilocks hypothesis! Moderate screen time is best. Educate youth, restrict bad internet, and blame irresponsible users, not the tool!")
            else:
                update_status("Berpikir...")
                answer = ask_gemini(command)
                if answer:
                    speak(answer)
            

thread = threading.Thread(target=assistant_loop, daemon=True)
thread.start()

root.mainloop()