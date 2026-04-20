import json
import queue
import sounddevice as sd
from vosk import Model, KaldiRecognizer

MODEL_PATH = "models/vosk-model-small-en-us-0.15"
SAMPLE_RATE = 16000
BLOCKSIZE = 4000

audio_queue = queue.Queue()
stop_phrases = {"stop listening", "quit jarvis", "exit jarvis"}

def callback(indata, frames, time, status):
    try:
        audio_queue.put_nowait(bytes(indata))
    except queue.Full:
        pass

print("Available devices:")
print(sd.query_devices())
print()

model = Model(MODEL_PATH)
recognizer = KaldiRecognizer(model, SAMPLE_RATE)

print("Jarvis is listening...")
print('Say "stop listening" or press Ctrl+C to stop.\n')

stream = None

try:
    stream = sd.RawInputStream(
        samplerate=SAMPLE_RATE,
        blocksize=BLOCKSIZE,
        dtype="int16",
        channels=1,
        callback=callback,
        device=None,
        latency="high",
    )
    stream.start()

    running = True
    while running:
        try:
            data = audio_queue.get(timeout=0.25)
        except queue.Empty:
            continue

        if recognizer.AcceptWaveform(data):
            result = json.loads(recognizer.Result())
            text = result.get("text", "").strip()
            if text:
                print("You said:", text)
                if text in stop_phrases:
                    running = False

except KeyboardInterrupt:
    print("\nJarvis stopped with Ctrl+C.")

except Exception as e:
    print(f"\nError: {e}")

finally:
    if stream is not None:
        try:
            stream.stop()
            stream.close()
        except Exception:
            pass
    print("Jarvis stopped cleanly.")
