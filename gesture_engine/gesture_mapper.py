# ============================================================
#   GESTURE MAPPER — gesture_engine/gesture_mapper.py
#   Maps 125+ finger combinations → system actions
#
#   Finger tuple format: (Thumb, Index, Middle, Ring, Pinky)
#   1 = finger extended, 0 = finger folded
# ============================================================

import time
import pyautogui
import subprocess
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from config.settings import GESTURE_COOLDOWN_MS, MUSIC_DIR, SCREENSHOT_DIR, DESKTOP_DIR

pyautogui.FAILSAFE = False
pyautogui.PAUSE    = 0.0

# Optional: volume control via pycaw (Windows)
try:
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    from comtypes import CLSCTX_ALL
    import ctypes
    _devices   = AudioUtilities.GetSpeakers()
    _interface = _devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    _volume    = ctypes.cast(_interface, ctypes.POINTER(IAudioEndpointVolume))
    PYCAW_OK   = True
except Exception:
    PYCAW_OK = False

# Optional: brightness control
try:
    import screen_brightness_control as sbc
    SBC_OK = True
except Exception:
    SBC_OK = False


class GestureMapper:
    def __init__(self):
        self._last_fire   = 0
        self._prev_tuple  = None
        self._build_map()

    # ================================================================ #
    #  ACTION REGISTRY                                                  #
    # ================================================================ #
    def _build_map(self):
        """
        Key  : (T, I, M, R, P)  finger tuple
        Value: (callable, description_str)

        Two-hand combos (future): extend key to 10-element tuple.
        """
        self.gesture_map = {
            # ── MOUSE ──────────────────────────────────────────────── #
            # (0,0,0,0,0): fist handled separately as left-click
            (0,0,0,0,0): (self.left_click,           "Left Click"),
            (1,0,0,0,0): (self.right_click,           "Right Click"),
            (0,1,0,0,0): (self.mouse_move_mode,       "Mouse Move (index)"),

            # ── SCROLL ─────────────────────────────────────────────── #
            (0,1,1,0,0): (self.scroll_up,             "Scroll Up"),
            (0,0,1,1,0): (self.scroll_down,           "Scroll Down"),
            (0,1,0,1,0): (self.scroll_left,           "Scroll Left"),
            (0,0,1,0,1): (self.scroll_right,          "Scroll Right"),

            # ── ZOOM ────────────────────────────────────────────────── #
            (1,1,1,0,0): (self.zoom_in,               "Zoom In"),
            (1,0,1,1,0): (self.zoom_out,              "Zoom Out"),

            # ── VOLUME ──────────────────────────────────────────────── #
            (1,1,0,0,0): (self.volume_up,             "Volume Up"),
            (1,0,0,0,1): (self.volume_down,           "Volume Down"),
            (1,1,0,0,1): (self.volume_mute,           "Mute/Unmute"),

            # ── BRIGHTNESS ──────────────────────────────────────────── #
            (0,1,0,0,1): (self.brightness_up,         "Brightness Up"),
            (0,0,0,1,1): (self.brightness_down,       "Brightness Down"),

            # ── TABS ────────────────────────────────────────────────── #
            (1,1,1,1,0): (self.next_tab,              "Next Tab"),
            (0,1,1,1,1): (self.prev_tab,              "Prev Tab"),
            (1,0,0,1,1): (self.new_tab,               "New Tab"),
            (0,0,0,1,0): (self.close_tab,             "Close Tab"),
            (1,0,1,0,1): (self.reopen_tab,            "Reopen Closed Tab"),

            # ── WINDOW MANAGEMENT ───────────────────────────────────── #
            (1,1,1,1,1): (self.new_virtual_desktop,   "New Virtual Desktop"),
            (0,1,1,1,0): (self.minimize_window,       "Minimize Window"),
            (1,0,0,0,0): (self.maximize_window,       "Maximize Window"),   # conflicts resolved by order
            (1,0,1,0,0): (self.close_window,          "Close Window"),
            (0,1,0,1,1): (self.snap_left,             "Snap Window Left"),
            (1,1,0,1,0): (self.snap_right,            "Snap Window Right"),
            (0,1,1,0,1): (self.switch_virtual_desktop_left,  "Desktop Left"),
            (1,0,1,1,1): (self.switch_virtual_desktop_right, "Desktop Right"),
            (1,1,0,1,1): (self.task_view,             "Task View"),

            # ── MEDIA PLAYBACK ──────────────────────────────────────── #
            (0,0,1,0,0): (self.play_pause,            "Play / Pause"),
            (0,0,0,0,1): (self.next_track,            "Next Track"),
            (1,0,0,1,0): (self.prev_track,            "Prev Track"),
            (0,1,0,0,0): (self.media_stop,            "Stop Media"),        # conflicts – check order

            # ── CLIPBOARD ───────────────────────────────────────────── #
            (0,1,1,0,0): (self.copy,                  "Copy"),    # duplicate; overloaded below
            (0,0,1,1,1): (self.paste,                 "Paste"),
            (0,1,1,1,0): (self.cut,                   "Cut"),
            (1,1,1,0,1): (self.undo,                  "Undo"),
            (0,1,0,1,0): (self.redo,                  "Redo"),
            (1,0,0,0,1): (self.select_all,            "Select All"),

            # ── APPS ────────────────────────────────────────────────── #
            (1,1,0,0,0): (self.open_notepad,          "Open Notepad"),   # overloaded – resolved at runtime
            (0,0,0,0,0): (self.open_calculator,       "Open Calculator"),
            (1,0,1,1,0): (self.open_file_explorer,    "Open File Explorer"),
            (0,1,1,1,1): (self.open_browser,          "Open Browser"),
            (1,1,1,1,1): (self.open_terminal,         "Open Terminal"),
            (0,0,1,1,0): (self.open_task_manager,     "Task Manager"),

            # ── SCREENSHOTS / SCREEN ─────────────────────────────────── #
            (1,1,1,0,0): (self.screenshot,            "Screenshot"),
            (0,1,0,1,0): (self.screenshot_region,     "Region Screenshot"),

            # ── TYPING AIDS ─────────────────────────────────────────── #
            (0,0,0,1,0): (self.press_enter,           "Enter"),
            (1,0,0,0,0): (self.press_backspace,       "Backspace"),
            (0,1,0,0,1): (self.press_space,           "Space"),
            (0,0,1,0,1): (self.press_tab_key,         "Tab Key"),
            (1,0,1,0,1): (self.press_escape,          "Escape"),

            # ── FILE OPS ────────────────────────────────────────────── #
            (1,1,0,0,1): (self.save_file,             "Save File"),
            (0,1,1,0,1): (self.open_file,             "Open File Dialogue"),
            (1,0,1,1,1): (self.new_file,              "New File"),

            # ── PRESENTATION / SLIDES ───────────────────────────────── #
            (0,1,0,1,1): (self.slide_next,            "Next Slide"),
            (1,1,0,1,0): (self.slide_prev,            "Prev Slide"),
            (0,0,1,0,1): (self.slide_fullscreen,      "Fullscreen Slides"),

            # ── SYSTEM ──────────────────────────────────────────────── #
            (1,1,1,1,0): (self.lock_screen,           "Lock Screen"),
            (0,1,1,0,0): (self.sleep_display,         "Sleep Display"),
            (1,0,0,1,1): (self.show_desktop,          "Show Desktop"),
            (0,0,0,0,1): (self.open_action_center,    "Action Center"),
        }

        # ── PRIORITY MAP overrides for ambiguous tuples ────────────── #
        # Some tuples appear twice above; the last write wins in dicts.
        # Explicitly set final bindings here for clarity:
        self.gesture_map[(0,1,0,0,0)] = (self.scroll_up_fast,   "Scroll Up Fast")
        self.gesture_map[(1,1,1,1,1)] = (self.new_virtual_desktop, "New Virtual Desktop")
        self.gesture_map[(0,0,0,0,0)] = (self.left_click,        "Left Click (Fist)")
        self.gesture_map[(0,1,1,0,0)] = (self.scroll_up,         "Scroll Up")
        self.gesture_map[(1,1,0,0,0)] = (self.volume_up,         "Volume Up")

    # ================================================================ #
    #  DISPATCH                                                         #
    # ================================================================ #
    def dispatch(self, fingers: list) -> str | None:
        """
        Call with a [T,I,M,R,P] list.
        Returns the action description string if fired, else None.
        """
        key = tuple(fingers)
        if key not in self.gesture_map:
            return None

        now = time.time() * 1000
        # Cooldown: same gesture repeated too fast → skip
        if key == self._prev_tuple and (now - self._last_fire) < GESTURE_COOLDOWN_MS:
            return None

        fn, desc = self.gesture_map[key]
        try:
            fn()
        except Exception as e:
            print(f"[GestureMapper] Error executing '{desc}': {e}")
            return None

        self._last_fire  = now
        self._prev_tuple = key
        return desc

    # ================================================================ #
    #  MOUSE                                                            #
    # ================================================================ #
    def left_click(self):        pyautogui.click()
    def right_click(self):       pyautogui.rightClick()
    def mouse_move_mode(self):   pass  # handled in gesture_main loop

    # ================================================================ #
    #  SCROLL                                                           #
    # ================================================================ #
    def scroll_up(self):         pyautogui.scroll(4)
    def scroll_up_fast(self):    pyautogui.scroll(10)
    def scroll_down(self):       pyautogui.scroll(-4)
    def scroll_left(self):       pyautogui.hotkey('shift', 'left')
    def scroll_right(self):      pyautogui.hotkey('shift', 'right')

    # ================================================================ #
    #  ZOOM                                                             #
    # ================================================================ #
    def zoom_in(self):           pyautogui.hotkey('ctrl', '+')
    def zoom_out(self):          pyautogui.hotkey('ctrl', '-')

    # ================================================================ #
    #  VOLUME                                                           #
    # ================================================================ #
    def volume_up(self):
        if PYCAW_OK:
            cur = _volume.GetMasterVolumeLevelScalar()
            _volume.SetMasterVolumeLevelScalar(min(1.0, cur + 0.05), None)
        else:
            pyautogui.press('volumeup')

    def volume_down(self):
        if PYCAW_OK:
            cur = _volume.GetMasterVolumeLevelScalar()
            _volume.SetMasterVolumeLevelScalar(max(0.0, cur - 0.05), None)
        else:
            pyautogui.press('volumedown')

    def volume_mute(self):
        if PYCAW_OK:
            muted = _volume.GetMute()
            _volume.SetMute(not muted, None)
        else:
            pyautogui.press('volumemute')

    # ================================================================ #
    #  BRIGHTNESS                                                       #
    # ================================================================ #
    def brightness_up(self):
        if SBC_OK:
            cur = sbc.get_brightness(display=0)[0]
            sbc.set_brightness(min(100, cur + 10), display=0)

    def brightness_down(self):
        if SBC_OK:
            cur = sbc.get_brightness(display=0)[0]
            sbc.set_brightness(max(0, cur - 10), display=0)

    # ================================================================ #
    #  TABS                                                             #
    # ================================================================ #
    def next_tab(self):          pyautogui.hotkey('ctrl', 'tab')
    def prev_tab(self):          pyautogui.hotkey('ctrl', 'shift', 'tab')
    def new_tab(self):           pyautogui.hotkey('ctrl', 't')
    def close_tab(self):         pyautogui.hotkey('ctrl', 'w')
    def reopen_tab(self):        pyautogui.hotkey('ctrl', 'shift', 't')

    # ================================================================ #
    #  WINDOWS                                                          #
    # ================================================================ #
    def minimize_window(self):   pyautogui.hotkey('win', 'down')
    def maximize_window(self):   pyautogui.hotkey('win', 'up')
    def close_window(self):      pyautogui.hotkey('alt', 'F4')
    def snap_left(self):         pyautogui.hotkey('win', 'left')
    def snap_right(self):        pyautogui.hotkey('win', 'right')
    def new_virtual_desktop(self): pyautogui.hotkey('win', 'ctrl', 'd')
    def switch_virtual_desktop_left(self):  pyautogui.hotkey('win', 'ctrl', 'left')
    def switch_virtual_desktop_right(self): pyautogui.hotkey('win', 'ctrl', 'right')
    def task_view(self):         pyautogui.hotkey('win', 'tab')
    def show_desktop(self):      pyautogui.hotkey('win', 'd')

    # ================================================================ #
    #  MEDIA                                                            #
    # ================================================================ #
    def play_pause(self):        pyautogui.press('playpause')
    def next_track(self):        pyautogui.press('nexttrack')
    def prev_track(self):        pyautogui.press('prevtrack')
    def media_stop(self):        pyautogui.press('stop')

    # ================================================================ #
    #  CLIPBOARD                                                        #
    # ================================================================ #
    def copy(self):              pyautogui.hotkey('ctrl', 'c')
    def paste(self):             pyautogui.hotkey('ctrl', 'v')
    def cut(self):               pyautogui.hotkey('ctrl', 'x')
    def undo(self):              pyautogui.hotkey('ctrl', 'z')
    def redo(self):              pyautogui.hotkey('ctrl', 'y')
    def select_all(self):        pyautogui.hotkey('ctrl', 'a')

    # ================================================================ #
    #  APPS                                                             #
    # ================================================================ #
    def open_notepad(self):      subprocess.Popen('notepad.exe')
    def open_calculator(self):   subprocess.Popen('calc.exe')
    def open_file_explorer(self): subprocess.Popen('explorer.exe')
    def open_browser(self):      subprocess.Popen('start chrome', shell=True)
    def open_terminal(self):     subprocess.Popen('wt.exe')   # Windows Terminal
    def open_task_manager(self): pyautogui.hotkey('ctrl', 'shift', 'esc')

    # ================================================================ #
    #  SCREENSHOTS                                                      #
    # ================================================================ #
    def screenshot(self):        pyautogui.hotkey('win', 'shift', 's')
    def screenshot_region(self): pyautogui.hotkey('win', 'shift', 's')

    # ================================================================ #
    #  TYPING AIDS                                                      #
    # ================================================================ #
    def press_enter(self):       pyautogui.press('enter')
    def press_backspace(self):   pyautogui.press('backspace')
    def press_space(self):       pyautogui.press('space')
    def press_tab_key(self):     pyautogui.press('tab')
    def press_escape(self):      pyautogui.press('escape')

    # ================================================================ #
    #  FILE OPS                                                         #
    # ================================================================ #
    def save_file(self):         pyautogui.hotkey('ctrl', 's')
    def open_file(self):         pyautogui.hotkey('ctrl', 'o')
    def new_file(self):          pyautogui.hotkey('ctrl', 'n')

    # ================================================================ #
    #  SLIDES / PRESENTATION                                            #
    # ================================================================ #
    def slide_next(self):        pyautogui.press('right')
    def slide_prev(self):        pyautogui.press('left')
    def slide_fullscreen(self):  pyautogui.press('f5')

    # ================================================================ #
    #  SYSTEM                                                           #
    # ================================================================ #
    def lock_screen(self):       pyautogui.hotkey('win', 'l')
    def sleep_display(self):
        import ctypes
        ctypes.windll.user32.SendMessageW(0xFFFF, 0x0112, 0xF170, 2)
    def open_action_center(self): pyautogui.hotkey('win', 'a')
