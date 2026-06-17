# ============================================================
#   FINGER TRACKER — gesture_engine/finger_tracker.py
#   Uses MediaPipe Hands to detect landmarks + finger states
# ============================================================

import cv2
import mediapipe as mp
import math
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from config.settings import (GESTURE_DETECTION_CONF, GESTURE_TRACKING_CONF,
                              GESTURE_MAX_HANDS)


class FingerTracker:
    # MediaPipe landmark indices
    WRIST       = 0
    THUMB_CMC   = 1;  THUMB_MCP  = 2;  THUMB_IP   = 3;  THUMB_TIP  = 4
    INDEX_MCP   = 5;  INDEX_PIP  = 6;  INDEX_DIP  = 7;  INDEX_TIP  = 8
    MIDDLE_MCP  = 9;  MIDDLE_PIP = 10; MIDDLE_DIP = 11; MIDDLE_TIP = 12
    RING_MCP    = 13; RING_PIP   = 14; RING_DIP   = 15; RING_TIP   = 16
    PINKY_MCP   = 17; PINKY_PIP  = 18; PINKY_DIP  = 19; PINKY_TIP  = 20

    def __init__(self):
        self._mp_hands = mp.solutions.hands
        self._mp_draw  = mp.solutions.drawing_utils
        self._mp_style = mp.solutions.drawing_styles
        self.hands = self._mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=GESTURE_MAX_HANDS,
            min_detection_confidence=GESTURE_DETECTION_CONF,
            min_tracking_confidence=GESTURE_TRACKING_CONF,
        )

    # ------------------------------------------------------------------ #
    def process(self, frame):
        """Return (annotated_frame, list_of_landmark_lists)."""
        rgb    = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self.hands.process(rgb)
        all_lm = []
        if result.multi_hand_landmarks:
            for hand_lm in result.multi_hand_landmarks:
                self._mp_draw.draw_landmarks(
                    frame, hand_lm,
                    self._mp_hands.HAND_CONNECTIONS,
                    self._mp_style.get_default_hand_landmarks_style(),
                    self._mp_style.get_default_hand_connections_style(),
                )
                all_lm.append(hand_lm.landmark)
        return frame, all_lm

    # ------------------------------------------------------------------ #
    def fingers_up(self, lm):
        """
        Returns [thumb, index, middle, ring, pinky]
        1 = extended, 0 = folded
        """
        fingers = []
        # Thumb: compare x-axis (mirrored camera)
        fingers.append(1 if lm[self.THUMB_TIP].x < lm[self.THUMB_IP].x else 0)
        # Four fingers: tip y < pip y means extended
        for tip, pip in [(8,6), (12,10), (16,14), (20,18)]:
            fingers.append(1 if lm[tip].y < lm[pip].y else 0)
        return fingers  # [T, I, M, R, P]

    # ------------------------------------------------------------------ #
    def distance(self, lm, idx_a, idx_b):
        """Euclidean distance between two landmarks (0‒1 normalised)."""
        a, b = lm[idx_a], lm[idx_b]
        return math.hypot(a.x - b.x, a.y - b.y)

    # ------------------------------------------------------------------ #
    def pixel_pos(self, lm, idx, w, h):
        """Convert normalised landmark to pixel coordinates."""
        pt = lm[idx]
        return int(pt.x * w), int(pt.y * h)

    # ------------------------------------------------------------------ #
    def hand_open_score(self, lm):
        """Returns 0.0 (fist) – 1.0 (fully open); uses avg finger extension."""
        tips_pips = [(8,6),(12,10),(16,14),(20,18)]
        score = sum(1 for t,p in tips_pips if lm[t].y < lm[p].y) / 4.0
        return score
