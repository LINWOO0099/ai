import speech_recognition as sr
import pyttsx3
from google import genai
from google.genai import types

# ---------------------------
# Initialize Gemini Client
# (uses GEMINI_API_KEY from environment)
# ---------------------------
client = genai.Client()

search_chat = client.chats.create(
    model="models/gemini-flash-latest",
    config=types.GenerateContentConfig(
        tools=[{"google_search": {}}]  # real-time search
    )
)

# ---------------------------
# Text-to-Speech (pyttsx3)
# ---------------------------
engine = pyttsx3.init()
engine.setProperty("rate", 165)

def speak(text):
    print("Jarvis:", text)
    engine.say(text)
    engine.runAndWait()

# ---------------------------
# Voice Listening Function
# ---------------------------
recognizer = sr.Recognizer()

def listen_voice():
    with sr.Microphone() as source:
        print("🎤 Listening (voice mode)...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source)
    try:
        text = recognizer.recognize_google(audio)
        print("You (voice):", text)
        return text.lower()
    except sr.UnknownValueError:
        speak("Sorry, I did not catch that.")
    except sr.RequestError:
        speak("Speech service is not available.")
    return ""

# ---------------------------
# Ask Gemini with real-time search
# ---------------------------
def ask_with_search(prompt):
    response = search_chat.send_message(prompt)

    answer = ""
    for part in response.parts:
        if part.text:
            answer += part.text
    return answer

# ---------------------------
# Main Dual Mode Loop
# ---------------------------
mode = "text"  # start in text mode

speak("Jarvis online with real-time search.")
print("Mode: text | voice")
print("Type or say 'switch mode' to switch.")
print("Type or say 'exit' to quit.\n")

while True:

    if mode == "text":
        user_input = input("You (text): ").lower()
    else:
        user_input = listen_voice()

    if not user_input:
        continue

    # Exit
    if "exit" in user_input or "quit" in user_input:
        speak("Goodbye!")
        break

    # Switch mode
    if "switch mode" in user_input:
        if mode == "text":
            mode = "voice"
            speak("Switched to voice mode.")
        else:
            mode = "text"
            speak("Switched to text mode.")
        continue

    # Send to Gemini with search
    answer = ask_with_search(user_input)
    speak(answer)
