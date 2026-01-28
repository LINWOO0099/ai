import os
import time
import json
import keyboard
import speech_recognition as sr
import pyttsx3
from google import genai
from serpapi import GoogleSearch
from google_search_results import GoogleSearch

# =========================
# 🔑 API KEYS (ENV VARS)
# =========================
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
SERPAPI_KEY = os.getenv("SERPAPI_KEY")

if not GEMINI_API_KEY or not SERPAPI_KEY:
    raise ValueError("Set GEMINI_API_KEY and SERPAPI_KEY as environment variables")

# =========================
# 🤖 Gemini Client
# =========================
client = genai.Client(api_key=GEMINI_API_KEY)

# =========================
# 🔊 Text to Speech
# =========================
engine = pyttsx3.init()
engine.setProperty("rate", 170)

def speak(text):
    print("🤖 Jarvis:", text)
    engine.say(text)
    engine.runAndWait()

# =========================
# 🎤 Speech to Text
# =========================
def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎤 Listening...")
        r.adjust_for_ambient_noise(source, duration=0.5)
        audio = r.listen(source)
    try:
        return r.recognize_google(audio).lower()
    except:
        return ""

# =========================
# 🌐 Google Search
# =========================
def google_search(query, limit=3):
    search = GoogleSearch({
        "engine": "google",
        "q": query,
        "api_key": SERPAPI_KEY,
        "num": limit
    })
    return search.get_dict().get("organic_results", [])

# =========================
# 🧠 Memory (Persistent)
# =========================
MEMORY_FILE = "memory.json"

if os.path.exists(MEMORY_FILE):
    with open(MEMORY_FILE, "r") as f:
        memory = json.load(f)
else:
    memory = []

def save_memory():
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)

# =========================
# 🤖 Ask Gemini
# =========================
def ask_gemini(prompt):
    memory.append({"role": "user", "content": prompt})

    context = ""
    for msg in memory[-8:]:
        context += f"{msg['role'].capitalize()}: {msg['content']}\n"
    context += "Assistant:"

    response = client.models.generate_content(
        model="gemini-1.5-flash",
        contents=context
    )

    reply = response.text.strip()
    memory.append({"role": "assistant", "content": reply})
    save_memory()
    return reply

# =========================
# ⚙️ MODES
# =========================
INPUT_MODE = "voice"   # voice | text
WAKE_WORD = "jarvis"

# =========================
# 🚀 MAIN LOOP
# =========================
print("🦾 Jarvis is online")
print("Say 'Jarvis' or type commands")

while True:

    # ---- INPUT ----
    if INPUT_MODE == "voice":
        user_input = listen()
        if WAKE_WORD not in user_input:
            continue
        speak("Yes?")
        user_input = listen()
    else:
        user_input = input("You: ").lower()

    if not user_input:
        continue

    # ---- EXIT ----
    if user_input in ["exit", "quit", "shutdown"]:
        speak("Goodbye.")
        break

    # ---- MODE SWITCH ----
    if user_input in ["text mode", "keyboard mode"]:
        INPUT_MODE = "text"
        speak("Text mode activated.")
        continue

    if user_input in ["voice mode", "mic mode"]:
        INPUT_MODE = "voice"
        speak("Voice mode activated.")
        continue

    # ---- SEARCH ----
    if user_input.startswith("search"):
        query = user_input.replace("search", "").strip()
        results = google_search(query)
        if results:
            speak("Here are the top results.")
            for r in results:
                speak(r.get("title", "No title"))
        else:
            speak("No results found.")
        continue

    # ---- AI RESPONSE ----
    reply = ask_gemini(user_input)
    speak(reply)
