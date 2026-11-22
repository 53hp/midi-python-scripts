"""Application object: owns the hardware, the library, and the render loop."""

from __future__ import annotations

import os
import signal
import subprocess
import threading
import time
from typing import Optional

from . import display, ports as ports_mod, smf
from .config import Config
from .display import Canvas
from .inputs import Controls
from .library import Library, Song
from .player import Player, build_schedule
from .ui import UI

FRAME_INTERVAL = 0.08          # ~12 fps is plenty for a progress bar
IDLE_FRAME_INTERVAL = 0.5


class App:
    def __init__(self, cfg: Optional[Config] = None, simulate: bool = False,
                 terminal_display: bool = False, echo_midi: bool = False):
        self.cfg = cfg or Config()
        self.simulate = simulate
        self.running = False

        self.ports = ports_mod.open_ports(self.cfg.out_devices,
                                          simulate=simulate, echo=echo_midi)
        self.player = Player(self.ports, realtime=self.cfg["realtime_thread"]
                             and not simulate)
        self.player.on_finish = self._on_finish
        self.player.on_activity = self._on_activity

        self.library = Library(self.cfg["songs_dir"], self.cfg["default_routing"])
        self.controls = Controls(self.cfg)
        self.device = display.open_device(self.cfg,
                                          force_terminal=terminal_display or simulate)
        size = self.device.size if self.device else (self.cfg["display_width"],
                                                     self.cfg["display_height"])
        self.canvas = Canvas(size[0], size[1])
        self.ui = UI(self)

        self.current_filename = ""
        self.current_song: Optional[Song] = None
        self._web = None
        self._lock = threading.RLock()

        first = self.library.ordered()
        if first:
            self.load_song(first[0].filename, autoplay=False)

    # -- song handling ---------------------------------------------------

    def load_song(self, filename: str, autoplay: bool = False) -> bool:
        song = self.library.by_filename(filename)
        if song is None or song.error:
            return False
        try:
            midi = smf.load(song.path)
        except (OSError, smf.MidiFileError) as exc:
            song.error = str(exc)
            self.ui.notify("Bad file")
            return False

        schedule = build_schedule(
            midi, song.settings.routing,
            transpose=song.settings.transpose,
            send_clock=self.cfg["send_clock"] and bool(song.settings.routing.clock_mask))
        with self._lock:
            self.current_filename = filename
            self.current_song = song
            self.player.load(schedule, song.name)
            self.player.set_rate(song.settings.rate)
            self.player.loop = song.settings.loop
        self.ui.dirty = True
        if autoplay:
            self.player.play()
        return True

    def reload_settings(self) -> None:
        """Rebuild the schedule after routing/transpose changed, keeping the
        playhead where it was so edits can be made while a song runs."""
        if not self.current_filename:
            return
        was_playing = self.player.state == "playing"
        position = self.player.position()
        self.library.save_index()
        self.load_song(self.current_filename, autoplay=False)
        if position > 0.05:
            self.player.seek(position)
        if was_playing:
            self.player.play()
        self.ui.dirty = True

    def next_song(self, autoplay: bool = True, delta: int = 1) -> bool:
        wrap = self.cfg["auto_advance"]
        song = self.library.neighbour(self.current_filename, delta, wrap=wrap)
        if not song:
            return False
        return self.load_song(song.filename, autoplay=autoplay)

    def _on_finish(self) -> None:
        if self.cfg["auto_advance"] and len(self.library.ordered()) > 1:
            # Defer: we're on the transport thread and load_song restarts it.
            threading.Timer(0.05, lambda: self.next_song(autoplay=True)).start()
        self.ui.dirty = True

    def _on_activity(self, mask: int) -> None:
        self.controls.blink_mask(mask)

    # -- maintenance actions ---------------------------------------------

    def rescan(self) -> None:
        self.library.rescan()
        self.ui.notify("%d songs" % len(self.library.songs))
        if self.current_filename and not self.library.by_filename(self.current_filename):
            order = self.library.ordered()
            if order:
                self.load_song(order[0].filename)
            else:
                self.player.stop()
                self.current_filename, self.current_song = "", None

    def import_usb(self) -> None:
        count = self.library.import_usb()
        self.ui.notify("Imported %d" % count)

    def shutdown(self) -> None:
        self.ui.notify("Shutting down…", 5.0)
        self._render_once()
        self.stop()
        subprocess.Popen(["sudo", "systemctl", "poweroff"])

    def reboot(self) -> None:
        self.ui.notify("Rebooting…", 5.0)
        self._render_once()
        self.stop()
        subprocess.Popen(["sudo", "systemctl", "reboot"])

    # -- main loop -------------------------------------------------------

    def _render_once(self) -> None:
        if not self.device or not self.canvas.image:
            return
        self.ui.render(self.canvas)
        try:
            self.device.display(self.canvas.image)
        except Exception as exc:                     # pragma: no cover
            print("midipedal: display error: %s" % exc)

    def start_web(self) -> None:
        if not self.cfg["web_enabled"]:
            return
        try:
            from .webui import WebServer
            self._web = WebServer(self, self.cfg["web_port"])
            self._web.start()
        except Exception as exc:
            print("midipedal: web UI not started: %s" % exc)

    def run(self) -> None:
        self.running = True
        self.controls.start()
        self.start_web()
        for sig in (signal.SIGINT, signal.SIGTERM):
            try:
                signal.signal(sig, lambda *_: self.stop())
            except ValueError:
                pass                                 # not on the main thread

        last_frame = 0.0
        while self.running:
            events = self.controls.drain(timeout=0.05)
            for name, value in events:
                self.ui.handle(name, value)

            now = time.monotonic()
            interval = FRAME_INTERVAL if self.player.state == "playing" \
                else IDLE_FRAME_INTERVAL
            if self.ui.dirty or (now - last_frame) >= interval:
                self.ui.dirty = False
                last_frame = now
                self._render_once()
        self._teardown()

    def stop(self) -> None:
        self.running = False

    def _teardown(self) -> None:
        try:
            self.player.shutdown()
        finally:
            self.controls.stop()
            self.ports.close()
            if self._web:
                self._web.stop()
            if self.device and hasattr(self.device, "cleanup"):
                try:
                    self.device.cleanup()
                except Exception:
                    pass
