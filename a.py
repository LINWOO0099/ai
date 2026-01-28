import os
import pyttsx3
from google import genai

# -----------------------
# Gemini Client
# -----------------------
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

# -----------------------
# Text To Speech
# -----------------------
engine = pyttsx3.init()

# Voice selection (male/female)
voices = engine.getProperty("voices")
engine.setProperty("voice", voices[1].id)  # 0=male, 1=female
engine.setProperty("rate", 175)


def speak(text):
    print("Jarvis:", text)
    engine.say(text)
    engine.runAndWait()

# -----------------------
# Chat Loop
# -----------------------
print("🧠 Jarvis AI Speaking Assistant")
print("Type 'exit' to quit\n")

while True:
    user_input = input("You: ")

    if user_input.lower() == "exit":
        speak("Goodbye!")
        break

    response = client.models.generate_content(
        model="gemini-flash-latest",
        contents=user_input
    )

    ai_reply = response.text
    speak(ai_reply)
