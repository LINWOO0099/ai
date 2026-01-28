import tkinter as tk
import time

root = tk.Tk()
root.title("Animated AI Agent")

label = tk.Label(root, text="Hello, I am Jarvis!", font=("Arial", 20))
label.pack(pady=50)

def animate_text():
    text = "Thinking..."
    label.config(text="")
    for char in text:
        label.config(text=label.cget("text") + char)
        root.update()
        time.sleep(0.1)

btn = tk.Button(root, text="Start Animation", command=animate_text)
btn.pack(pady=20)

root.mainloop()
