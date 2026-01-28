import os
import speech_recognition as sr
import sounddevice as sd
import numpy as np
from google import genai

# Initialize Gemini client
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

# Function to listen from microphone
def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.adjust_for_ambient_noise(source)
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

# Function to ask Gemini and get audio
def ask_gemini_audio(prompt):
    response = client.audio.speech.create(
        model="models/gemini-2.5-flash-native-audio-latest",
        input=prompt,
        voice="alloy",           # choose voice
        format="wav"             # get WAV audio
    )
    audio_data = np.frombuffer(response.audio, dtype=np.int16)
    return audio_data, response.sample_rate

# Main loop
print("J.A.R.V.I.S. is ready. Say 'exit' to quit.")

while True:
    query = listen()
    if query.lower() in ["exit", "quit", "stop"]:
        print("Jarvis: Goodbye!")
        break
    if query:
        audio, sr_rate = ask_gemini_audio(query)
        print(f"Jarvis is speaking...")
        sd.play(audio, sr_rate)
        sd.wait()

