from flask import Flask, render_template, request, jsonify
import pyttsx3
from google import genai
from google.genai import types

app = Flask(__name__)

# ---------------------------
# Gemini Client
# ---------------------------
client = genai.Client()

chat = client.chats.create(
    model="models/gemini-flash-latest",
    config=types.GenerateContentConfig()
)

# ---------------------------
# Text-to-Speech
# ---------------------------
engine = pyttsx3.init()
engine.setProperty("rate", 165)

def speak(text):
    engine.say(text)
    engine.runAndWait()

# ---------------------------
# Routes
# ---------------------------
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    data = request.json
    user_text = data.get("text", "")

    if not user_text:
        return jsonify({"reply": "Empty message"})

    response = chat.send_message(user_text)

    reply = ""
    for part in response.parts:
        if part.text:
            reply += part.text

    # AI speaks on backend
    speak(reply)

    return jsonify({"reply": reply})

# ---------------------------
if __name__ == "__main__":
    app.run(debug=True)
