# ============================================================
#   COMMAND PARSER — voice_engine/command_parser.py
#   NLP-lite intent router: maps voice text → task function
# ============================================================

import re


class CommandParser:
    """
    Lightweight intent matcher.
    Priority: exact phrase > keyword cluster > regex pattern > fallback.
    """

    def __init__(self, task_registry: dict):
        """
        task_registry: {intent_name: callable}
        Built by jarvis.py and passed in.
        """
        self.registry = task_registry
        self._build_intent_map()

    # ================================================================ #
    def _build_intent_map(self):
        """
        Maps keyword clusters → intent names.
        Order matters: more specific patterns first.
        """
        self.intent_patterns = [
            # ── TIME / DATE ──────────────────────────────────────── #
            (r'\b(time|clock)\b',                     'get_time'),
            (r'\b(date|today|day)\b',                 'get_date'),
            (r'\b(day of week|what day)\b',           'get_day'),

            # ── SEARCH ──────────────────────────────────────────── #
            (r'\bsearch\b.+(youtube)',                 'search_youtube'),
            (r'\bsearch\b.+(google|web|internet)',     'search_google'),
            (r'\bwikipedia\b',                         'search_wikipedia'),
            (r'\bwolfram\b',                           'ask_wolfram'),

            # ── OPEN APPS ───────────────────────────────────────── #
            (r'\bopen\b.+\bnotepad\b',                'open_notepad'),
            (r'\bopen\b.+\bcalculator\b',             'open_calculator'),
            (r'\bopen\b.+\bpaint\b',                  'open_paint'),
            (r'\bopen\b.+\bword\b',                   'open_word'),
            (r'\bopen\b.+\bexcel\b',                  'open_excel'),
            (r'\bopen\b.+\bpowerpoint\b',             'open_powerpoint'),
            (r'\bopen\b.+\bvs ?code\b',               'open_vscode'),
            (r'\bopen\b.+\bchrome\b',                 'open_chrome'),
            (r'\bopen\b.+\bfirefox\b',                'open_firefox'),
            (r'\bopen\b.+\bedge\b',                   'open_edge'),
            (r'\bopen\b.+\bspotify\b',                'open_spotify'),
            (r'\bopen\b.+\bvlc\b',                    'open_vlc'),
            (r'\bopen\b.+\bsteam\b',                  'open_steam'),
            (r'\bopen\b.+\bdiscord\b',                'open_discord'),
            (r'\bopen\b.+\bwhatsapp\b',               'open_whatsapp'),
            (r'\bopen\b.+\btelegram\b',               'open_telegram'),
            (r'\bopen\b.+\bslack\b',                  'open_slack'),
            (r'\bopen\b.+\bzoom\b',                   'open_zoom'),
            (r'\bopen\b.+\bteams\b',                  'open_teams'),
            (r'\bopen\b.+\bfile ?explorer\b',         'open_explorer'),
            (r'\bopen\b.+\btask ?manager\b',          'open_task_manager'),
            (r'\bopen\b.+\bcontrol ?panel\b',         'open_control_panel'),
            (r'\bopen\b.+\bsettings\b',               'open_settings'),
            (r'\bopen\b.+\bcamera\b',                 'open_camera'),
            (r'\bopen\b.+\bclock\b',                  'open_clock'),
            (r'\bopen\b.+\bcalendar\b',               'open_calendar_app'),
            (r'\bopen\b.+\bmail\b',                   'open_mail'),
            (r'\bopen\b.+\bgmail\b',                  'open_gmail'),
            (r'\bopen\b.+\boutlook\b',                'open_outlook'),
            (r'\bopen\b.+(github|git)\b',             'open_github'),
            (r'\bopen\b.+\btwitter\b',                'open_twitter'),
            (r'\bopen\b.+\binstagram\b',              'open_instagram'),
            (r'\bopen\b.+\bfacebook\b',               'open_facebook'),
            (r'\bopen\b.+\blinkedin\b',               'open_linkedin'),
            (r'\bopen\b.+\bnetflix\b',                'open_netflix'),
            (r'\bopen\b.+\byoutube\b',                'open_youtube'),
            (r'\bopen\b.+\bmap\b',                    'open_maps'),
            (r'\bopen\b.+\bpython\b',                 'open_python'),
            (r'\bopen\b',                             'open_generic'),  # fallback open

            # ── CLOSE APPS ──────────────────────────────────────── #
            (r'\bclose\b.+\bnotepad\b',               'close_notepad'),
            (r'\bclose\b.+\bchrome\b',                'close_chrome'),
            (r'\b(close|kill)\b.+\bwindow\b',         'close_window'),
            (r'\bclose\b',                            'close_generic'),

            # ── VOLUME ──────────────────────────────────────────── #
            (r'\b(volume|sound)\b.+\b(up|increase|raise)\b',   'volume_up'),
            (r'\b(volume|sound)\b.+\b(down|decrease|lower)\b', 'volume_down'),
            (r'\b(mute|silence)\b',                   'mute'),
            (r'\bunmute\b',                           'unmute'),
            (r'\bset volume\b',                       'set_volume'),
            (r'\bmax volume\b',                       'max_volume'),
            (r'\bmin volume\b',                       'min_volume'),

            # ── BRIGHTNESS ──────────────────────────────────────── #
            (r'\b(brightness)\b.+\b(up|increase)\b',  'brightness_up'),
            (r'\b(brightness)\b.+\b(down|decrease)\b','brightness_down'),
            (r'\bset brightness\b',                   'set_brightness'),

            # ── MEDIA ───────────────────────────────────────────── #
            (r'\b(play|resume)\b.+\bmusic\b',         'play_music'),
            (r'\b(pause|stop)\b.+\bmusic\b',          'pause_music'),
            (r'\bnext\b.+\b(song|track)\b',           'next_track'),
            (r'\b(previous|prev)\b.+\b(song|track)\b','prev_track'),
            (r'\bplay\b.+\byoutube\b',                'play_youtube'),
            (r'\bplay\b.+\bspotify\b',                'play_spotify'),

            # ── SYSTEM CONTROL ──────────────────────────────────── #
            (r'\b(shutdown|power off|turn off)\b',    'shutdown'),
            (r'\brestart\b',                          'restart'),
            (r'\bsleep\b',                            'sleep'),
            (r'\bhybernate\b',                        'hibernate'),
            (r'\block\b.+\b(screen|computer|pc)\b',   'lock_screen'),
            (r'\bscreenshot\b',                       'take_screenshot'),
            (r'\bscreen ?record\b',                   'screen_record'),
            (r'\bclipboard\b',                        'show_clipboard'),
            (r'\brecycle ?bin\b',                     'open_recycle_bin'),

            # ── FILES / FOLDERS ─────────────────────────────────── #
            (r'\bcreate\b.+\bfolder\b',               'create_folder'),
            (r'\bcreate\b.+\bfile\b',                 'create_file'),
            (r'\bdelete\b.+\bfile\b',                 'delete_file'),
            (r'\bdelete\b.+\bfolder\b',               'delete_folder'),
            (r'\brename\b',                           'rename_item'),
            (r'\bcopy\b.+\bfile\b',                   'copy_file'),
            (r'\bmove\b.+\bfile\b',                   'move_file'),
            (r'\bzip\b',                              'zip_files'),
            (r'\bunzip\b',                            'unzip_files'),
            (r'\bopen\b.+\bdownloads\b',              'open_downloads'),
            (r'\bopen\b.+\bdesktop\b',                'open_desktop'),
            (r'\bopen\b.+\bdocuments\b',              'open_documents'),

            # ── TYPING / CLIPBOARD ──────────────────────────────── #
            (r'\btype\b',                             'type_text'),
            (r'\bcopy\b',                             'copy_selection'),
            (r'\bpaste\b',                            'paste_text'),
            (r'\bselect all\b',                       'select_all'),
            (r'\bundo\b',                             'undo'),
            (r'\bredo\b',                             'redo'),
            (r'\bfind\b',                             'find_text'),
            (r'\breplace\b',                          'replace_text'),

            # ── WINDOW MANAGEMENT ───────────────────────────────── #
            (r'\bminimize\b',                         'minimize_window'),
            (r'\bmaximize\b',                         'maximize_window'),
            (r'\bsnap\b.+\bleft\b',                  'snap_left'),
            (r'\bsnap\b.+\bright\b',                 'snap_right'),
            (r'\bnew\b.+\bdesktop\b',                'new_virtual_desktop'),
            (r'\btask\b.+\bview\b',                  'task_view'),
            (r'\bswitch\b.+\btab\b',                 'switch_tab'),
            (r'\bnew\b.+\btab\b',                    'new_tab'),
            (r'\bclose\b.+\btab\b',                  'close_tab'),

            # ── WEATHER ─────────────────────────────────────────── #
            (r'\bweather\b',                          'get_weather'),
            (r'\btemperature\b',                      'get_temperature'),
            (r'\bforecast\b',                         'get_forecast'),

            # ── NEWS ────────────────────────────────────────────── #
            (r'\bnews\b',                             'get_news'),
            (r'\bheadlines\b',                        'get_headlines'),

            # ── CALCULATIONS & FACTS ────────────────────────────── #
            (r'\bcalculate\b',                        'calculate'),
            (r'\bconvert\b',                          'convert_unit'),
            (r'\bdefine\b',                           'define_word'),
            (r'\btranslate\b',                        'translate_text'),

            # ── COMMUNICATION ───────────────────────────────────── #
            (r'\bsend\b.+\bemail\b',                 'send_email'),
            (r'\bread\b.+\bemail\b',                 'read_email'),
            (r'\bsend\b.+\bwhatsapp\b',              'send_whatsapp'),
            (r'\bmake\b.+\bcall\b',                  'make_call'),

            # ── REMINDERS / ALARMS ──────────────────────────────── #
            (r'\bset\b.+\balarm\b',                  'set_alarm'),
            (r'\bset\b.+\breminder\b',               'set_reminder'),
            (r'\bset\b.+\btimer\b',                  'set_timer'),
            (r'\btodo\b',                            'todo_list'),
            (r'\badd\b.+\btask\b',                   'add_task'),

            # ── GESTURE ENGINE ──────────────────────────────────── #
            (r'\b(start|enable|open)\b.+\bgesture\b','start_gesture_engine'),
            (r'\b(stop|disable|close)\b.+\bgesture\b','stop_gesture_engine'),

            # ── FUN / MISC ──────────────────────────────────────── #
            (r'\bjoke\b',                             'tell_joke'),
            (r'\bflip\b.+\bcoin\b',                  'flip_coin'),
            (r'\broll\b.+\bdice\b',                  'roll_dice'),
            (r'\brock\b.+\bpaper\b',                 'rock_paper_scissors'),
            (r'\bstory\b',                            'tell_story'),
            (r'\bquote\b',                            'get_quote'),
            (r'\bfact\b',                             'get_fact'),
            (r'\bspeed\b.+\btest\b',                 'speed_test'),
            (r'\bip\b.+\baddress\b',                 'get_ip'),
            (r'\bbattery\b',                         'get_battery'),
            (r'\bcpu\b',                              'get_cpu_usage'),
            (r'\bmemory\b',                           'get_memory_usage'),
            (r'\bdisk\b',                             'get_disk_usage'),
            (r'\bping\b',                             'ping'),
            (r'\bqr\b.+\bcode\b',                    'generate_qr'),
            (r'\bpassword\b',                         'generate_password'),

            # ── JARVIS META ─────────────────────────────────────── #
            (r'\b(who are you|what are you)\b',       'introduce'),
            (r'\b(hello|hi|hey)\b',                   'greet'),
            (r'\bthank(s| you)\b',                    'acknowledge'),
            (r'\b(bye|goodbye|exit|quit|stop)\b',     'farewell'),
            (r'\bhelp\b',                             'show_help'),
            (r'\brepeat\b',                           'repeat_last'),
        ]

    # ================================================================ #
    def parse(self, text: str) -> tuple[str, str | None]:
        """
        Returns (intent_name, extracted_query_or_None).
        extracted_query is the part of the text after the matched keyword.
        """
        text = text.lower().strip()
        for pattern, intent in self.intent_patterns:
            m = re.search(pattern, text)
            if m:
                # Everything after the match = the "argument"
                tail = text[m.end():].strip()
                return intent, tail if tail else None
        return 'unknown', text
