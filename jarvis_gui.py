import json
import queue
import random
import subprocess
import threading
import tkinter as tk
from tkinter import ttk
from datetime import datetime

import sounddevice as sd
from vosk import Model, KaldiRecognizer


# =========================
# Configuration
# =========================
VOSK_MODEL_PATH = "models/vosk-model-small-en-us-0.15"
VOICE = "en_US-ryan-low"
OLLAMA_MODEL = "jarvis-mini"

SAMPLE_RATE = 16000
BLOCKSIZE = 4000

STOP_PHRASES = {"stop listening", "quit jarvis", "exit jarvis", "goodbye jarvis"}
WAKE_WORDS = {"jarvis"}

ACKNOWLEDGEMENTS = [
    "Alright.",
    "Okay.",
    "Got it.",
    "Sure."
]

audio_queue = queue.Queue()


# =========================
# Core functions
# =========================
def callback(indata, frames, time, status):
    try:
        audio_queue.put_nowait(bytes(indata))
    except queue.Full:
        pass


def speak(text: str) -> None:
    text = text.strip()
    if not text:
        return

    subprocess.run(
        ["python", "-m", "piper", "-m", VOICE, "-f", "out.wav", text],
        check=True
    )
    subprocess.run(["aplay", "out.wav"], check=True)


def ask_jarvis(prompt: str) -> str:
    result = subprocess.run(
        ["ollama", "run", OLLAMA_MODEL, prompt],
        capture_output=True,
        text=True
    )

    reply = result.stdout.strip()

    if not reply:
        return "I didn't get a response."

    reply = reply.split("\n")[0].strip()

    bad_starts = [
        "you are jarvis",
        "reply in one sentence",
        "user:",
        "jarvis:"
    ]

    lower_reply = reply.lower()
    for bad in bad_starts:
        if lower_reply.startswith(bad):
            return "I am having trouble answering that."

    words = reply.split()
    if len(words) > 12:
        reply = " ".join(words[:12]).rstrip(".,;:") + "."

    return reply


def handle_command(prompt: str) -> str | None:
    prompt = prompt.lower().strip()

    if prompt in {"hello", "hi", "hey"}:
        return "Hello."

    if "time" in prompt:
        return datetime.now().strftime("It is %I:%M %p.")

    if "date" in prompt or "day" in prompt:
        return datetime.now().strftime("Today is %A, %B %d.")

    if "name" in prompt:
        return "My name is Jarvis."

    return None


# =========================
# GUI App
# =========================
class JarvisGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Jarvis Pi")
        self.root.geometry("720x520")

        self.listening = False
        self.stream = None
        self.listener_thread = None

        self.model = Model(VOSK_MODEL_PATH)
        self.recognizer = KaldiRecognizer(self.model, SAMPLE_RATE)

        self.status_var = tk.StringVar(value="Offline")
        self.heard_var = tk.StringVar(value="...")
        self.reply_var = tk.StringVar(value="...")
        self.input_var = tk.StringVar()

        self.build_ui()

    def build_ui(self):
        main = ttk.Frame(self.root, padding=14)
        main.pack(fill="both", expand=True)

        ttk.Label(main, text="Jarvis Pi", font=("Arial", 18, "bold")).pack(anchor="w")

        status_frame = ttk.Frame(main)
        status_frame.pack(fill="x", pady=(10, 10))

        ttk.Label(status_frame, text="Status:", font=("Arial", 11, "bold")).pack(side="left")
        ttk.Label(status_frame, textvariable=self.status_var).pack(side="left", padx=(6, 0))

        btn_frame = ttk.Frame(main)
        btn_frame.pack(fill="x", pady=(0, 12))

        ttk.Button(btn_frame, text="Start Listening", command=self.start_listening).pack(side="left", padx=(0, 8))
        ttk.Button(btn_frame, text="Stop Listening", command=self.stop_listening).pack(side="left", padx=(0, 8))
        ttk.Button(btn_frame, text="Speak Test", command=lambda: self.safe_speak("Jarvis is online.")).pack(side="left")

        ttk.Label(main, text="You said:", font=("Arial", 11, "bold")).pack(anchor="w")
        ttk.Label(main, textvariable=self.heard_var, wraplength=680).pack(anchor="w", pady=(0, 12))

        ttk.Label(main, text="Jarvis:", font=("Arial", 11, "bold")).pack(anchor="w")
        ttk.Label(main, textvariable=self.reply_var, wraplength=680).pack(anchor="w", pady=(0, 12))

        ttk.Label(main, text="Type a message:", font=("Arial", 11, "bold")).pack(anchor="w")
        entry = ttk.Entry(main, textvariable=self.input_var)
        entry.pack(fill="x", pady=(4, 8))
        entry.bind("<Return>", lambda event: self.send_typed_message())

        ttk.Button(main, text="Ask Jarvis", command=self.send_typed_message).pack(anchor="w")

        self.log = tk.Text(main, height=12, wrap="word")
        self.log.pack(fill="both", expand=True, pady=(14, 0))
        self.log.insert("end", "Jarvis GUI ready.\n")
        self.log.configure(state="disabled")

    def write_log(self, message: str):
        self.log.configure(state="normal")
        self.log.insert("end", message + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def safe_speak(self, text: str):
        threading.Thread(target=speak, args=(text,), daemon=True).start()

    def process_prompt(self, prompt: str):
        response = handle_command(prompt)

        if response is None and len(prompt.split()) > 2:
            response = ask_jarvis(prompt)
        elif response is None:
            response = "I don't know."

        self.reply_var.set(response)
        self.write_log(f"Jarvis: {response}")
        self.safe_speak(random.choice(ACKNOWLEDGEMENTS) + " " + response)

    def send_typed_message(self):
        prompt = self.input_var.get().strip()
        if not prompt:
            return

        self.heard_var.set(prompt)
        self.write_log(f"You: {prompt}")
        self.input_var.set("")
        threading.Thread(target=self.process_prompt, args=(prompt,), daemon=True).start()

    def start_listening(self):
        if self.listening:
            return

        self.listening = True
        self.status_var.set("Listening")
        self.write_log("Listening started.")

        self.stream = sd.RawInputStream(
            samplerate=SAMPLE_RATE,
            blocksize=BLOCKSIZE,
            dtype="int16",
            channels=1,
            callback=callback,
            device=None,
            latency="high",
        )
        self.stream.start()

        self.listener_thread = threading.Thread(target=self.listen_loop, daemon=True)
        self.listener_thread.start()

    def stop_listening(self):
        self.listening = False
        self.status_var.set("Stopped")
        self.write_log("Listening stopped.")

        if self.stream is not None:
            try:
                self.stream.stop()
                self.stream.close()
            except Exception:
                pass
            self.stream = None

    def listen_loop(self):
        while self.listening:
            try:
                data = audio_queue.get(timeout=0.25)
            except queue.Empty:
                continue

            if not self.recognizer.AcceptWaveform(data):
                continue

            result = json.loads(self.recognizer.Result())
            text = result.get("text", "").strip().lower()

            if not text:
                continue

            self.root.after(0, self.heard_var.set, text)
            self.root.after(0, self.write_log, f"You said: {text}")

            if text in STOP_PHRASES:
                self.root.after(0, self.reply_var.set, "Goodbye.")
                self.root.after(0, self.write_log, "Jarvis: Goodbye.")
                self.safe_speak("Goodbye.")
                self.root.after(0, self.stop_listening)
                return

            words = text.split()
            if not any(word in WAKE_WORDS for word in words):
                continue

            prompt = text
            for wake_word in WAKE_WORDS:
                prompt = prompt.replace(wake_word, "").strip()

            if not prompt:
                response = "Yes?"
                self.root.after(0, self.reply_var.set, response)
                self.root.after(0, self.write_log, f"Jarvis: {response}")
                self.safe_speak(response)
                continue

            threading.Thread(target=self.process_prompt, args=(prompt,), daemon=True).start()


if __name__ == "__main__":
    root = tk.Tk()
    app = JarvisGUI(root)
    root.mainloop()
