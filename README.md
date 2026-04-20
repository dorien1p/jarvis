# Jarvis Pi 🧠🎤

An **offline AI voice assistant** running on a Raspberry Pi 4.
Jarvis listens, processes locally, and responds with voice — no internet required after setup.

---

## ✨ Features

* 🎤 Speech Recognition (Vosk)
* 🧠 Local AI (Ollama + TinyLlama)
* 🔊 Voice Output (espeak-ng / Piper)
* ⚡ Instant Built-in Commands
* 📴 Works Fully Offline
* 🖥️ Optional GUI Interface

---

## 🚀 Quick Start

### 1. Clone Repo

```bash
git clone https://github.com/dorien1p/jarvis.git
cd jarvis
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Install System Dependencies

```bash
sudo apt update
sudo apt install espeak-ng portaudio19-dev python3-tk -y
```

### 4. Download Speech Model

```bash
mkdir -p models
cd models
wget https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip
unzip vosk-model-small-en-us-0.15.zip
cd ..
```

### 5. Install Ollama

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama run tinyllama
```

### 6. Run Jarvis

```bash
python jarvis.py
```

---

## 🗣️ Commands

Try saying:

* jarvis hello
* jarvis what time is it
* jarvis what day is it
* jarvis what is my ip address
* stop listening

---

## ⚡ Built-in Commands

These run instantly without AI:

* Time & Date
* IP Address
* CPU Temperature
* Uptime
* Internet Status
* Shutdown / Reboot

---

## 🧠 AI Mode

For complex questions:

* jarvis tell me a joke
* jarvis explain recursion

Uses local AI model via Ollama.

---

## 🔊 Voice Options

Fast Mode (default):

* espeak-ng → instant response

Natural Mode:

* Piper → higher quality voice

---

## 🖥️ GUI (Optional)

```bash
python jarvis_gui.py
```

---

## 🧪 Offline Capability

Jarvis works fully offline using:

* Vosk (speech recognition)
* Ollama (local AI)
* espeak / Piper (speech)

---

## 📦 Requirements

* Raspberry Pi 4 (4GB recommended)
* Raspberry Pi OS (64-bit)
* USB microphone
* Speaker or HDMI audio

---

## 🛠️ Troubleshooting

* No mic input → run: python -m sounddevice
* No audio → install portaudio19-dev
* Slow speech → switch to espeak-ng
* AI rambling → use limited model settings

---

## 🧭 Future Improvements

* Wake word detection
* Memory system
* GPIO controls
* Automation features
* Enhanced GUI

---

## 👤 Author

Dorien Parris
GitHub: https://github.com/dorien1p

---

## ⭐ License

MIT License
