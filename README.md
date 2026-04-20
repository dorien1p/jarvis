# Jarvis Pi 🧠🎤

An offline AI voice assistant running on a Raspberry Pi 4.
Jarvis listens, processes locally, and responds with voice.

---

## ✨ Features

* 🎤 Speech recognition (Vosk)
* 🧠 Local AI (Ollama)
* 🔊 Voice output (espeak-ng / Piper)
* ⚡ Instant built-in commands
* 📴 Fully offline after setup
* 🖥️ Optional GUI

---

## 🚀 Quick Start

### 1. Clone Repo

```bash
git clone https://github.com/dorien1p/jarvis.git
cd jarvis
```

### 2. Setup Environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Install Dependencies

```bash
sudo apt update
sudo apt install espeak-ng portaudio19-dev python3-tk -y
```

### 4. Download Vosk Model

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

* `jarvis hello`
* `jarvis what time is it`
* `jarvis what day is it`
* `jarvis what is my ip address`
* `jarvis what is the cpu temperature`
* `stop listening`

---

## ⚡ Built-in Commands

Handled instantly (no AI delay):

* Time & Date
* IP Address
* CPU Temperature
* Uptime
* Internet Status
* Current User
* Shutdown / Reboot

---

## 🧠 AI Mode

Used only for complex questions:

* `jarvis tell me a joke`
* `jarvis explain recursion`

---

## 🔊 Voice Modes

**Fast Mode (default):**

* espeak-ng (instant response)

**Natural Mode:**

* Piper (better quality, slower)

---

## 🖥️ GUI

```bash
python jarvis_gui.py
```

---

## 🧪 Offline Capability

Jarvis runs fully offline using:

* Vosk
* Ollama
* espeak / Piper

---

## 📈 Weekly Progress Log

### Week 1 – System Setup

* Installed Raspberry Pi OS
* Connected monitor and verified display
* Configured HDMI audio
* Tested speaker output successfully

---

### Week 2 – Development Environment

* Created project directory (`jarvis-pi`)
* Set up Python virtual environment
* Installed dependencies
* Resolved package installation issues (PortAudio)

---

### Week 3 – Speech Recognition

* Installed Vosk
* Downloaded offline speech model
* Detected USB microphone
* Fixed invalid sample rate errors
* Resolved input overflow issues
* Implemented live speech recognition

---

### Week 4 – Speech Output

* Installed Piper TTS
* Verified voice output functionality
* Identified delay in speech response
* Switched to espeak-ng for faster performance

---

### Week 5 – AI Integration

* Installed Ollama
* Ran TinyLlama locally
* Tested AI responses
* Limited response length
* Reduced unnecessary output (“yapping”)

---

### Week 6 – Performance Optimization

* Replaced subprocess AI calls with Ollama API
* Implemented model keep-alive
* Reduced latency in responses
* Optimized audio stream settings

---

### Week 7 – Command System

* Implemented wake word detection (“jarvis”)
* Added stop phrase functionality
* Built command routing system
* Added built-in commands:

  * time
  * date
  * IP address
  * uptime
  * temperature
  * internet check
* Reduced dependency on AI for faster responses

---

### Week 8 – GUI & Finalization

* Built Tkinter GUI interface
* Added typed input support
* Implemented start/stop listening buttons
* Added real-time logs
* Improved usability and stability

---

### Final Status

* Speech Recognition ✅
* Voice Output ✅
* Local AI Integration ✅
* Offline Functionality ✅
* Command System ✅
* GUI Interface ✅

Jarvis is now a **fully functional offline voice assistant** running on Raspberry Pi 4.

---

## 🛠️ Troubleshooting

**No mic input**

```bash
python -m sounddevice
```

**No audio**

```bash
sudo apt install portaudio19-dev espeak-ng -y
```

**Slow speech**

* Use espeak-ng instead of Piper

---

## 🧭 Future Improvements

* Wake word (hands-free)
* Memory system
* GPIO hardware controls
* Smarter automation
* Improved voice quality
* Enhanced GUI dashboard

---

## 👤 Author

Dorien Parris
GitHub: https://github.com/dorien1p

---

## ⭐ License

MIT License
