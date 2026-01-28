import os
import time
import speech_recognition as sr
import pyttsx3
import keyboard
from google import genai
from serpapi import GoogleSearch

# ---------------------------
# Load API keys from environment
# ---------------------------
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
SERPAPI_KEY = os.environ.get("SERPAPI_KEY")

if not GEMINI_API_KEY or not SERPAPI_KEY:
    raise ValueError("Please set GEMINI_API_KEY and SERPAPI_KEY as environment variables.")

# ---------------------------
# Initialize Gemini client
# ---------------------------
client = genai.Client(api_key=GEMINI_API_KEY)

# ---------------------------
# Initialize TTS engine
# ---------------------------
engine = pyttsx3.init()
engine.setProperty('rate', 170)  # speaking speed
engine.setProperty('volume', 1.0)

def speak(text):
    """Speak text with TTS."""
    print("AI says:", text)
    engine.say(text)
    engine.runAndWait()

# ---------------------------
# Listen to microphone
# ---------------------------
def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
        except sr.WaitTimeoutError:
            return ""
    try:
        text = r.recognize_google(audio)
        print(f"You said: {text}")
        return text
    except sr.UnknownValueError:
        print("Sorry, I could not understand.")
        return ""
    except sr.RequestError:
        print("Speech recognition service failed.")
        return ""

# ---------------------------
# Real-time Google search
# ---------------------------
def google_search(query, num_results=3):
    params = {
        "engine": "google",
        "q": query,
        "api_key": SERPAPI_KEY,
        "num": num_results
    }
    search = GoogleSearch(params)
    results = search.get_dict()
    return results.get("organic_results", [])

# ---------------------------
# Gemini AI chat
# ---------------------------
conversation_history = []

def ask_gemini(prompt):
    conversation_history.append({"role": "user", "content": prompt})

    combined_prompt = ""
    for msg in conversation_history[-10:]:
        combined_prompt += f"{msg['role'].capitalize()}: {msg['content']}\n"
    combined_prompt += "Assistant:"

    response = client.models.generate_content(
        model="gemini-3-pro-preview",  # Use a model available in your account
        contents=combined_prompt
    )

    reply = response.text
    conversation_history.append({"role": "assistant", "content": reply})
    return reply

# ---------------------------
# Main loop
# ---------------------------
print("Mini-Jarvis is ready.")
print("Press 'Space' to talk, type your message, or say 'exit' to quit.")

while True:
    # Voice mode (Space key)
    if keyboard.is_pressed("space"):
        time.sleep(0.3)  # debounce
        user_input = listen()
    else:
        # Text mode
        user_input = input("You: ")

    if not user_input:
        continue

    if user_input.lower() in ["exit", "quit", "stop"]:
        speak("Goodbye!")
        break

    # Google search trigger
    if "search" in user_input.lower():
        query = user_input.lower().replace("search", "").replace("jarvis,", "").strip()
        results = google_search(query)
        if results:
            speak(f"Here are the top {len(results)} Google results:")
            for r in results[:3]:
                speak(r.get("title", "No title"))
                speak(r.get("link", "No link"))
        else:
            speak("No results found.")
    else:
        # Regular AI chat
        reply = ask_gemini(user_input)
        speak(reply)
