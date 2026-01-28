import os
import sounddevice as sd
import numpy as np
from google import genai

# Initialize Gemini client
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

def speak_text(text):
    # Use generate_audio method
    response = client.models.generate_audio(
        model="models/gemini-2.5-flash-native-audio-latest",
        input=text,
        voice="alloy",   # AI voice
        format="wav"
    )

    # Convert audio bytes to numpy array
    audio_data = np.frombuffer(response.audio, dtype=np.int16)
    sample_rate = response.sample_rate

    # Play the audio
    sd.play(audio_data, sample_rate)
    sd.wait()

if __name__ == "__main__":
    text = input("Enter text to speak: ")
    speak_text(text)

