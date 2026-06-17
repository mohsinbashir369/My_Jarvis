# ============================================================
#   AIR WRITER — gesture_engine/air_writer.py
#   Draw letters in the air → recognised → typed on screen
#
#   Controls:
#     Index finger only  → draw stroke
#     ✌️ Two fingers     → confirm/commit current letter
#     Fist (0,0,0,0,0)  → clear canvas
#     Index + Pinky      → space
#     Index + Ring       → backspace
#     Index + Thumb      → toggle air-write mode on/off
# ============================================================

import cv2
import numpy as np
import pyautogui
import time
from collections import deque
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from config.settings import AIR_WRITE_SMOOTHING


class AirWriter:
    CANVAS_ALPHA = 0.55           # how strongly the trail blends over video
    STROKE_COLOR = (0, 100, 255)  # BGR orange-red
    CONFIRM_COLOR = (0, 255, 120) # flash on commit
    TRAIL_LEN    = 600

    def __init__(self, frame_shape=(480, 640)):
        self.h, self.w = frame_shape[:2]
        self.canvas   = np.zeros((self.h, self.w, 3), dtype=np.uint8)
        self.trail    = deque(maxlen=self.TRAIL_LEN)
        self.active   = False        # air-write mode toggle
        self.buffer   = []           # collected characters before sending
        self._prev_pt = None
        self._flash   = 0            # timestamp of last commit flash

    # ------------------------------------------------------------------ #
    def toggle(self):
        self.active = not self.active
        if not self.active:
            self.clear()
        return self.active

    # ------------------------------------------------------------------ #
    def update(self, index_tip_norm, frame):
        """
        Call every frame.
        index_tip_norm: normalised (x,y) from MediaPipe landmark, or None
        frame         : BGR numpy array (modified in-place)
        Returns       : (frame, confirmed_char_or_None)
        """
        if not self.active:
            return frame, None

        confirmed = None

        if index_tip_norm is not None:
            px = int(index_tip_norm.x * self.w)
            py = int(index_tip_norm.y * self.h)

            if self._prev_pt:
                cv2.line(self.canvas, self._prev_pt, (px, py),
                         self.STROKE_COLOR, 6, cv2.LINE_AA)
            self.trail.append((px, py))
            self._prev_pt = (px, py)
        else:
            self._prev_pt = None

        # Fade old strokes gradually
        self.canvas = (self.canvas * 0.94).astype(np.uint8)

        # Flash overlay on recent commit
        if time.time() - self._flash < 0.25:
            overlay = frame.copy()
            cv2.rectangle(overlay, (0,0), (self.w, self.h), self.CONFIRM_COLOR, -1)
            frame = cv2.addWeighted(frame, 0.85, overlay, 0.15, 0)

        # Blend canvas onto frame
        mask = self.canvas.astype(bool).any(axis=2)
        frame[mask] = cv2.addWeighted(
            frame, 1 - self.CANVAS_ALPHA,
            self.canvas, self.CANVAS_ALPHA, 0)[mask]

        # HUD
        self._draw_hud(frame)
        return frame, confirmed

    # ------------------------------------------------------------------ #
    def commit(self):
        """
        Analyse current stroke and type the recognised character.
        Returns recognised char string (or '' if unrecognised).
        """
        char = self._recognise_stroke()
        if char:
            pyautogui.write(char, interval=0.03)
            self.buffer.append(char)
            self._flash = time.time()
        self.clear_stroke()
        return char

    # ------------------------------------------------------------------ #
    def clear_stroke(self):
        self.canvas   = np.zeros((self.h, self.w, 3), dtype=np.uint8)
        self.trail.clear()
        self._prev_pt = None

    def clear(self):
        self.clear_stroke()
        self.buffer.clear()

    # ------------------------------------------------------------------ #
    def _draw_hud(self, frame):
        status = "AIR WRITE: ON" if self.active else "AIR WRITE: OFF"
        col    = (0, 255, 120) if self.active else (80, 80, 80)
        cv2.putText(frame, status, (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, col, 2)
        typed = "Typed: " + "".join(self.buffer[-20:])
        cv2.putText(frame, typed, (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        cv2.putText(frame, "✌ = commit  |  Fist = clear  |  I+P = space  |  I+R = backspace",
                    (10, self.h - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)

    # ================================================================== #
    #  STROKE RECOGNITION                                                 #
    #  Rule-based geometry analyser — no ML needed                       #
    # ================================================================== #
    def _recognise_stroke(self):
        pts = list(self.trail)
        if len(pts) < 10:
            return ''

        pts_arr = np.array(pts, dtype=np.float32)
        x_min, y_min = pts_arr.min(axis=0)
        x_max, y_max = pts_arr.max(axis=0)
        W = x_max - x_min + 1
        H = y_max - y_min + 1
        aspect = W / H if H else 1

        # Normalise to 0-1
        norm = (pts_arr - [x_min, y_min]) / [W, H]
        start = norm[0]
        end   = norm[-1]
        mid   = norm[len(norm)//2]

        dx_total = end[0] - start[0]
        dy_total = end[1] - start[1]

        # Direction helpers
        goes_right  = dx_total >  0.4
        goes_left   = dx_total < -0.4
        goes_down   = dy_total >  0.4
        goes_up     = dy_total < -0.4
        roughly_vert = abs(dy_total) > abs(dx_total) * 1.5
        roughly_horiz = abs(dx_total) > abs(dy_total) * 1.5
        is_wide = aspect > 1.8
        is_tall = aspect < 0.55

        # Curvature: variance of direction changes
        dirs = np.diff(norm, axis=0)
        angles = np.arctan2(dirs[:,1], dirs[:,0])
        angle_var = np.var(np.diff(angles))

        curved   = angle_var > 0.15
        very_curved = angle_var > 0.50

        # ── Letter rules (simplified geometric heuristics) ─────────── #
        if very_curved and is_wide:
            if start[0] < 0.3 and end[0] < 0.3:
                return 'o'
            return 'c' if goes_right else 'e'

        if roughly_vert and goes_down and not curved:
            return 'l'

        if roughly_vert and goes_up and not curved:
            return 'i'

        if roughly_horiz and goes_right and not curved:
            return '-'

        if goes_down and goes_right and not curved:
            return '/'  # diagonal – could be part of letters

        if goes_down and goes_left and not curved:
            return '\\'

        # V shape: down then up
        if mid[1] > 0.7 and start[1] < 0.4 and end[1] < 0.4:
            return 'v' if not curved else 'u'

        # ∩ shape: up then down
        if mid[1] < 0.3 and start[1] > 0.6 and end[1] > 0.6:
            return 'n'

        # S / Z shape: high variance + wide
        if very_curved and is_wide and dx_total > 0.2:
            return 's'

        if curved and roughly_vert and goes_down:
            if start[0] > 0.5:
                return 'j'
            return 'f'

        if curved and is_tall:
            if mid[0] > 0.6:
                return 'd'
            elif mid[0] < 0.4:
                return 'b'
            return 'p'

        if curved and goes_right and goes_down:
            return 'r'

        if curved and goes_left and goes_down:
            return 'q'

        if curved and roughly_horiz:
            return 'z'

        if not curved and abs(dx_total) < 0.2 and abs(dy_total) < 0.2:
            return '.'

        # Numbers
        if is_wide and not curved and goes_right:
            return '1'
        if is_tall and very_curved:
            return '8'

        # Fallback
        return '?'
