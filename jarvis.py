import json
import os
import queue
import random
import socket
import subprocess
from datetime import datetime

import requests
import sounddevice as sd
from vosk import Model, KaldiRecognizer


# =========================
# Configuration
# =========================
VOSK_MODEL_PATH = "models/vosk-model-small-en-us-0.15"
OLLAMA_MODEL = "jarvis-mini"

SAMPLE_RATE = 16000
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
# Audio callback
# =========================
def callback(indata, frames, time, status):
    try:
        audio_queue.put_nowait(bytes(indata))
    except queue.Full:
        pass


# =========================
# Fast speech output
# =========================
def speak(text: str) -> None:
    text = text.strip()
    if not text:
        return

    subprocess.run(
        ["espeak-ng", "-s", "175", "-v", "en-us", text],
        check=False
    )


# =========================
# Ollama API
# =========================
def ask_jarvis(prompt: str) -> str:
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "keep_alive": "10m",
                "options": {
                    "temperature": 0.2,
                    "num_predict": 20
                }
            },
            timeout=60
        )
        response.raise_for_status()
        data = response.json()
        reply = data.get("response", "").strip()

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

    except Exception:
        return "I am having trouble answering that."


# =========================
# Built-in commands
# =========================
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

    if "ip" in prompt:
        try:
            ip = socket.gethostbyname(socket.gethostname())
            return f"My IP address is {ip}."
        except Exception:
            return "I could not get the IP address."

    if "temperature" in prompt:
        try:
            temp = os.popen("vcgencmd measure_temp").readline().strip()
            temp = temp.replace("temp=", "")
            return f"CPU temperature is {temp}."
        except Exception:
            return "I could not read the temperature."

    if "uptime" in prompt:
        try:
            uptime = os.popen("uptime -p").read().strip()
            return uptime
        except Exception:
            return "I could not get the uptime."

    if "internet" in prompt:
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=2)
            return "Internet is working."
        except Exception:
            return "Internet is not working."

    if "user" in prompt:
        try:
            return os.popen("whoami").read().strip()
        except Exception:
            return "I could not get the current user."

    if "reboot" in prompt:
        speak("Rebooting now.")
        os.system("sudo reboot")
        return "Rebooting."

    if "shutdown" in prompt or "turn off" in prompt:
        speak("Shutting down.")
        os.system("sudo shutdown now")
        return "Shutting down."

    return None


# =========================
# Main loop
# =========================
def main():
    print("Loading Vosk model...")
    model = Model(VOSK_MODEL_PATH)
    recognizer = KaldiRecognizer(model, SAMPLE_RATE)

    print("Jarvis is online.")
    print('Say "Jarvis" followed by your request.')
    print('Say "stop listening" to exit.\n')

    stream = None

    try:
        stream = sd.RawInputStream(
            samplerate=SAMPLE_RATE,
            blocksize=0,
            dtype="int16",
            channels=1,
            callback=callback,
            device=None,
            latency="low",
        )
        stream.start()

        while True:
            try:
                data = audio_queue.get(timeout=0.25)
            except queue.Empty:
                continue

            if not recognizer.AcceptWaveform(data):
                continue

            result = json.loads(recognizer.Result())
            text = result.get("text", "").strip().lower()

            if not text:
                continue

            print(f"You said: {text}")

            if text in STOP_PHRASES:
                speak("Goodbye.")
                break

            words = text.split()
            if not any(word in WAKE_WORDS for word in words):
                continue

            prompt = text
            for wake_word in WAKE_WORDS:
                prompt = prompt.replace(wake_word, "").strip()

            if not prompt:
                response = "Yes?"
                print(f"Jarvis: {response}")
                speak(response)
                continue

            response = handle_command(prompt)

            if response is None and len(prompt.split()) > 2:
                response = ask_jarvis(prompt)
            elif response is None:
                response = "I don't know."

            print(f"Jarvis: {response}")
            speak(random.choice(ACKNOWLEDGEMENTS) + " " + response)

    except KeyboardInterrupt:
        print("\nJarvis stopped.")

    except Exception as e:
        print(f"\nError: {e}")

    finally:
        if stream is not None:
            try:
                stream.stop()
                stream.close()
            except Exception:
                pass


if __name__ == "__main__":
    main()
