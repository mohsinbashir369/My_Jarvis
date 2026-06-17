# ============================================================
#   JARVIS CONFIG — settings.py
#   Edit these values to personalise your assistant
# ============================================================

# --- Assistant Identity ---
ASSISTANT_NAME   = "Jarvis"
USER_NAME        = "Boss"          # how Jarvis addresses you
WAKE_WORD        = "jarvis"        # say this to activate voice mode

# --- Voice Settings ---
TTS_RATE         = 180             # words per minute
TTS_VOLUME       = 1.0             # 0.0 – 1.0
TTS_VOICE_INDEX  = 0               # 0 = first installed voice

# --- Speech Recognition ---
SR_LANGUAGE      = "en-IN"         # recognition locale
SR_TIMEOUT       = 5               # seconds to wait for speech
SR_PHRASE_LIMIT  = 10              # max seconds per phrase

# --- Gesture Engine ---
GESTURE_CAMERA_INDEX      = 0      # webcam index (0 = default)
GESTURE_DETECTION_CONF    = 0.80   # 0.0 – 1.0
GESTURE_TRACKING_CONF     = 0.80
GESTURE_MAX_HANDS         = 1
GESTURE_COOLDOWN_MS       = 400    # ms between repeated gesture fires
AIR_WRITE_SMOOTHING       = 6      # higher = smoother cursor

# --- Paths (Windows defaults) ---
import os
MUSIC_DIR        = os.path.join(os.path.expanduser("~"), "Music")
DOWNLOADS_DIR    = os.path.join(os.path.expanduser("~"), "Downloads")
DESKTOP_DIR      = os.path.join(os.path.expanduser("~"), "Desktop")
SCREENSHOT_DIR   = os.path.join(os.path.expanduser("~"), "Pictures", "Screenshots")

# --- API Keys (fill in yours) ---
WOLFRAM_APP_ID   = "YOUR_WOLFRAM_ALPHA_APP_ID"
NEWS_API_KEY     = "YOUR_NEWS_API_KEY"
WEATHER_API_KEY  = "YOUR_OPENWEATHER_API_KEY"
