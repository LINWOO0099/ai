from flask import Flask, render_template, request, jsonify
from google import genai
import os

app = Flask(__name__)

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
conversation_history = []

@app.route("/")
def home():
    return render_template("index.html")  # save the above HTML as templates/index.html

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    user_input = data.get("text", "")

    conversation_history.append({"role": "user", "content": user_input})

    # Combine last 10 messages
    combined_prompt = ""
    for msg in conversation_history[-10:]:
        combined_prompt += f"{msg['role'].capitalize()}: {msg['content']}\n"
    combined_prompt += "Assistant:"

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=combined_prompt
    )

    assistant_text = response.text
    conversation_history.append({"role": "assistant", "content": assistant_text})
    return jsonify({"reply": assistant_text})

if __name__ == "__main__":
    app.run(debug=True)
