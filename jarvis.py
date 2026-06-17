# ============================================================
#   JARVIS — jarvis.py
#   Main entry point: voice engine + gesture engine combined
#
#   Usage:
#     python jarvis.py            # voice + gesture (full)
#     python jarvis.py --voice    # voice only
#     python jarvis.py --gesture  # gesture only
# ============================================================

import sys
import os
import threading
import time
import datetime
import random
import argparse

# ── Path setup ──────────────────────────────────────────────── #
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

# ── Speech ──────────────────────────────────────────────────── #
import pyttsx3
import speech_recognition as sr

# ── Internal modules ────────────────────────────────────────── #
from config.settings import (
    ASSISTANT_NAME, USER_NAME, WAKE_WORD,
    TTS_RATE, TTS_VOLUME, TTS_VOICE_INDEX,
    SR_LANGUAGE, SR_TIMEOUT, SR_PHRASE_LIMIT
)
from voice_engine.command_parser import CommandParser
from voice_engine.tasks.all_tasks import TASK_REGISTRY


# ================================================================ #
#  TTS ENGINE                                                      #
# ================================================================ #
class Speaker:
    def __init__(self):
        self._engine = pyttsx3.init()
        self._engine.setProperty('rate',   TTS_RATE)
        self._engine.setProperty('volume', TTS_VOLUME)
        voices = self._engine.getProperty('voices')
        if voices and TTS_VOICE_INDEX < len(voices):
            self._engine.setProperty('voice', voices[TTS_VOICE_INDEX].id)
        self._lock = threading.Lock()

    def say(self, text: str):
        print(f"[{ASSISTANT_NAME}] {text}")
        with self._lock:
            self._engine.say(text)
            self._engine.runAndWait()


# ================================================================ #
#  MICROPHONE LISTENER                                             #
# ================================================================ #
class Listener:
    def __init__(self):
        self._recogniser = sr.Recognizer()
        self._recogniser.dynamic_energy_threshold = True
        self._recogniser.pause_threshold = 0.8

    def listen(self, timeout=SR_TIMEOUT, phrase_limit=SR_PHRASE_LIMIT) -> str | None:
        with sr.Microphone() as src:
            self._recogniser.adjust_for_ambient_noise(src, duration=0.3)
            try:
                audio = self._recogniser.listen(
                    src, timeout=timeout, phrase_time_limit=phrase_limit)
                text = self._recogniser.recognize_google(
                    audio, language=SR_LANGUAGE)
                return text.lower().strip()
            except sr.WaitTimeoutError:
                return None
            except sr.UnknownValueError:
                return None
            except sr.RequestError as e:
                print(f"[Listener] Recognition service error: {e}")
                return None


# ================================================================ #
#  JARVIS CORE                                                     #
# ================================================================ #
class Jarvis:
    def __init__(self, voice_mode=True, gesture_mode=True):
        self.voice_mode   = voice_mode
        self.gesture_mode = gesture_mode
        self.running      = False

        self.speaker  = Speaker()
        self.listener = Listener()
        self.parser   = CommandParser(TASK_REGISTRY)

        self._gesture_thread = None
        self._last_intent    = None

    # ---------------------------------------------------------------- #
    def speak(self, text: str):
        self.speaker.say(text)

    # ---------------------------------------------------------------- #
    def greet(self):
        hour = datetime.datetime.now().hour
        if hour < 12:
            period = "morning"
        elif hour < 17:
            period = "afternoon"
        else:
            period = "evening"
        self.speak(
            f"Good {period}, {USER_NAME}. "
            f"I am {ASSISTANT_NAME}, your AI desktop assistant. "
            f"Voice commands and gesture control are ready. "
            f"Say my name or a command to begin."
        )

    # ---------------------------------------------------------------- #
    def _start_gesture_engine(self):
        from gesture_engine.gesture_main import run_gesture_engine
        try:
            run_gesture_engine(show_window=True)
        except Exception as e:
            print(f"[GestureEngine] Error: {e}")

    # ---------------------------------------------------------------- #
    def _launch_gesture_thread(self):
        if self._gesture_thread and self._gesture_thread.is_alive():
            return
        self._gesture_thread = threading.Thread(
            target=self._start_gesture_engine, daemon=True)
        self._gesture_thread.start()
        print("[Jarvis] Gesture engine launched in background thread.")

    # ---------------------------------------------------------------- #
    def execute(self, text: str) -> str:
        """Parse text → intent → run task. Returns spoken response."""
        intent, query = self.parser.parse(text)
        self._last_intent = intent

        task_fn = TASK_REGISTRY.get(intent, TASK_REGISTRY['unknown'])

        # Inject speak callback so tasks can vocalise inline
        try:
            response = task_fn(query=query, speak=self.speak)
        except Exception as e:
            response = f"Error running {intent}: {e}"
            print(f"[Jarvis] {response}")

        return response or ""

    # ---------------------------------------------------------------- #
    def _voice_loop(self):
        """Continuous voice-listening loop with wake-word detection."""
        print(f"[Jarvis] Voice loop active. Say '{WAKE_WORD}' or speak a command.")
        awake = False   # True after wake word heard (or always-on mode)

        while self.running:
            heard = self.listener.listen()
            if heard is None:
                continue

            print(f"[Heard] {heard}")

            # ── Wake-word check ──────────────────────────────────── #
            if WAKE_WORD in heard:
                awake = True
                responses = [
                    f"Yes, {USER_NAME}?",
                    "At your service!",
                    "Ready.",
                    "How can I help?",
                ]
                self.speak(random.choice(responses))
                continue

            if not awake:
                # Allow a small set of commands without wake word
                always_on = ['screenshot', 'time', 'date', 'joke',
                             'start gesture', 'stop gesture']
                if not any(kw in heard for kw in always_on):
                    continue

            # ── Execute ─────────────────────────────────────────── #
            self.execute(heard)

            # Reset awake state after command unless in always-on
            awake = False

    # ---------------------------------------------------------------- #
    def run(self):
        self.running = True
        self.greet()

        threads = []

        if self.voice_mode:
            vt = threading.Thread(target=self._voice_loop, daemon=True)
            vt.start()
            threads.append(vt)

        if self.gesture_mode:
            self._launch_gesture_thread()

        print("\n" + "="*55)
        print(f"  {ASSISTANT_NAME.upper()} IS RUNNING")
        print(f"  Voice : {'ON' if self.voice_mode else 'OFF'}")
        print(f"  Gesture: {'ON' if self.gesture_mode else 'OFF'}")
        print("  Press Ctrl+C to quit")
        print("="*55 + "\n")

        try:
            while self.running:
                time.sleep(0.5)
        except KeyboardInterrupt:
            self.running = False
            self.speak(f"Shutting down. Goodbye, {USER_NAME}.")
            print("[Jarvis] Stopped.")


# ================================================================ #
#  CLI ENTRY                                                       #
# ================================================================ #
def main():
    ap = argparse.ArgumentParser(description="Jarvis AI Desktop Assistant")
    ap.add_argument('--voice',   action='store_true', help='Voice mode only')
    ap.add_argument('--gesture', action='store_true', help='Gesture mode only')
    args = ap.parse_args()

    if args.voice and not args.gesture:
        voice_mode, gesture_mode = True, False
    elif args.gesture and not args.voice:
        voice_mode, gesture_mode = False, True
    else:
        voice_mode, gesture_mode = True, True   # default: both

    jarvis = Jarvis(voice_mode=voice_mode, gesture_mode=gesture_mode)
    jarvis.run()


if __name__ == "__main__":
    main()
