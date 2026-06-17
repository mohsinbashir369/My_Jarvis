# ============================================================
#   GESTURE MAIN — gesture_engine/gesture_main.py
#   Runs the webcam loop; handles all gesture modes
#
#   MODES:
#     NAVIGATE  – move mouse with index finger
#     CONTROL   – map finger combos → system actions
#     AIRWRITE  – draw letters in the air to type
#
#   Key shortcuts (OpenCV window focused):
#     Q  → quit
#     M  → cycle mode
#     C  → clear air-write canvas
# ============================================================

import cv2
import numpy as np
import pyautogui
import time
import threading
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config.settings import (GESTURE_CAMERA_INDEX, AIR_WRITE_SMOOTHING)
from gesture_engine.finger_tracker import FingerTracker
from gesture_engine.gesture_mapper import GestureMapper
from gesture_engine.air_writer import AirWriter

pyautogui.FAILSAFE = False

MODES = ["CONTROL", "NAVIGATE", "AIRWRITE"]


class GestureEngine:
    def __init__(self):
        self.tracker  = FingerTracker()
        self.mapper   = GestureMapper()
        self.mode_idx = 0
        self.running  = False
        self._writer  = None          # created after first frame (needs shape)
        self._smooth_x = 0
        self._smooth_y = 0
        self._screen_w, self._screen_h = pyautogui.size()

    # ------------------------------------------------------------------ #
    @property
    def mode(self):
        return MODES[self.mode_idx]

    def cycle_mode(self):
        self.mode_idx = (self.mode_idx + 1) % len(MODES)

    # ------------------------------------------------------------------ #
    def run(self, show_window=True):
        cap = cv2.VideoCapture(GESTURE_CAMERA_INDEX)
        if not cap.isOpened():
            print("[GestureEngine] Cannot open camera.")
            return

        self.running = True
        print("[GestureEngine] Starting… press Q in window to quit, M to cycle mode.")

        while self.running:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            h, w  = frame.shape[:2]

            if self._writer is None:
                self._writer = AirWriter(frame_shape=(h, w))

            frame, lm_list = self.tracker.process(frame)

            action_label = ""
            if lm_list:
                lm      = lm_list[0]
                fingers = self.tracker.fingers_up(lm)

                # ── Check for mode-switch combos first ── #
                # Thumb + Pinky + all others folded = cycle mode
                if fingers == [1, 0, 0, 0, 1]:
                    self.cycle_mode()
                    time.sleep(0.6)

                elif self.mode == "NAVIGATE":
                    self._navigate_mode(lm, fingers, w, h)
                    action_label = "NAVIGATE"

                elif self.mode == "CONTROL":
                    result = self.mapper.dispatch(fingers)
                    if result:
                        action_label = result

                elif self.mode == "AIRWRITE":
                    frame, action_label = self._airwrite_mode(lm, fingers, frame)

            # ── HUD overlay ────────────────────────────────────────── #
            self._draw_mode_hud(frame, action_label)

            if show_window:
                cv2.imshow("Jarvis Gesture Engine", frame)
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('m'):
                    self.cycle_mode()
                elif key == ord('c') and self._writer:
                    self._writer.clear()

        cap.release()
        cv2.destroyAllWindows()
        self.running = False

    # ================================================================ #
    #  NAVIGATE MODE                                                    #
    # ================================================================ #
    def _navigate_mode(self, lm, fingers, w, h):
        # Index only → move mouse
        if fingers[1] == 1 and sum(fingers) == 1:
            ix, iy = self.tracker.pixel_pos(lm, 8, w, h)
            sx = int(np.interp(ix, [w//8, 7*w//8], [0, self._screen_w]))
            sy = int(np.interp(iy, [h//8, 7*h//8], [0, self._screen_h]))
            self._smooth_x += (sx - self._smooth_x) / AIR_WRITE_SMOOTHING
            self._smooth_y += (sy - self._smooth_y) / AIR_WRITE_SMOOTHING
            pyautogui.moveTo(int(self._smooth_x), int(self._smooth_y))

        # Index + Middle → left click
        elif fingers[1] == 1 and fingers[2] == 1 and sum(fingers) == 2:
            dist = self.tracker.distance(lm, 8, 12)
            if dist < 0.04:
                pyautogui.click()
                time.sleep(0.3)

        # Thumb + Index → right click
        elif fingers[0] == 1 and fingers[1] == 1 and sum(fingers) == 2:
            pyautogui.rightClick()
            time.sleep(0.4)

        # Three fingers → scroll up
        elif fingers[1:4] == [1,1,1] and sum(fingers) == 3:
            pyautogui.scroll(5)

        # Ring + Pinky → scroll down
        elif fingers[3] == 1 and fingers[4] == 1 and sum(fingers) == 2:
            pyautogui.scroll(-5)

    # ================================================================ #
    #  AIR WRITE MODE                                                   #
    # ================================================================ #
    def _airwrite_mode(self, lm, fingers, frame):
        label = "✍ AIR WRITE"
        index_tip = lm[8] if fingers[1] == 1 else None

        # Index only → draw
        if fingers == [0, 1, 0, 0, 0]:
            frame, _ = self._writer.update(index_tip, frame)

        # Index + Middle → commit character
        elif fingers == [0, 1, 1, 0, 0]:
            char = self._writer.commit()
            label = f"Commit → '{char}'"

        # Fist → clear canvas
        elif fingers == [0, 0, 0, 0, 0]:
            self._writer.clear_stroke()
            label = "Canvas cleared"

        # Index + Pinky → space
        elif fingers == [0, 1, 0, 0, 1]:
            pyautogui.press('space')
            self._writer.clear_stroke()
            label = "SPACE"

        # Index + Ring → backspace
        elif fingers == [0, 1, 0, 1, 0]:
            pyautogui.press('backspace')
            self._writer.clear_stroke()
            label = "BACKSPACE"

        # Index + Thumb → Enter
        elif fingers == [1, 1, 0, 0, 0]:
            pyautogui.press('enter')
            label = "ENTER"

        else:
            frame, _ = self._writer.update(None, frame)

        return frame, label

    # ================================================================ #
    #  HUD                                                              #
    # ================================================================ #
    def _draw_mode_hud(self, frame, action_label):
        h, w = frame.shape[:2]
        colors = {"CONTROL": (0,200,255), "NAVIGATE": (0,255,100), "AIRWRITE": (255,100,0)}
        col = colors.get(self.mode, (255,255,255))

        # Mode badge
        cv2.rectangle(frame, (w-160, 0), (w, 40), (20,20,20), -1)
        cv2.putText(frame, self.mode, (w-155, 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, col, 2)

        # Action label
        if action_label:
            cv2.rectangle(frame, (0, h-40), (w, h), (20,20,20), -1)
            cv2.putText(frame, action_label, (10, h-12),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255,255,255), 2)

        # Cheatsheet toggle hint
        cv2.putText(frame, "M=mode  Q=quit  C=clear", (10, h-50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150,150,150), 1)


# ------------------------------------------------------------------ #
def run_gesture_engine(show_window=True):
    engine = GestureEngine()
    engine.run(show_window=show_window)


def run_gesture_thread():
    """Launch gesture engine in background thread (called from jarvis.py)."""
    t = threading.Thread(target=run_gesture_engine, daemon=True)
    t.start()
    return t


if __name__ == "__main__":
    run_gesture_engine()
