"""Screen flow for the 128x64 panel.

Control convention (printed on the enclosure):
  LEFT knob  -- turn to browse / move the cursor, press to select,
                hold to go back.
  RIGHT knob -- turn to change the highlighted value (tempo on the main
                screen), press to play/pause, hold to stop.
  FOOTSWITCH -- press to play/pause, hold to skip to the next song.
"""

from __future__ import annotations

import subprocess
import time
from typing import Callable, List, Optional, Tuple

from . import inputs, router
from .display import Canvas

SCREEN_NOW = "now"
SCREEN_MENU = "menu"
SCREEN_LIBRARY = "library"
SCREEN_SONG = "song"
SCREEN_SETTINGS = "settings"
SCREEN_INFO = "info"
SCREEN_CONFIRM = "confirm"

ROW_HEIGHT = 12
VISIBLE_ROWS = 4


def fmt_time(seconds: float) -> str:
    seconds = max(0, int(seconds + 0.5))
    return "%d:%02d" % divmod(seconds, 60)


def cpu_temp() -> float:
    try:
        with open("/sys/class/thermal/thermal_zone0/temp") as fh:
            return int(fh.read().strip()) / 1000.0
    except (OSError, ValueError):
        return 0.0


def ip_address() -> str:
    try:
        out = subprocess.check_output(["hostname", "-I"], timeout=2.0)
        parts = out.decode().split()
        return parts[0] if parts else "no network"
    except Exception:
        return "no network"


class MenuItem:
    """One row of a settings list: a label, a value, and a way to change it."""

    def __init__(self, label: str, getter: Callable[[], str],
                 adjust: Optional[Callable[[int], None]] = None,
                 activate: Optional[Callable[[], None]] = None,
                 visible: Optional[Callable[[], bool]] = None):
        self.label = label
        self.getter = getter
        self.adjust = adjust
        self.activate = activate
        self.visible = visible or (lambda: True)


class UI:
    def __init__(self, app):
        self.app = app
        self.screen = SCREEN_NOW
        keys = (SCREEN_MENU, SCREEN_LIBRARY, SCREEN_SONG, SCREEN_SETTINGS)
        self.cursor = {k: 0 for k in keys}
        self.scroll = {k: 0 for k in keys}
        self.message = ""
        self.message_until = 0.0
        self.dirty = True
        self._confirm: Optional[Tuple[str, Callable[[], None]]] = None
        self._marquee_at = 0.0
        self._marquee_offset = 0

    # -- helpers ---------------------------------------------------------

    def notify(self, text: str, seconds: float = 1.6) -> None:
        self.message = text
        self.message_until = time.monotonic() + seconds
        self.dirty = True

    def _items(self) -> List[MenuItem]:
        if self.screen == SCREEN_MENU:
            return self._root_items()
        if self.screen == SCREEN_SONG:
            return [i for i in self._song_items() if i.visible()]
        if self.screen == SCREEN_SETTINGS:
            return [i for i in self._settings_items() if i.visible()]
        return []

    def _move_cursor(self, delta: int, count: int) -> None:
        if count <= 0:
            return
        key = self.screen
        cur = max(0, min(count - 1, self.cursor.get(key, 0) + delta))
        self.cursor[key] = cur
        top = self.scroll.get(key, 0)
        if cur < top:
            top = cur
        elif cur >= top + VISIBLE_ROWS:
            top = cur - VISIBLE_ROWS + 1
        self.scroll[key] = max(0, min(top, max(0, count - VISIBLE_ROWS)))
        self.dirty = True

    # -- menu definitions ------------------------------------------------

    def _root_items(self) -> List[MenuItem]:
        app = self.app
        return [
            MenuItem("Library", lambda: "%d" % len(app.library.songs),
                     activate=lambda: self.go(SCREEN_LIBRARY)),
            MenuItem("Song settings",
                     lambda: router.MODE_LABELS.get(
                         app.current_song.settings.routing.mode, "")
                     if app.current_song else "-",
                     activate=lambda: self.go(SCREEN_SONG)),
            MenuItem("Settings", lambda: "", activate=lambda: self.go(SCREEN_SETTINGS)),
            MenuItem("Panic (all notes off)", lambda: "",
                     activate=lambda: (app.player.panic(), self.notify("Panic sent"))),
        ]

    def _song_items(self) -> List[MenuItem]:
        app = self.app
        song = app.current_song

        def settings():
            return song.settings if song else None

        def cycle_mode(delta: int) -> None:
            s = settings()
            if not s:
                return
            modes = list(router.MODES)
            i = (modes.index(s.routing.mode) + delta) % len(modes)
            s.routing.mode = modes[i]
            app.reload_settings()

        def adj_split(delta: int) -> None:
            s = settings()
            if s:
                s.routing.split_channel = max(1, min(15, s.routing.split_channel + delta))
                app.reload_settings()

        def adj_transpose(delta: int) -> None:
            s = settings()
            if s:
                s.transpose = max(-24, min(24, s.transpose + delta))
                app.reload_settings()

        def adj_rate(delta: int) -> None:
            s = settings()
            if s:
                s.rate = max(0.25, min(4.0, round(s.rate + delta * 0.02, 2)))
                app.player.set_rate(s.rate)
                app.library.save_index()

        def toggle_loop(delta: int) -> None:
            s = settings()
            if s:
                s.loop = not s.loop
                app.player.loop = s.loop
                app.library.save_index()

        def cycle_clock(delta: int) -> None:
            s = settings()
            if not s:
                return
            options = [0, 1, 2, 3]
            i = (options.index(s.routing.clock_mask if s.routing.clock_mask in options
                               else 3) + delta) % len(options)
            s.routing.clock_mask = options[i]
            app.reload_settings()

        clock_names = {0: "off", 1: "A", 2: "B", 3: "A+B"}
        return [
            MenuItem("Route", lambda: router.MODE_LABELS.get(
                settings().routing.mode, "?") if settings() else "-", cycle_mode),
            MenuItem("Split at", lambda: "ch %d" % settings().routing.split_channel
                     if settings() else "-", adj_split,
                     visible=lambda: bool(settings()) and
                     settings().routing.mode == router.MODE_SPLIT),
            MenuItem("Transpose", lambda: "%+d st" % settings().transpose
                     if settings() else "-", adj_transpose),
            MenuItem("Tempo", lambda: "%d%%" % round(settings().rate * 100)
                     if settings() else "-", adj_rate),
            MenuItem("Loop", lambda: "on" if settings() and settings().loop else "off",
                     toggle_loop),
            MenuItem("Clock out", lambda: clock_names.get(
                settings().routing.clock_mask, "?") if settings() else "-", cycle_clock),
        ]

    def _settings_items(self) -> List[MenuItem]:
        app = self.app
        cfg = app.cfg

        def toggle(key: str):
            def _fn(delta: int) -> None:
                cfg[key] = not cfg[key]
                cfg.save()
                self.dirty = True
            return _fn

        def adj_contrast(delta: int) -> None:
            cfg["contrast"] = max(1, min(255, cfg["contrast"] + delta * 8))
            if hasattr(app.device, "contrast"):
                try:
                    app.device.contrast(cfg["contrast"])
                except Exception:
                    pass
            cfg.save()

        def on_off(key: str):
            return lambda: "on" if cfg[key] else "off"

        return [
            MenuItem("Auto-advance", on_off("auto_advance"), toggle("auto_advance")),
            MenuItem("Send clock", on_off("send_clock"), toggle("send_clock"),
                     activate=app.reload_settings),
            MenuItem("Contrast", lambda: str(cfg["contrast"]), adj_contrast),
            MenuItem("Flip knob 1", on_off("enc1_invert"), toggle("enc1_invert")),
            MenuItem("Flip knob 2", on_off("enc2_invert"), toggle("enc2_invert")),
            MenuItem("Rescan songs", lambda: "%d" % len(app.library.songs),
                     activate=app.rescan),
            MenuItem("Import USB", lambda: "go", activate=app.import_usb),
            MenuItem("System info", lambda: "", activate=lambda: self.go(SCREEN_INFO)),
            MenuItem("Shut down", lambda: "", activate=lambda: self.ask(
                "Shut down?", app.shutdown)),
            MenuItem("Reboot", lambda: "", activate=lambda: self.ask(
                "Reboot?", app.reboot)),
        ]

    # -- navigation ------------------------------------------------------

    def go(self, screen: str) -> None:
        self.screen = screen
        self.dirty = True

    def ask(self, prompt: str, action: Callable[[], None]) -> None:
        self._confirm = (prompt, action)
        self.go(SCREEN_CONFIRM)

    def back(self) -> None:
        if self.screen in (SCREEN_SONG, SCREEN_SETTINGS, SCREEN_LIBRARY):
            self.go(SCREEN_MENU)
        elif self.screen in (SCREEN_INFO, SCREEN_CONFIRM):
            self.go(SCREEN_SETTINGS)
        else:
            self.go(SCREEN_NOW)

    # -- event handling --------------------------------------------------

    def handle(self, event: str, value: int) -> None:
        app = self.app
        self.dirty = True

        if event == inputs.FOOT_PRESS:
            app.player.toggle()
            return
        if event == inputs.FOOT_LONG:
            app.next_song(autoplay=True)
            return

        if self.screen == SCREEN_CONFIRM:
            if event == inputs.ENC1_PRESS and self._confirm:
                action = self._confirm[1]
                self._confirm = None
                action()
            elif event in (inputs.ENC1_LONG, inputs.ENC2_PRESS, inputs.ENC2_LONG):
                self._confirm = None
                self.back()
            return

        # Right knob is transport everywhere.
        if event == inputs.ENC2_PRESS:
            app.player.toggle()
            return
        if event == inputs.ENC2_LONG:
            app.player.stop()
            self.notify("Stopped")
            return

        if event == inputs.ENC1_LONG:
            self.back()
            return

        if self.screen == SCREEN_NOW:
            self._handle_now(event, value)
        elif self.screen == SCREEN_LIBRARY:
            self._handle_library(event, value)
        elif self.screen in (SCREEN_MENU, SCREEN_SONG, SCREEN_SETTINGS):
            self._handle_menu(event, value)
        elif self.screen == SCREEN_INFO:
            if event == inputs.ENC1_PRESS:
                self.go(SCREEN_SETTINGS)

    def _handle_now(self, event: str, value: int) -> None:
        app = self.app
        if event == inputs.ENC1:
            # Browsing from the main screen jumps straight into the library.
            self.go(SCREEN_LIBRARY)
            self.cursor[SCREEN_LIBRARY] = max(
                0, app.library.index_of(app.current_filename))
            self._move_cursor(value, len(app.library.ordered()))
        elif event == inputs.ENC2:
            song = app.current_song
            if song:
                song.settings.rate = max(0.25, min(4.0, round(
                    song.settings.rate + value * 0.02, 2)))
                app.player.set_rate(song.settings.rate)
                app.library.save_index()
                self.notify("Tempo %d%%" % round(song.settings.rate * 100), 1.0)
        elif event == inputs.ENC1_PRESS:
            self.go(SCREEN_MENU)

    def _handle_library(self, event: str, value: int) -> None:
        app = self.app
        order = app.library.ordered()
        if event == inputs.ENC1:
            self._move_cursor(value, len(order))
        elif event == inputs.ENC2:
            # Right knob reorders the setlist.
            if order:
                song = order[max(0, min(len(order) - 1, self.cursor[SCREEN_LIBRARY]))]
                if app.library.move(song.filename, 1 if value > 0 else -1):
                    self._move_cursor(1 if value > 0 else -1, len(order))
        elif event == inputs.ENC1_PRESS:
            if order:
                song = order[max(0, min(len(order) - 1, self.cursor[SCREEN_LIBRARY]))]
                app.load_song(song.filename, autoplay=True)
                self.go(SCREEN_NOW)

    def _handle_menu(self, event: str, value: int) -> None:
        items = self._items()
        if not items:
            return
        cur = max(0, min(len(items) - 1, self.cursor[self.screen]))
        if event == inputs.ENC1:
            self._move_cursor(value, len(items))
        elif event == inputs.ENC2:
            item = items[cur]
            if item.adjust:
                item.adjust(value)
        elif event == inputs.ENC1_PRESS:
            item = items[cur]
            if item.activate:
                item.activate()
            elif item.adjust:
                item.adjust(1)

    # -- rendering -------------------------------------------------------

    def render(self, c: Canvas) -> None:
        c.clear()
        if self.screen == SCREEN_NOW:
            self._render_now(c)
        elif self.screen == SCREEN_LIBRARY:
            self._render_library(c)
        elif self.screen == SCREEN_MENU:
            self._render_menu(c, "MENU")
        elif self.screen == SCREEN_SONG:
            self._render_menu(c, "SONG")
        elif self.screen == SCREEN_SETTINGS:
            self._render_menu(c, "SETTINGS")
        elif self.screen == SCREEN_INFO:
            self._render_info(c)
        elif self.screen == SCREEN_CONFIRM:
            self._render_confirm(c)

        if self.message and time.monotonic() < self.message_until:
            w = c.text_width(self.message, c.font_small)
            c.rect(0, 52, c.width - 1, 63, fill=True)
            c.draw.text(((c.width - w) // 2, 53), self.message,
                        font=c.font_small, fill=0)
        elif self.message:
            self.message = ""

    def _render_now(self, c: Canvas) -> None:
        app = self.app
        player = app.player
        song = app.current_song
        title = song.name if song else "No songs loaded"

        c.text(0, 0, c.ellipsize(title, 96), c.font)
        order = app.library.ordered()
        if order and song:
            c.text_right(c.width, 1, "%d/%d" % (app.library.index_of(song.filename) + 1,
                                                len(order)), c.font_small)
        c.hline(13)

        c.play_glyph(0, 16, player.state)
        c.text(13, 15, "%.1f BPM" % player.bpm() if song else "--", c.font)
        if song and song.settings.transpose:
            c.text_right(c.width, 15, "%+dst" % song.settings.transpose, c.font_small)
        elif song and abs(song.settings.rate - 1.0) > 0.001:
            c.text_right(c.width, 15, "%d%%" % round(song.settings.rate * 100),
                         c.font_small)

        duration = player.duration or (song.duration if song else 0.0)
        pos = player.position()
        c.progress(0, 30, c.width - 1, 8, (pos / duration) if duration else 0.0)

        c.text(0, 40, fmt_time(pos), c.font_small)
        c.text_right(c.width, 40, fmt_time(duration), c.font_small)

        route = song.settings.routing.describe() if song else ""
        c.text(0, 52, c.ellipsize(route, 100, c.font_small), c.font_small)
        flags = []
        if song and song.settings.loop:
            flags.append("LOOP")
        if app.cfg["auto_advance"]:
            flags.append(">>")
        if flags:
            c.text_right(c.width, 52, " ".join(flags), c.font_small)

    def _render_library(self, c: Canvas) -> None:
        app = self.app
        order = app.library.ordered()
        c.text(0, 0, "LIBRARY", c.font_small)
        c.text_right(c.width, 0, "%d songs" % len(order), c.font_small)
        c.hline(11)
        if not order:
            c.text_centre(28, "Upload MIDI files at", c.font_small)
            c.text_centre(40, app.cfg["hostname_label"], c.font_small)
            return
        top = self.scroll[SCREEN_LIBRARY]
        cur = self.cursor[SCREEN_LIBRARY]
        for row in range(VISIBLE_ROWS):
            i = top + row
            if i >= len(order):
                break
            song = order[i]
            y = 14 + row * ROW_HEIGHT
            selected = (i == cur)
            playing = song.filename == app.current_filename
            label = "%s%s" % ("▸" if playing else " ", song.name)
            c.text(1, y, c.ellipsize(label, 92, c.font_small), c.font_small,
                   invert=selected)
            if not selected:
                c.text_right(c.width - 1, y, song.duration_text, c.font_small)

    def _render_menu(self, c: Canvas, title: str) -> None:
        items = self._items()
        c.text(0, 0, title, c.font_small)
        if self.screen == SCREEN_SONG and self.app.current_song:
            c.text_right(c.width, 0, c.ellipsize(
                self.app.current_song.name, 78, c.font_small), c.font_small)
        c.hline(11)
        top = self.scroll[self.screen]
        cur = max(0, min(len(items) - 1, self.cursor[self.screen]))
        for row in range(VISIBLE_ROWS):
            i = top + row
            if i >= len(items):
                break
            item = items[i]
            y = 14 + row * ROW_HEIGHT
            c.text(1, y, item.label, c.font_small, invert=(i == cur))
            c.text_right(c.width - 1, y, item.getter(), c.font_small)

    def _render_info(self, c: Canvas) -> None:
        app = self.app
        c.text(0, 0, "SYSTEM", c.font_small)
        c.hline(11)
        rows = [
            ("IP", ip_address()),
            ("Web", "%s:%d" % (app.cfg["hostname_label"], app.cfg["web_port"])),
            ("CPU", "%.1f C" % cpu_temp()),
            ("Ports", ", ".join("%s:%s" % (p.name, type(p).__name__[:3])
                                for p in app.ports)),
        ]
        for i, (label, value) in enumerate(rows):
            y = 14 + i * ROW_HEIGHT
            c.text(1, y, label, c.font_small)
            c.text_right(c.width - 1, y, c.ellipsize(value, 88, c.font_small),
                         c.font_small)

    def _render_confirm(self, c: Canvas) -> None:
        prompt = self._confirm[0] if self._confirm else ""
        c.rect(4, 8, c.width - 5, 58)
        c.text_centre(14, prompt, c.font)
        c.text_centre(31, "press L = yes", c.font_small)
        c.text_centre(43, "hold  L = no", c.font_small)
