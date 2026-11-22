"""Panel controls: two EC11 encoders, their push switches, and a footswitch.

The board RC-filters every switch line (1k series + 100n to ground, 10k pull-up
to 3V3), which kills contact bounce well enough that a plain 1 kHz polling loop
beats interrupt-driven decoding here -- no missed edges, no callback storms
when a knob is spun hard.

Backends, tried in order: lgpio (Raspberry Pi OS Bookworm and later), RPi.GPIO
(older images), then a no-op stub so the app still runs on a laptop.
"""

from __future__ import annotations

import queue
import threading
import time
from typing import Dict, List, Optional, Tuple

# Quadrature transition table indexed by (previous << 2) | current.
# Illegal transitions (both lines changing at once) score 0 and are dropped.
_QUAD = (0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0)

POLL_INTERVAL = 0.001
LONG_PRESS = 0.60
DEBOUNCE = 0.020

# Event names pushed onto the queue
ENC1 = "enc1"; ENC2 = "enc2"
ENC1_PRESS = "enc1_press"; ENC2_PRESS = "enc2_press"
ENC1_LONG = "enc1_long"; ENC2_LONG = "enc2_long"
FOOT_PRESS = "foot_press"; FOOT_LONG = "foot_long"


class GpioBackend:
    """Thin shim over whichever GPIO library is present."""

    def __init__(self) -> None:
        self.kind = "stub"
        self._handle = None
        self._lg = None
        self._rpi = None
        try:
            import lgpio
            self._lg = lgpio
            self._handle = lgpio.gpiochip_open(0)
            self.kind = "lgpio"
            return
        except Exception:
            pass
        try:  # pragma: no cover - legacy images only
            import RPi.GPIO as GPIO
            GPIO.setmode(GPIO.BCM)
            GPIO.setwarnings(False)
            self._rpi = GPIO
            self.kind = "rpi.gpio"
        except Exception:
            pass

    @property
    def available(self) -> bool:
        return self.kind != "stub"

    def setup_input(self, pin: int) -> None:
        if self._lg:
            self._lg.gpio_claim_input(self._handle, pin, self._lg.SET_PULL_UP)
        elif self._rpi:
            self._rpi.setup(pin, self._rpi.IN, pull_up_down=self._rpi.PUD_UP)

    def setup_output(self, pin: int, value: int = 0) -> None:
        if self._lg:
            self._lg.gpio_claim_output(self._handle, pin, value)
        elif self._rpi:
            self._rpi.setup(pin, self._rpi.OUT, initial=value)

    def read(self, pin: int) -> int:
        if self._lg:
            return self._lg.gpio_read(self._handle, pin)
        if self._rpi:
            return self._rpi.input(pin)
        return 1              # pulled up == released

    def write(self, pin: int, value: int) -> None:
        if self._lg:
            self._lg.gpio_write(self._handle, pin, value)
        elif self._rpi:
            self._rpi.output(pin, value)

    def close(self) -> None:
        try:
            if self._lg and self._handle is not None:
                self._lg.gpiochip_close(self._handle)
            elif self._rpi:
                self._rpi.cleanup()
        except Exception:
            pass


class _Encoder:
    def __init__(self, name: str, pin_a: int, pin_b: int, invert: bool = False):
        self.name = name
        self.pin_a = pin_a
        self.pin_b = pin_b
        self.invert = invert
        self.state = 0
        self.accum = 0

    def update(self, a: int, b: int) -> int:
        """Feed a new sample; returns -1/0/+1 detent steps."""
        current = (a << 1) | b
        index = (self.state << 2) | current
        self.state = current
        self.accum += _QUAD[index]
        # EC11 detents sit at a full quadrature cycle: 4 counts per click.
        if self.accum >= 4:
            self.accum = 0
            return -1 if self.invert else 1
        if self.accum <= -4:
            self.accum = 0
            return 1 if self.invert else -1
        return 0


class _Button:
    def __init__(self, name: str, pin: int, press_event: str, long_event: str):
        self.name = name
        self.pin = pin
        self.press_event = press_event
        self.long_event = long_event
        self.stable = 1
        self.last_raw = 1
        self.changed_at = 0.0
        self.pressed_at = 0.0
        self.long_fired = False

    def update(self, raw: int, now: float) -> Optional[Tuple[str, int]]:
        if raw != self.last_raw:
            self.last_raw = raw
            self.changed_at = now
            return None
        if raw != self.stable and (now - self.changed_at) >= DEBOUNCE:
            self.stable = raw
            if raw == 0:                       # active low: just pressed
                self.pressed_at = now
                self.long_fired = False
            else:                              # released
                if not self.long_fired:
                    return (self.press_event, 0)
            return None
        if self.stable == 0 and not self.long_fired and \
                (now - self.pressed_at) >= LONG_PRESS:
            self.long_fired = True
            return (self.long_event, 0)
        return None


class Controls:
    """Polls the panel and publishes (event, value) tuples on a queue."""

    def __init__(self, cfg, backend: Optional[GpioBackend] = None):
        self.cfg = cfg
        self.gpio = backend or GpioBackend()
        self.events: "queue.Queue[Tuple[str, int]]" = queue.Queue(maxsize=256)
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._led_until: Dict[int, float] = {}

        self.encoders = [
            _Encoder(ENC1, cfg["enc1_a"], cfg["enc1_b"], cfg["enc1_invert"]),
            _Encoder(ENC2, cfg["enc2_a"], cfg["enc2_b"], cfg["enc2_invert"]),
        ]
        self.buttons = [
            _Button("sw1", cfg["enc1_sw"], ENC1_PRESS, ENC1_LONG),
            _Button("sw2", cfg["enc2_sw"], ENC2_PRESS, ENC2_LONG),
        ]
        if cfg["footswitch"]:
            self.buttons.append(_Button("foot", cfg["footswitch"],
                                        FOOT_PRESS, FOOT_LONG))
        self.leds = [cfg["led_a"], cfg["led_b"]]

    @property
    def available(self) -> bool:
        return self.gpio.available

    # -- lifecycle -------------------------------------------------------

    def start(self) -> None:
        if not self.gpio.available:
            print("midipedal: no GPIO backend, panel controls disabled")
            return
        for enc in self.encoders:
            self.gpio.setup_input(enc.pin_a)
            self.gpio.setup_input(enc.pin_b)
            enc.state = (self.gpio.read(enc.pin_a) << 1) | self.gpio.read(enc.pin_b)
        for btn in self.buttons:
            self.gpio.setup_input(btn.pin)
        for led in self.leds:
            if led:
                self.gpio.setup_output(led, 0)
        self._thread = threading.Thread(target=self._run, name="panel", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=0.5)
        for led in self.leds:
            if led:
                try:
                    self.gpio.write(led, 0)
                except Exception:
                    pass
        self.gpio.close()

    # -- LEDs ------------------------------------------------------------

    def blink(self, index: int, duration: float = 0.04) -> None:
        """Light an activity LED; the poll loop turns it back off."""
        if 0 <= index < len(self.leds) and self.leds[index]:
            pin = self.leds[index]
            if pin not in self._led_until:
                try:
                    self.gpio.write(pin, 1)
                except Exception:
                    return
            self._led_until[pin] = time.monotonic() + duration

    def blink_mask(self, mask: int) -> None:
        for i in range(len(self.leds)):
            if mask & (1 << i):
                self.blink(i)

    # -- polling ---------------------------------------------------------

    def _run(self) -> None:
        read = self.gpio.read
        while not self._stop.is_set():
            now = time.monotonic()
            for enc in self.encoders:
                step = enc.update(read(enc.pin_a), read(enc.pin_b))
                if step:
                    self._emit((enc.name, step))
            for btn in self.buttons:
                hit = btn.update(read(btn.pin), now)
                if hit:
                    self._emit(hit)
            if self._led_until:
                for pin, deadline in list(self._led_until.items()):
                    if now >= deadline:
                        del self._led_until[pin]
                        try:
                            self.gpio.write(pin, 0)
                        except Exception:
                            pass
            time.sleep(POLL_INTERVAL)

    def _emit(self, item: Tuple[str, int]) -> None:
        try:
            self.events.put_nowait(item)
        except queue.Full:
            pass    # UI is wedged; dropping input beats blocking the poll loop

    def drain(self, timeout: float = 0.05) -> List[Tuple[str, int]]:
        """Collect pending events, coalescing repeated encoder steps so a fast
        spin moves the selection smoothly instead of queueing up lag."""
        out: List[Tuple[str, int]] = []
        try:
            out.append(self.events.get(timeout=timeout))
        except queue.Empty:
            return out
        while True:
            try:
                out.append(self.events.get_nowait())
            except queue.Empty:
                break
        merged: List[Tuple[str, int]] = []
        for name, value in out:
            if merged and name in (ENC1, ENC2) and merged[-1][0] == name:
                merged[-1] = (name, merged[-1][1] + value)
            else:
                merged.append((name, value))
        return merged
