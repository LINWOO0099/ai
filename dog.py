import pyttsx3
from google import genai

# ---------------------------
# Gemini Client (API key from env)
# ---------------------------
client = genai.Client()

# ---------------------------
# Text-to-Speech
# ---------------------------
engine = pyttsx3.init()
engine.setProperty("rate", 170)

voices = engine.getProperty("voices")
engine.setProperty("voice", voices[0].id)

def speak(text):
    engine.say(text)
    engine.runAndWait()

# ---------------------------
# Ask Gemini (TEXT ONLY)
# ---------------------------
def ask_gemini(prompt):
    response = client.models.generate_content(
        model="models/gemini-flash-latest",  # ✅ FIXED
        contents=prompt
    )
    return response.text

# ---------------------------
# Main Loop
# ---------------------------
print("Mini-Jarvis is ready.")
print("Type your message. Type 'exit' to quit.")

while True:
    user_input = input("You: ")

    if user_input.lower() == "exit":
        speak("Goodbye.")
        break

    ai_reply = ask_gemini(user_input)
    print("Jarvis:", ai_reply)
    speak(ai_reply)
