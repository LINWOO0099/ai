import os
import speech_recognition as sr
import sounddevice as sd
import numpy as np
from google import genai

# Initialize Gemini client
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

# Conversation memory
conversation_history = []

# Listen from microphone
def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.adjust_for_ambient_noise(source, duration=1)
        audio = r.listen(source)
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

# Ask Gemini with memory context, return audio
def ask_gemini_audio(prompt):
    # Add user message to history
    conversation_history.append({"role": "user", "content": prompt})

    # Prepare the combined prompt for Gemini
    combined_prompt = ""
    for msg in conversation_history[-10:]:  # last 10 messages for context
        combined_prompt += f"{msg['role'].capitalize()}: {msg['content']}\n"
    combined_prompt += "Assistant:"

    # Generate audio response
    response = client.audio.speech.create(
        model="models/gemini-2.5-flash-native-audio-latest",
        input=combined_prompt,
        voice="alloy",
        format="wav"
    )

    # Store assistant's response in memory
    conversation_history.append({"role": "assistant", "content": "[audio response]"})

    # Convert audio to numpy array for playback
    audio_data = np.frombuffer(response.audio, dtype=np.int16)
    return audio_data, response.sample_rate

# Main loop
print("J.A.R.V.I.S. with memory is ready. Say 'exit' to quit.")

while True:
    query = listen()
    if query.lower() in ["exit", "quit", "stop"]:
        print("Jarvis: Goodbye!")
        break
    if query:
        audio, sr_rate = ask_gemini_audio(query)
        print("Jarvis is speaking...")
        sd.play(audio, sr_rate)
        sd.wait()
