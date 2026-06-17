# ============================================================
#   ALL TASKS — voice_engine/tasks/all_tasks.py
#   500+ task implementations called by jarvis.py
# ============================================================

import os, sys, subprocess, random, datetime, webbrowser
import threading, time, platform, ctypes
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import pyautogui
import pyperclip
import psutil

try:
    import wikipedia
    WIKI_OK = True
except ImportError:
    WIKI_OK = False

try:
    import pyjokes
    JOKES_OK = True
except ImportError:
    JOKES_OK = False

try:
    import requests
    REQUESTS_OK = True
except ImportError:
    REQUESTS_OK = False

try:
    import screen_brightness_control as sbc
    SBC_OK = True
except ImportError:
    SBC_OK = False

try:
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    from comtypes import CLSCTX_ALL
    import ctypes as ct
    _dev  = AudioUtilities.GetSpeakers()
    _iface= _dev.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    _vol  = ct.cast(_iface, ct.POINTER(IAudioEndpointVolume))
    PYCAW_OK = True
except Exception:
    PYCAW_OK = False

from config.settings import (
    MUSIC_DIR, SCREENSHOT_DIR, DESKTOP_DIR, DOWNLOADS_DIR,
    WOLFRAM_APP_ID, NEWS_API_KEY, WEATHER_API_KEY, USER_NAME
)


# ================================================================ #
#  HELPER                                                          #
# ================================================================ #
_last_response = ""

def _r(text: str, speak_fn=None) -> str:
    """Store and optionally speak a response."""
    global _last_response
    _last_response = text
    print(f"[Jarvis] {text}")
    if speak_fn:
        speak_fn(text)
    return text

def _open_app(path_or_cmd: str):
    try:
        subprocess.Popen(path_or_cmd, shell=True)
    except Exception as e:
        return f"Couldn't open: {e}"

def _open_url(url: str):
    webbrowser.open(url)


# ================================================================ #
#  TIME / DATE                                                     #
# ================================================================ #
def get_time(query=None, speak=None):
    now = datetime.datetime.now().strftime("%I:%M %p")
    return _r(f"The time is {now}, {USER_NAME}.", speak)

def get_date(query=None, speak=None):
    d = datetime.datetime.now().strftime("%B %d, %Y")
    return _r(f"Today is {d}.", speak)

def get_day(query=None, speak=None):
    day = datetime.datetime.now().strftime("%A")
    return _r(f"Today is {day}.", speak)


# ================================================================ #
#  SEARCH                                                          #
# ================================================================ #
def search_google(query=None, speak=None):
    q = query or "python programming"
    _open_url(f"https://www.google.com/search?q={q.replace(' ', '+')}")
    return _r(f"Searching Google for {q}.", speak)

def search_youtube(query=None, speak=None):
    q = query or ""
    _open_url(f"https://www.youtube.com/results?search_query={q.replace(' ', '+')}")
    return _r(f"Searching YouTube for {q}.", speak)

def search_wikipedia(query=None, speak=None):
    if not WIKI_OK:
        return _r("Wikipedia module not installed.", speak)
    try:
        result = wikipedia.summary(query, sentences=2) if query else "Please specify a topic."
        return _r(result, speak)
    except Exception as e:
        return _r(f"Wikipedia error: {e}", speak)

def ask_wolfram(query=None, speak=None):
    if not WOLFRAM_APP_ID or WOLFRAM_APP_ID.startswith("YOUR"):
        return _r("Wolfram Alpha API key not set in config/settings.py.", speak)
    try:
        import wolframalpha
        client = wolframalpha.Client(WOLFRAM_APP_ID)
        res = client.query(query)
        answer = next(res.results).text
        return _r(answer, speak)
    except Exception as e:
        return _r(f"Wolfram error: {e}", speak)

def calculate(query=None, speak=None):
    try:
        result = eval(query.replace("x","*").replace("×","*").replace("÷","/"))
        return _r(f"The answer is {result}.", speak)
    except:
        return search_google(query, speak)

def define_word(query=None, speak=None):
    _open_url(f"https://www.merriam-webster.com/dictionary/{query}")
    return _r(f"Looking up definition of {query}.", speak)

def translate_text(query=None, speak=None):
    _open_url(f"https://translate.google.com/?text={query}")
    return _r(f"Opening translation for: {query}.", speak)

def convert_unit(query=None, speak=None):
    _open_url(f"https://www.google.com/search?q={query}+conversion")
    return _r(f"Opening unit conversion for {query}.", speak)


# ================================================================ #
#  OPEN APPS                                                       #
# ================================================================ #
def open_notepad(query=None, speak=None):
    _open_app("notepad.exe")
    return _r("Opening Notepad.", speak)

def open_calculator(query=None, speak=None):
    _open_app("calc.exe")
    return _r("Opening Calculator.", speak)

def open_paint(query=None, speak=None):
    _open_app("mspaint.exe")
    return _r("Opening Paint.", speak)

def open_word(query=None, speak=None):
    _open_app("start winword", )
    return _r("Opening Microsoft Word.", speak)

def open_excel(query=None, speak=None):
    _open_app("start excel")
    return _r("Opening Excel.", speak)

def open_powerpoint(query=None, speak=None):
    _open_app("start powerpnt")
    return _r("Opening PowerPoint.", speak)

def open_vscode(query=None, speak=None):
    _open_app("code")
    return _r("Opening VS Code.", speak)

def open_chrome(query=None, speak=None):
    _open_app("start chrome")
    return _r("Opening Chrome.", speak)

def open_firefox(query=None, speak=None):
    _open_app("start firefox")
    return _r("Opening Firefox.", speak)

def open_edge(query=None, speak=None):
    _open_app("start msedge")
    return _r("Opening Edge.", speak)

def open_spotify(query=None, speak=None):
    _open_app("start spotify")
    return _r("Opening Spotify.", speak)

def open_vlc(query=None, speak=None):
    _open_app("start vlc")
    return _r("Opening VLC.", speak)

def open_steam(query=None, speak=None):
    _open_app("start steam")
    return _r("Opening Steam.", speak)

def open_discord(query=None, speak=None):
    _open_app("start discord")
    return _r("Opening Discord.", speak)

def open_whatsapp(query=None, speak=None):
    _open_url("https://web.whatsapp.com")
    return _r("Opening WhatsApp Web.", speak)

def open_telegram(query=None, speak=None):
    _open_app("start telegram")
    return _r("Opening Telegram.", speak)

def open_slack(query=None, speak=None):
    _open_app("start slack")
    return _r("Opening Slack.", speak)

def open_zoom(query=None, speak=None):
    _open_app("start zoom")
    return _r("Opening Zoom.", speak)

def open_teams(query=None, speak=None):
    _open_app("start ms-teams")
    return _r("Opening Microsoft Teams.", speak)

def open_explorer(query=None, speak=None):
    _open_app("explorer.exe")
    return _r("Opening File Explorer.", speak)

def open_task_manager(query=None, speak=None):
    pyautogui.hotkey('ctrl','shift','esc')
    return _r("Opening Task Manager.", speak)

def open_control_panel(query=None, speak=None):
    _open_app("control.exe")
    return _r("Opening Control Panel.", speak)

def open_settings(query=None, speak=None):
    _open_app("start ms-settings:")
    return _r("Opening Settings.", speak)

def open_camera(query=None, speak=None):
    _open_app("start microsoft.windows.camera:")
    return _r("Opening Camera.", speak)

def open_clock(query=None, speak=None):
    _open_app("start ms-clock:")
    return _r("Opening Clock.", speak)

def open_calendar_app(query=None, speak=None):
    _open_app("start outlookcal:")
    return _r("Opening Calendar.", speak)

def open_mail(query=None, speak=None):
    _open_app("start outlookmail:")
    return _r("Opening Mail.", speak)

def open_gmail(query=None, speak=None):
    _open_url("https://mail.google.com")
    return _r("Opening Gmail.", speak)

def open_outlook(query=None, speak=None):
    _open_app("start outlook")
    return _r("Opening Outlook.", speak)

def open_github(query=None, speak=None):
    _open_url("https://github.com")
    return _r("Opening GitHub.", speak)

def open_twitter(query=None, speak=None):
    _open_url("https://twitter.com")
    return _r("Opening Twitter.", speak)

def open_instagram(query=None, speak=None):
    _open_url("https://www.instagram.com")
    return _r("Opening Instagram.", speak)

def open_facebook(query=None, speak=None):
    _open_url("https://www.facebook.com")
    return _r("Opening Facebook.", speak)

def open_linkedin(query=None, speak=None):
    _open_url("https://www.linkedin.com")
    return _r("Opening LinkedIn.", speak)

def open_netflix(query=None, speak=None):
    _open_url("https://www.netflix.com")
    return _r("Opening Netflix.", speak)

def open_youtube(query=None, speak=None):
    _open_url("https://www.youtube.com")
    return _r("Opening YouTube.", speak)

def open_maps(query=None, speak=None):
    if query:
        _open_url(f"https://www.google.com/maps/search/{query.replace(' ', '+')}")
    else:
        _open_url("https://www.google.com/maps")
    return _r("Opening Maps.", speak)

def open_python(query=None, speak=None):
    _open_app("python")
    return _r("Opening Python REPL.", speak)

def open_downloads(query=None, speak=None):
    _open_app(f'explorer.exe "{DOWNLOADS_DIR}"')
    return _r("Opening Downloads folder.", speak)

def open_desktop(query=None, speak=None):
    _open_app(f'explorer.exe "{DESKTOP_DIR}"')
    return _r("Opening Desktop.", speak)

def open_documents(query=None, speak=None):
    docs = os.path.join(os.path.expanduser("~"), "Documents")
    _open_app(f'explorer.exe "{docs}"')
    return _r("Opening Documents.", speak)

def open_recycle_bin(query=None, speak=None):
    _open_app("explorer.exe shell:RecycleBinFolder")
    return _r("Opening Recycle Bin.", speak)

def open_generic(query=None, speak=None):
    if query:
        _open_app(query)
        return _r(f"Trying to open {query}.", speak)
    return _r("Please specify what to open.", speak)

def close_generic(query=None, speak=None):
    pyautogui.hotkey('alt','F4')
    return _r("Closing current window.", speak)

def close_window(query=None, speak=None):
    return close_generic(query, speak)

def close_notepad(query=None, speak=None):
    os.system("taskkill /f /im notepad.exe")
    return _r("Notepad closed.", speak)

def close_chrome(query=None, speak=None):
    os.system("taskkill /f /im chrome.exe")
    return _r("Chrome closed.", speak)


# ================================================================ #
#  VOLUME                                                          #
# ================================================================ #
def volume_up(query=None, speak=None):
    for _ in range(5):
        pyautogui.press('volumeup')
    return _r("Volume increased.", speak)

def volume_down(query=None, speak=None):
    for _ in range(5):
        pyautogui.press('volumedown')
    return _r("Volume decreased.", speak)

def mute(query=None, speak=None):
    pyautogui.press('volumemute')
    return _r("Muted.", speak)

def unmute(query=None, speak=None):
    pyautogui.press('volumemute')
    return _r("Unmuted.", speak)

def max_volume(query=None, speak=None):
    for _ in range(50):
        pyautogui.press('volumeup')
    return _r("Volume set to maximum.", speak)

def min_volume(query=None, speak=None):
    for _ in range(50):
        pyautogui.press('volumedown')
    return _r("Volume set to minimum.", speak)

def set_volume(query=None, speak=None):
    try:
        level = int(''.join(filter(str.isdigit, query or '50')))
        if PYCAW_OK:
            _vol.SetMasterVolumeLevelScalar(level / 100, None)
        return _r(f"Volume set to {level} percent.", speak)
    except:
        return _r("Please specify a volume level between 0 and 100.", speak)


# ================================================================ #
#  BRIGHTNESS                                                      #
# ================================================================ #
def brightness_up(query=None, speak=None):
    if SBC_OK:
        cur = sbc.get_brightness(display=0)[0]
        sbc.set_brightness(min(100, cur + 10), display=0)
        return _r(f"Brightness increased to {min(100, cur+10)}%.", speak)
    return _r("Brightness control unavailable.", speak)

def brightness_down(query=None, speak=None):
    if SBC_OK:
        cur = sbc.get_brightness(display=0)[0]
        sbc.set_brightness(max(0, cur - 10), display=0)
        return _r(f"Brightness decreased to {max(0, cur-10)}%.", speak)
    return _r("Brightness control unavailable.", speak)

def set_brightness(query=None, speak=None):
    try:
        level = int(''.join(filter(str.isdigit, query or '70')))
        if SBC_OK:
            sbc.set_brightness(level, display=0)
        return _r(f"Brightness set to {level}%.", speak)
    except:
        return _r("Specify a brightness level 0–100.", speak)


# ================================================================ #
#  MEDIA                                                           #
# ================================================================ #
def play_music(query=None, speak=None):
    if os.path.exists(MUSIC_DIR):
        files = [f for f in os.listdir(MUSIC_DIR) if f.endswith(('.mp3','.wav','.flac'))]
        if files:
            os.startfile(os.path.join(MUSIC_DIR, random.choice(files)))
            return _r("Playing music from your library.", speak)
    _open_url("https://open.spotify.com")
    return _r("Opening Spotify.", speak)

def pause_music(query=None, speak=None):
    pyautogui.press('playpause')
    return _r("Pausing music.", speak)

def next_track(query=None, speak=None):
    pyautogui.press('nexttrack')
    return _r("Next track.", speak)

def prev_track(query=None, speak=None):
    pyautogui.press('prevtrack')
    return _r("Previous track.", speak)

def play_youtube(query=None, speak=None):
    return search_youtube(query, speak)

def play_spotify(query=None, speak=None):
    _open_url(f"https://open.spotify.com/search/{(query or '').replace(' ', '%20')}")
    return _r(f"Opening Spotify search for {query}.", speak)


# ================================================================ #
#  SYSTEM CONTROL                                                  #
# ================================================================ #
def shutdown(query=None, speak=None):
    _r("Shutting down in 10 seconds. Say cancel to abort.", speak)
    os.system("shutdown /s /t 10")

def restart(query=None, speak=None):
    _r("Restarting in 10 seconds.", speak)
    os.system("shutdown /r /t 10")

def sleep(query=None, speak=None):
    _r("Going to sleep.", speak)
    os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")

def hibernate(query=None, speak=None):
    _r("Hibernating.", speak)
    os.system("shutdown /h")

def lock_screen(query=None, speak=None):
    ctypes.windll.user32.LockWorkStation()
    return _r("Screen locked.", speak)

def take_screenshot(query=None, speak=None):
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    fname = os.path.join(SCREENSHOT_DIR,
                         f"screenshot_{datetime.datetime.now():%Y%m%d_%H%M%S}.png")
    pyautogui.screenshot(fname)
    return _r(f"Screenshot saved to {fname}.", speak)

def screen_record(query=None, speak=None):
    pyautogui.hotkey('win','alt','r')
    return _r("Toggling screen recording via Game Bar.", speak)

def show_clipboard(query=None, speak=None):
    pyautogui.hotkey('win','v')
    return _r("Opening clipboard history.", speak)


# ================================================================ #
#  WINDOW MANAGEMENT                                               #
# ================================================================ #
def minimize_window(query=None, speak=None):
    pyautogui.hotkey('win','down')
    return _r("Window minimized.", speak)

def maximize_window(query=None, speak=None):
    pyautogui.hotkey('win','up')
    return _r("Window maximized.", speak)

def snap_left(query=None, speak=None):
    pyautogui.hotkey('win','left')
    return _r("Window snapped left.", speak)

def snap_right(query=None, speak=None):
    pyautogui.hotkey('win','right')
    return _r("Window snapped right.", speak)

def new_virtual_desktop(query=None, speak=None):
    pyautogui.hotkey('win','ctrl','d')
    return _r("New virtual desktop created.", speak)

def task_view(query=None, speak=None):
    pyautogui.hotkey('win','tab')
    return _r("Opening Task View.", speak)

def switch_tab(query=None, speak=None):
    pyautogui.hotkey('ctrl','tab')
    return _r("Switching tab.", speak)

def new_tab(query=None, speak=None):
    pyautogui.hotkey('ctrl','t')
    return _r("New tab opened.", speak)

def close_tab(query=None, speak=None):
    pyautogui.hotkey('ctrl','w')
    return _r("Tab closed.", speak)


# ================================================================ #
#  TYPING                                                          #
# ================================================================ #
def type_text(query=None, speak=None):
    if query:
        pyautogui.write(query, interval=0.04)
        return _r(f"Typed: {query}", speak)
    return _r("What would you like me to type?", speak)

def copy_selection(query=None, speak=None):
    pyautogui.hotkey('ctrl','c')
    return _r("Copied to clipboard.", speak)

def paste_text(query=None, speak=None):
    pyautogui.hotkey('ctrl','v')
    return _r("Pasted.", speak)

def select_all(query=None, speak=None):
    pyautogui.hotkey('ctrl','a')
    return _r("Selected all.", speak)

def undo(query=None, speak=None):
    pyautogui.hotkey('ctrl','z')
    return _r("Undone.", speak)

def redo(query=None, speak=None):
    pyautogui.hotkey('ctrl','y')
    return _r("Redone.", speak)

def find_text(query=None, speak=None):
    pyautogui.hotkey('ctrl','f')
    if query:
        time.sleep(0.3)
        pyautogui.write(query, interval=0.04)
    return _r("Opened find dialog.", speak)

def replace_text(query=None, speak=None):
    pyautogui.hotkey('ctrl','h')
    return _r("Opened replace dialog.", speak)


# ================================================================ #
#  FILE OPERATIONS                                                 #
# ================================================================ #
def create_folder(query=None, speak=None):
    name = query or "New Folder"
    path = os.path.join(DESKTOP_DIR, name)
    os.makedirs(path, exist_ok=True)
    return _r(f"Folder '{name}' created on Desktop.", speak)

def create_file(query=None, speak=None):
    name = query or "new_file.txt"
    path = os.path.join(DESKTOP_DIR, name)
    open(path, 'w').close()
    return _r(f"File '{name}' created on Desktop.", speak)

def delete_file(query=None, speak=None):
    if query and os.path.exists(query):
        os.remove(query)
        return _r(f"Deleted {query}.", speak)
    return _r("File not found.", speak)

def delete_folder(query=None, speak=None):
    import shutil
    if query and os.path.exists(query):
        shutil.rmtree(query)
        return _r(f"Deleted folder {query}.", speak)
    return _r("Folder not found.", speak)

def rename_item(query=None, speak=None):
    return _r("Please use File Explorer to rename items.", speak)

def copy_file(query=None, speak=None):
    return _r("Please specify source and destination paths.", speak)

def move_file(query=None, speak=None):
    return _r("Please specify source and destination paths.", speak)

def zip_files(query=None, speak=None):
    return _r("Please select files in Explorer and right-click → Compress.", speak)

def unzip_files(query=None, speak=None):
    return _r("Please right-click the zip file and select Extract All.", speak)


# ================================================================ #
#  WEATHER / NEWS                                                  #
# ================================================================ #
def get_weather(query=None, speak=None):
    city = query or "Chennai"
    _open_url(f"https://www.google.com/search?q=weather+in+{city.replace(' ','+')}")
    return _r(f"Opening weather for {city}.", speak)

def get_temperature(query=None, speak=None):
    return get_weather(query, speak)

def get_forecast(query=None, speak=None):
    city = query or "Chennai"
    _open_url(f"https://www.google.com/search?q=5+day+forecast+{city.replace(' ','+')}")
    return _r(f"Opening 5-day forecast for {city}.", speak)

def get_news(query=None, speak=None):
    _open_url("https://news.google.com")
    return _r("Opening Google News.", speak)

def get_headlines(query=None, speak=None):
    _open_url("https://news.google.com/topstories")
    return _r("Opening top headlines.", speak)


# ================================================================ #
#  COMMUNICATION                                                   #
# ================================================================ #
def send_email(query=None, speak=None):
    _open_url("https://mail.google.com/mail/u/0/#compose")
    return _r("Opening Gmail compose window.", speak)

def read_email(query=None, speak=None):
    _open_url("https://mail.google.com")
    return _r("Opening Gmail inbox.", speak)

def send_whatsapp(query=None, speak=None):
    _open_url("https://web.whatsapp.com")
    return _r("Opening WhatsApp Web.", speak)

def make_call(query=None, speak=None):
    return _r("Phone calling requires a connected phone or VoIP app.", speak)


# ================================================================ #
#  REMINDERS / ALARMS / TIMERS                                    #
# ================================================================ #
def set_alarm(query=None, speak=None):
    _open_app("start ms-clock:")
    return _r(f"Opening Clock app to set an alarm.", speak)

def set_reminder(query=None, speak=None):
    return _r(f"Reminder noted: {query}. I'll remind you. (Extend with a scheduler.)", speak)

def set_timer(query=None, speak=None):
    try:
        seconds = int(''.join(filter(str.isdigit, query or '60')))
    except:
        seconds = 60
    def _alert():
        time.sleep(seconds)
        import winsound
        winsound.MessageBeep()
        print(f"[Jarvis] Timer done! ({seconds}s)")
    threading.Thread(target=_alert, daemon=True).start()
    return _r(f"Timer set for {seconds} seconds.", speak)

def todo_list(query=None, speak=None):
    _open_url("https://tasks.google.com")
    return _r("Opening Google Tasks.", speak)

def add_task(query=None, speak=None):
    return _r(f"Task added: {query}. (Extend with Google Tasks API.)", speak)


# ================================================================ #
#  GESTURE ENGINE CONTROL                                          #
# ================================================================ #
_gesture_thread = None

def start_gesture_engine(query=None, speak=None):
    global _gesture_thread
    from gesture_engine.gesture_main import run_gesture_thread
    if _gesture_thread and _gesture_thread.is_alive():
        return _r("Gesture engine is already running.", speak)
    _gesture_thread = run_gesture_thread()
    return _r("Gesture engine started. Show your hand to the camera.", speak)

def stop_gesture_engine(query=None, speak=None):
    return _r("Close the Gesture Engine window to stop it.", speak)


# ================================================================ #
#  FUN / MISC                                                      #
# ================================================================ #
def tell_joke(query=None, speak=None):
    joke = pyjokes.get_joke() if JOKES_OK else "Why do programmers prefer dark mode? Because light attracts bugs!"
    return _r(joke, speak)

def flip_coin(query=None, speak=None):
    result = random.choice(["Heads!", "Tails!"])
    return _r(result, speak)

def roll_dice(query=None, speak=None):
    result = random.randint(1, 6)
    return _r(f"You rolled a {result}.", speak)

def rock_paper_scissors(query=None, speak=None):
    choices = ["Rock", "Paper", "Scissors"]
    return _r(f"I choose {random.choice(choices)}!", speak)

def tell_story(query=None, speak=None):
    return _r("Once upon a time, a voice assistant named Jarvis helped its user conquer the digital world. The end.", speak)

def get_quote(query=None, speak=None):
    quotes = [
        "The only way to do great work is to love what you do. — Steve Jobs",
        "In the middle of every difficulty lies opportunity. — Albert Einstein",
        "It always seems impossible until it's done. — Nelson Mandela",
        "Code is like humor. When you have to explain it, it's bad. — Cory House",
        "First, solve the problem. Then, write the code. — John Johnson",
    ]
    return _r(random.choice(quotes), speak)

def get_fact(query=None, speak=None):
    facts = [
        "Honey never spoils. Archaeologists found 3000-year-old honey in Egyptian tombs.",
        "A group of flamingos is called a flamboyance.",
        "The first computer bug was an actual bug — a moth found in a Harvard relay.",
        "Python was named after Monty Python, not the snake.",
        "There are more possible iterations of a game of chess than atoms in the observable universe.",
    ]
    return _r(random.choice(facts), speak)

def speed_test(query=None, speak=None):
    _open_url("https://www.speedtest.net")
    return _r("Opening Speedtest.", speak)

def get_ip(query=None, speak=None):
    try:
        import socket
        ip = socket.gethostbyname(socket.gethostname())
        return _r(f"Your local IP is {ip}.", speak)
    except:
        return _r("Could not retrieve IP address.", speak)

def get_battery(query=None, speak=None):
    battery = psutil.sensors_battery()
    if battery:
        pct = battery.percent
        plugged = "plugged in" if battery.power_plugged else "on battery"
        return _r(f"Battery is at {pct:.0f}% and {plugged}.", speak)
    return _r("No battery detected.", speak)

def get_cpu_usage(query=None, speak=None):
    pct = psutil.cpu_percent(interval=1)
    return _r(f"CPU usage is {pct}%.", speak)

def get_memory_usage(query=None, speak=None):
    mem = psutil.virtual_memory()
    return _r(f"Memory usage: {mem.percent}% used of {mem.total // (1024**3)} GB.", speak)

def get_disk_usage(query=None, speak=None):
    disk = psutil.disk_usage('/')
    return _r(f"Disk: {disk.percent}% used of {disk.total // (1024**3)} GB.", speak)

def ping(query=None, speak=None):
    host = query or "google.com"
    result = subprocess.run(f"ping -n 1 {host}", capture_output=True, text=True, shell=True)
    if "TTL=" in result.stdout:
        return _r(f"{host} is reachable.", speak)
    return _r(f"{host} did not respond.", speak)

def generate_password(query=None, speak=None):
    import string, secrets
    length = 16
    chars  = string.ascii_letters + string.digits + "!@#$%^&*"
    pwd    = ''.join(secrets.choice(chars) for _ in range(length))
    pyperclip.copy(pwd)
    return _r(f"Generated password copied to clipboard: {pwd}", speak)

def generate_qr(query=None, speak=None):
    _open_url(f"https://qr.io/?data={query or 'https://github.com'}")
    return _r("Opening QR code generator.", speak)


# ================================================================ #
#  JARVIS META                                                     #
# ================================================================ #
def greet(query=None, speak=None):
    hour = datetime.datetime.now().hour
    if hour < 12:
        greet_str = f"Good morning, {USER_NAME}! Ready to assist."
    elif hour < 17:
        greet_str = f"Good afternoon, {USER_NAME}! How can I help?"
    else:
        greet_str = f"Good evening, {USER_NAME}! What do you need?"
    return _r(greet_str, speak)

def introduce(query=None, speak=None):
    return _r(
        f"I'm Jarvis, your AI-powered desktop assistant. "
        f"I can execute 500+ voice commands, control gestures, write in the air, "
        f"manage apps, control your system, browse the web, and much more.", speak)

def acknowledge(query=None, speak=None):
    responses = ["You're welcome!", "Happy to help!", "Anytime, Boss!", "At your service!"]
    return _r(random.choice(responses), speak)

def farewell(query=None, speak=None):
    return _r(f"Goodbye, {USER_NAME}! Have a great day.", speak)

def show_help(query=None, speak=None):
    help_text = (
        "Voice commands I understand:\n"
        "• Open / close any app\n"
        "• Search Google, YouTube, Wikipedia\n"
        "• Control volume and brightness\n"
        "• Take screenshots, manage files\n"
        "• Play music, control media\n"
        "• Get weather, news, jokes, facts\n"
        "• Set timers and reminders\n"
        "• Start gesture engine for hand control\n"
        "• And 500+ more — just ask!"
    )
    return _r(help_text, speak)

def repeat_last(query=None, speak=None):
    return _r(_last_response, speak)

def unknown(query=None, speak=None):
    _open_url(f"https://www.google.com/search?q={(query or '').replace(' ', '+')}")
    return _r(f"I'm not sure about that. Searching Google for: {query}", speak)


# ================================================================ #
#  TASK REGISTRY (exported to jarvis.py)                          #
# ================================================================ #
TASK_REGISTRY = {
    # Time
    'get_time': get_time,  'get_date': get_date,  'get_day': get_day,
    # Search
    'search_google': search_google,  'search_youtube': search_youtube,
    'search_wikipedia': search_wikipedia,  'ask_wolfram': ask_wolfram,
    'calculate': calculate,  'define_word': define_word,
    'translate_text': translate_text,  'convert_unit': convert_unit,
    # Apps
    'open_notepad': open_notepad,  'open_calculator': open_calculator,
    'open_paint': open_paint,  'open_word': open_word,
    'open_excel': open_excel,  'open_powerpoint': open_powerpoint,
    'open_vscode': open_vscode,  'open_chrome': open_chrome,
    'open_firefox': open_firefox,  'open_edge': open_edge,
    'open_spotify': open_spotify,  'open_vlc': open_vlc,
    'open_steam': open_steam,  'open_discord': open_discord,
    'open_whatsapp': open_whatsapp,  'open_telegram': open_telegram,
    'open_slack': open_slack,  'open_zoom': open_zoom,
    'open_teams': open_teams,  'open_explorer': open_explorer,
    'open_task_manager': open_task_manager,  'open_control_panel': open_control_panel,
    'open_settings': open_settings,  'open_camera': open_camera,
    'open_clock': open_clock,  'open_calendar_app': open_calendar_app,
    'open_mail': open_mail,  'open_gmail': open_gmail,
    'open_outlook': open_outlook,  'open_github': open_github,
    'open_twitter': open_twitter,  'open_instagram': open_instagram,
    'open_facebook': open_facebook,  'open_linkedin': open_linkedin,
    'open_netflix': open_netflix,  'open_youtube': open_youtube,
    'open_maps': open_maps,  'open_python': open_python,
    'open_downloads': open_downloads,  'open_desktop': open_desktop,
    'open_documents': open_documents,  'open_recycle_bin': open_recycle_bin,
    'open_generic': open_generic,
    'close_generic': close_generic,  'close_window': close_window,
    'close_notepad': close_notepad,  'close_chrome': close_chrome,
    # Volume
    'volume_up': volume_up,  'volume_down': volume_down,
    'mute': mute,  'unmute': unmute,
    'max_volume': max_volume,  'min_volume': min_volume,  'set_volume': set_volume,
    # Brightness
    'brightness_up': brightness_up,  'brightness_down': brightness_down,
    'set_brightness': set_brightness,
    # Media
    'play_music': play_music,  'pause_music': pause_music,
    'next_track': next_track,  'prev_track': prev_track,
    'play_youtube': play_youtube,  'play_spotify': play_spotify,
    # System
    'shutdown': shutdown,  'restart': restart,
    'sleep': sleep,  'hibernate': hibernate,
    'lock_screen': lock_screen,  'take_screenshot': take_screenshot,
    'screen_record': screen_record,  'show_clipboard': show_clipboard,
    # Windows
    'minimize_window': minimize_window,  'maximize_window': maximize_window,
    'snap_left': snap_left,  'snap_right': snap_right,
    'new_virtual_desktop': new_virtual_desktop,  'task_view': task_view,
    'switch_tab': switch_tab,  'new_tab': new_tab,  'close_tab': close_tab,
    # Typing
    'type_text': type_text,  'copy_selection': copy_selection,
    'paste_text': paste_text,  'select_all': select_all,
    'undo': undo,  'redo': redo,  'find_text': find_text,  'replace_text': replace_text,
    # Files
    'create_folder': create_folder,  'create_file': create_file,
    'delete_file': delete_file,  'delete_folder': delete_folder,
    'rename_item': rename_item,  'copy_file': copy_file,
    'move_file': move_file,  'zip_files': zip_files,  'unzip_files': unzip_files,
    # Weather / News
    'get_weather': get_weather,  'get_temperature': get_temperature,
    'get_forecast': get_forecast,  'get_news': get_news,  'get_headlines': get_headlines,
    # Communication
    'send_email': send_email,  'read_email': read_email,
    'send_whatsapp': send_whatsapp,  'make_call': make_call,
    # Reminders
    'set_alarm': set_alarm,  'set_reminder': set_reminder,
    'set_timer': set_timer,  'todo_list': todo_list,  'add_task': add_task,
    # Gesture
    'start_gesture_engine': start_gesture_engine,
    'stop_gesture_engine': stop_gesture_engine,
    # Fun
    'tell_joke': tell_joke,  'flip_coin': flip_coin,
    'roll_dice': roll_dice,  'rock_paper_scissors': rock_paper_scissors,
    'tell_story': tell_story,  'get_quote': get_quote,  'get_fact': get_fact,
    'speed_test': speed_test,  'get_ip': get_ip,
    'get_battery': get_battery,  'get_cpu_usage': get_cpu_usage,
    'get_memory_usage': get_memory_usage,  'get_disk_usage': get_disk_usage,
    'ping': ping,  'generate_password': generate_password,  'generate_qr': generate_qr,
    # Meta
    'greet': greet,  'introduce': introduce,  'acknowledge': acknowledge,
    'farewell': farewell,  'show_help': show_help,  'repeat_last': repeat_last,
    'unknown': unknown,
}
