"""Persistent settings.

One JSON file, written atomically so a power cut mid-save (very possible on a
pedal with no shutdown button) can't leave a truncated config behind.
"""

from __future__ import annotations

import json
import os
import tempfile
from typing import Any, Dict

DEFAULT_PATH = os.environ.get("MIDIPEDAL_CONFIG", "/etc/midipedal/config.json")

DEFAULTS: Dict[str, Any] = {
    # --- hardware ---------------------------------------------------------
    "port_a": "/dev/ttySC0",       # SC16IS752 channel A  -> MIDI OUT A
    "port_b": "/dev/ttySC1",       # SC16IS752 channel B  -> MIDI OUT B
    "port_c": "",                  # Pi PL011 /dev/ttyAMA0 -> optional OUT C
    "midi_in": "",                 # /dev/ttyAMA0 if the OPTO input is fitted
    "display_driver": "ssd1306",   # ssd1306 | sh1106 | none
    "display_address": 0x3C,
    "display_width": 128,
    "display_height": 64,
    "display_rotate": 0,           # 0..3, quarter turns
    "contrast": 200,

    # --- GPIO (BCM numbering, matches the PCB) ----------------------------
    "enc1_a": 17, "enc1_b": 27, "enc1_sw": 22,
    "enc2_a": 5,  "enc2_b": 6,  "enc2_sw": 13,
    "footswitch": 26,
    "led_a": 20, "led_b": 21,
    "fan_pwm": 12,
    "enc1_invert": False,
    "enc2_invert": False,

    # --- behaviour --------------------------------------------------------
    "songs_dir": "/var/lib/midipedal/songs",
    "send_clock": True,
    "auto_advance": True,          # play the next song in the setlist on finish
    "resume_last": False,
    "web_port": 8080,
    "web_enabled": True,
    "hostname_label": "midipedal.local",
    "realtime_thread": True,

    # --- default routing for songs with no stored override ----------------
    "default_routing": {"mode": "split", "split_channel": 8, "clock_mask": 3},
}


class Config:
    def __init__(self, path: str = DEFAULT_PATH):
        self.path = path
        self.data: Dict[str, Any] = dict(DEFAULTS)
        self.load()

    def load(self) -> None:
        try:
            with open(self.path, "r") as fh:
                stored = json.load(fh)
            if isinstance(stored, dict):
                self.data.update(stored)
        except (OSError, ValueError):
            pass  # first boot, or a corrupt file -> defaults

    def save(self) -> None:
        directory = os.path.dirname(self.path) or "."
        try:
            os.makedirs(directory, exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=directory, suffix=".tmp")
            with os.fdopen(fd, "w") as fh:
                json.dump(self.data, fh, indent=2, sort_keys=True)
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp, self.path)
        except OSError as exc:
            print("midipedal: could not save config: %s" % exc)

    def __getitem__(self, key: str) -> Any:
        return self.data.get(key, DEFAULTS.get(key))

    def __setitem__(self, key: str, value: Any) -> None:
        self.data[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, DEFAULTS.get(key, default))

    @property
    def out_devices(self):
        devices = [self["port_a"], self["port_b"]]
        if self["port_c"]:
            devices.append(self["port_c"])
        return devices
