import os
import time
import keyboard
import numpy as np
import speech_recognition as sr
import sounddevice as sd
from google import genai
from PIL import Image

# ---------------------------
# Initialize Gemini Client
# ---------------------------
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
conversation_history = []

# ---------------------------
# Voice Functions
# ---------------------------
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

def ask_gemini_audio(prompt, voice="serene"):
    conversation_history.append({"role": "user", "content": prompt})
    combined_prompt = ""
    for msg in conversation_history[-10:]:
        combined_prompt += f"{msg['role'].capitalize()}: {msg['content']}\n"
    combined_prompt += "Assistant:"

    response = client.models.generate_audio(
        model="models/gemini-2.5-flash-native-audio-latest",
        input=combined_prompt,
        voice=voice,
        format="wav"
    )
    conversation_history.append({"role": "assistant", "content": "[audio response]"})
    audio_data = np.frombuffer(response.audio, dtype=np.int16)
    return audio_data, response.sample_rate

def play_audio(audio_data, sample_rate):
    sd.play(audio_data, sample_rate)
    sd.wait()

# ---------------------------
# Image Generation
# ---------------------------
def generate_image(prompt, output_path="generated_image.png", base_image_path=None):
    contents = [prompt]
    if base_image_path:
        contents.insert(0, Image.open(base_image_path))
    response = client.models.generate_content(
        model="gemini-2.5-flash-image",
        contents=contents
    )
    for part in response.parts:
        if image := part.as_image():
            image.save(output_path)
            print(f"Image saved as {output_path}")
        elif part.text:
            print(part.text)

# ---------------------------
# Main Loop
# ---------------------------
print("Mini-Jarvis is ready.")
print("Press 'Space' to talk, 'I' to generate an image, 'Q' to quit.")

while True:
    try:
        # Voice activation
        if keyboard.is_pressed("space"):
            time.sleep(0.2)  # debounce
            query = listen()
            if query.lower() in ["exit", "quit", "stop"]:
                print("Jarvis: Goodbye!")
                break
            if query:
                audio, sr_rate = ask_gemini_audio(query, voice="serene")
                play_audio(audio, sr_rate)

        # Image generation
        elif keyboard.is_pressed("i"):
            time.sleep(0.2)  # debounce
            prompt = input("Enter image prompt: ")
            base_image = input("Optional base image path (or press Enter to skip): ") or None
            output_file = input("Output file name (default: generated_image.png): ") or "generated_image.png"
            generate_image(prompt, output_path=output_file, base_image_path=base_image)

        # Quit
        elif keyboard.is_pressed("q"):
            print("Exiting Mini-Jarvis...")
            break

        time.sleep(0.1)

    except KeyboardInterrupt:
        break
