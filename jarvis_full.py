import os
import speech_recognition as sr
import sounddevice as sd
import numpy as np
from google import genai
import time
import keyboard  # optional: press key to activate

# Initialize Gemini client
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

# Conversation memory
conversation_history = []

# Listen from microphone
def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.adjust_for_ambient_noise(source, duration=0.5)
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

# Ask Gemini and get AI voice
def ask_gemini_audio(prompt):
    # Add user message to conversation
    conversation_history.append({"role": "user", "content": prompt})

    # Combine last 10 messages for context
    combined_prompt = ""
    for msg in conversation_history[-10:]:
        combined_prompt += f"{msg['role'].capitalize()}: {msg['content']}\n"
    combined_prompt += "Assistant:"

    # Generate AI voice response
    response = client.models.generate_audio(
        model="models/gemini-2.5-flash-native-audio-latest",
        input=combined_prompt,
        voice="alloy",
        format="wav"
    )

    # Add assistant response to memory
    conversation_history.append({"role": "assistant", "content": "[audio response]"})

    # Convert audio to numpy array
    audio_data = np.frombuffer(response.audio, dtype=np.int16)
    return audio_data, response.sample_rate

# Function to play audio
def play_audio(audio_data, sample_rate):
    sd.play(audio_data, sample_rate)
    sd.wait()

# Main loop
print("J.A.R.V.I.S. is ready. Press 'Space' or say 'Jarvis' to talk. Say 'exit' to quit.")

while True:
    # Manual key press activation
    if keyboard.is_pressed("space"):
        print("Activated by key press.")
        time.sleep(0.3)  # debounce

        query = listen()
        if query.lower() in ["exit", "quit", "stop"]:
            print("Jarvis: Goodbye!")
            break
        if query:
            audio, sr_rate = ask_gemini_audio(query)
            play_audio(audio, sr_rate)

    # Optional: continuous listening for wake word
    else:
        try:
            r = sr.Recognizer()
            with sr.Microphone() as source:
                r.adjust_for_ambient_noise(source, duration=0.5)
                audio = r.listen(source, timeout=1, phrase_time_limit=3)
            text = r.recognize_google(audio)
            if "jarvis" in text.lower():
                print("Activated by wake word: Jarvis")
                query = listen()
                if query.lower() in ["exit", "quit", "stop"]:
                    print("Jarvis: Goodbye!")
                    break
                if query:
                    audio, sr_rate = ask_gemini_audio(query)
                    play_audio(audio, sr_rate)
        except (sr.WaitTimeoutError, sr.UnknownValueError, sr.RequestError):
            pass  # continue listening
