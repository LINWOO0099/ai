from google import genai
import os
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
conversation_history = []

while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit"]:
        print("Assistant: Goodbye!")
        break

    conversation_history.append({"role": "user", "content": user_input})

    combined_prompt = ""
    for msg in conversation_history[-10:]:
        combined_prompt += f"{msg['role'].capitalize()}: {msg['content']}\n"
    combined_prompt += "Assistant:"

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=combined_prompt
    )

    assistant_text = response.text
    print(f"Assistant: {assistant_text}")
    conversation_history.append({"role": "assistant", "content": assistant_text})
