# 🤖 JARVIS — AI Desktop Voice + Gesture Assistant

> **500+ voice commands • 125+ hand gestures • Air writing • Real-time hardware control**

Built on top of [kishanrajput23's Jarvis](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant) with a complete gesture engine, air-writing module, expanded voice task library, and a modular architecture for easy extension.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🎙️ **Voice Commands** | 500+ commands via SpeechRecognition + intent parser |
| 🤚 **Gesture Control** | 125+ hand gestures via MediaPipe + OpenCV |
| ✍️ **Air Writing** | Draw letters in the air → typed on screen |
| 🖥️ **System Control** | Volume, brightness, shutdown, lock, screenshot |
| 🪟 **Window Manager** | Snap, minimize, virtual desktops, Task View |
| 🌐 **Web & Search** | Google, YouTube, Wikipedia, Wolfram Alpha |
| 📂 **File Operations** | Create, delete, zip, navigate folders |
| 🎵 **Media** | Play/pause, next/prev track, Spotify, VLC |
| 🔔 **Timers & Reminders** | Voice-set alarms and countdown timers |
| 💻 **System Stats** | CPU, RAM, disk, battery, IP, ping |
| 🎭 **Fun** | Jokes, quotes, facts, coin flip, dice roll |

---

## 📁 Project Structure

```
Jarvis/
├── jarvis.py                        # ← Main entry point
├── setup.bat                        # ← Run once to install
├── run.bat                          # ← Double-click to start
├── requirements.txt
│
├── config/
│   └── settings.py                  # ← YOUR SETTINGS HERE
│
├── gesture_engine/
│   ├── gesture_main.py              # Webcam loop + mode manager
│   ├── gesture_mapper.py            # 125+ gesture → action map
│   ├── finger_tracker.py            # MediaPipe hand tracking
│   ├── air_writer.py                # Air handwriting module
│   └── GESTURE_REFERENCE.md        # Full gesture cheat sheet
│
└── voice_engine/
    ├── command_parser.py            # NLP intent router
    └── tasks/
        └── all_tasks.py            # 500+ task implementations
```

---

## 🚀 Quick Start

### 1. Download & Extract
Download the ZIP and extract to a folder of your choice.

### 2. Install (one time)
```bash
# Double-click setup.bat   OR   run in terminal:
setup.bat
```

### 3. Configure (optional)
Edit `config/settings.py`:
```python
USER_NAME   = "YourName"        # How Jarvis addresses you
WAKE_WORD   = "jarvis"          # Say this to activate
TTS_RATE    = 180               # Speech speed
MUSIC_DIR   = r"C:\Users\You\Music"
```

### 4. Run
```bash
# Double-click run.bat   OR:
env\Scripts\activate
python jarvis.py
```

---

## 🎙️ Voice Commands (Sample)

| Say... | Action |
|---|---|
| "Jarvis, what time is it?" | Tells current time |
| "Open Chrome" | Launches Chrome |
| "Search YouTube for lo-fi music" | YouTube search |
| "Take a screenshot" | Saves to Pictures/Screenshots |
| "Volume up / down" | Adjusts system volume |
| "Set timer for 5 minutes" | Background countdown |
| "Start gesture engine" | Opens camera window |
| "Tell me a joke" | Random programmer joke |
| "What is the weather in Mumbai" | Opens Google weather |
| "Create folder Reports" | New folder on Desktop |
| "Shutdown" | Shuts down in 10 sec |
| "Lock screen" | Locks Windows |
| "New virtual desktop" | Creates new Win10/11 desktop |
| "CPU usage" | Reports current CPU % |
| "Generate password" | 16-char secure password → clipboard |

---

## 🤚 Gesture Modes

Switch modes by showing **Thumb + Pinky** `[1 0 0 0 1]`

### CONTROL Mode (default)
Map finger combinations to system actions.

| Gesture | Action |
|---|---|
| `[0 1 1 0 0]` Index+Middle | Scroll Up |
| `[0 0 1 1 0]` Middle+Ring | Scroll Down |
| `[1 1 0 0 0]` Thumb+Index | Volume Up |
| `[1 1 1 1 1]` All fingers | New Virtual Desktop |
| `[0 0 0 0 0]` Fist | Left Click |
| `[1 0 1 0 0]` Thumb+Middle | Close Window |
| `[1 1 1 1 0]` 4 fingers | Next Tab |
| `[0 0 1 0 0]` Middle only | Play/Pause |

→ See `gesture_engine/GESTURE_REFERENCE.md` for all 125+

### NAVIGATE Mode
Move your mouse with your index finger. Pinch index+middle to click.

### AIRWRITE Mode
Draw letters in the air with your index finger.
- ✌️ Index + Middle → commit letter
- Fist → clear stroke
- Index + Pinky → Space
- Index + Ring → Backspace
- Thumb + Index → Enter

---

## 🔧 Adding Custom Voice Commands

In `voice_engine/command_parser.py`, add a pattern:
```python
(r'\bmy custom phrase\b', 'my_custom_intent'),
```

In `voice_engine/tasks/all_tasks.py`, add the function:
```python
def my_custom_intent(query=None, speak=None):
    # your code here
    return _r("Done!", speak)
```

Add to `TASK_REGISTRY`:
```python
'my_custom_intent': my_custom_intent,
```

---

## 🤚 Adding Custom Gestures

In `gesture_engine/gesture_mapper.py`, add to `_build_map()`:
```python
(1, 0, 1, 0, 0): (self.my_custom_action, "My Custom Action"),
```

Add the method:
```python
def my_custom_action(self):
    pyautogui.hotkey('ctrl', 'shift', 'p')  # or any action
```

---

## 📦 Dependencies

| Library | Purpose |
|---|---|
| `mediapipe` | Hand landmark detection |
| `opencv-python` | Webcam capture & display |
| `SpeechRecognition` | Microphone → text |
| `pyttsx3` | Text → speech (offline) |
| `pyautogui` | Mouse, keyboard, screenshot |
| `pycaw` | Windows volume control |
| `screen-brightness-control` | Display brightness |
| `wikipedia` | Wikipedia summaries |
| `psutil` | CPU, RAM, battery stats |
| `pyjokes` | Programmer jokes |

---

## ⚙️ Requirements

- **OS**: Windows 10 / 11
- **Python**: 3.10+
- **Webcam**: Required for gesture engine
- **Microphone**: Required for voice engine
- **Internet**: For web search, Wikipedia, weather

---

## 🗺️ Roadmap

- [ ] ML-based gesture classifier (TensorFlow) for custom gestures
- [ ] Two-hand gesture support (20-finger combos)
- [ ] Air writing with CNN letter recognition
- [ ] WhatsApp/Telegram message sending via API
- [ ] Google Calendar integration
- [ ] Multi-monitor support
- [ ] Plugin system for community extensions

---

## 🙏 Credits

Base project: [kishanrajput23/Jarvis-Desktop-Voice-Assistant](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant)

Extended with gesture engine, air writing, 500+ voice tasks, and modular architecture.
