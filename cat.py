import pyttsx3
from google import genai
from google.genai import types

# ---------------------------
# Initialize Gemini Client
# ---------------------------
client = genai.Client()

chat = client.chats.create(
    model="models/gemini-flash-latest",
    config=types.GenerateContentConfig(
        tools=[{"google_search": {}}]  # ✅ REAL-TIME SEARCH
    )
)

# ---------------------------
# Text-to-Speech
# ---------------------------
engine = pyttsx3.init()
engine.setProperty("rate", 170)

def speak(text):
    engine.say(text)
    engine.runAndWait()

# ---------------------------
# Main Loop
# ---------------------------
print("🔎 Jarvis (Real-Time Web Search) is ready")
print("Ask current info. Type 'exit' to quit")

while True:
    user_input = input("You: ")

    if user_input.lower() == "exit":
        speak("Goodbye")
        break

    response = chat.send_message(user_input)

    answer = ""
    for part in response.parts:
        if part.text:
            answer += part.text

    print("Jarvis:", answer)
    speak(answer)
