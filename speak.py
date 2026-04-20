import subprocess
import sys
VOICE = "en_US-amy-medium"
#VOICE = "en_US-lessac-medium"
#VOICE = "en_US-libritts_r-medium"
#VOICE = "en_US-ryan-low"

def speak(text: str) -> None:
    subprocess.run(
        ["python", "-m", "piper", "-m", VOICE, text],
        check=True
    )

if __name__ == "__main__":
    text = " ".join(sys.argv[1:]).strip()
    if not text:
        text = "Hello. Jaimie is online."
    speak(text)
