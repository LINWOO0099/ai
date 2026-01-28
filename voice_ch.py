import speech_recognition as sr
import pyttsx3
from google import genai
from google.genai import types

# ---------------------------
# Gemini Client
# ---------------------------
client = genai.Client()

chat = client.chats.create(
    model="models/gemini-flash-latest",
    config=types.GenerateContentConfig(
        tools=[{"google_search": {}}]
    )
)

# ---------------------------
# Text-to-Speech Setup
# ---------------------------
engine = pyttsx3.init()
engine.setProperty("rate", 165)

voices = engine.getProperty("voices")

# Auto-detect male & female voices
male_voice = None
female_voice = None

for voice in voices:
    if "male" in voice.name.lower():
        male_voice = voice.id
    if "female" in voice.name.lower():
        female_voice = voice.id

# Fallback if detection fails
male_voice = male_voice or voices[0].id
female_voice = female_voice or voices[-1].id

current_voice = female_voice
engine.setProperty("voice", current_voice)

def speak(text):
    print("Jarvis:", text)
    engine.say(text)
    engine.runAndWait()

# ---------------------------
# Speech Recognition
# ---------------------------
recognizer = sr.Recognizer()

def listen():
    with sr.Microphone() as source:
        print("🎤 Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source)

    try:
        text = recognizer.recognize_google(audio)
        print("You:", text)
        return text.lower()
    except:
        speak("Sorry, I did not understand.")
        return ""

# ---------------------------
# Gemini Search
# ---------------------------
def ask_gemini(prompt):
    response = chat.send_message(prompt)
    reply = ""
    for part in response.parts:
        if part.text:
            reply += part.text
    return reply

# ---------------------------
# MAIN LOOP
# ---------------------------
mode = "text"

speak("Jarvis online. You can choose male or female voice.")
print("\nCommands:")
print("- male voice")
print("- female voice")
print("- switch mode")
print("- exit\n")

while True:

    if mode == "text":
        user_input = input("You (text): ").lower()
    else:
        user_input = listen()

    if not user_input:
        continue

    if "exit" in user_input:
        speak("Goodbye!")
        break

    if "switch mode" in user_input:
        mode = "voice" if mode == "text" else "text"
        speak(f"Switched to {mode} mode.")
        continue

    # Voice selection
    if "male voice" in user_input:
        current_voice = male_voice
        engine.setProperty("voice", current_voice)
        speak("Male voice activated.")
        continue

    if "female voice" in user_input:
        current_voice = female_voice
        engine.setProperty("voice", current_voice)
        speak("Female voice activated.")
        continue

    # Normal AI response
    reply = ask_gemini(user_input)
    speak(reply)
