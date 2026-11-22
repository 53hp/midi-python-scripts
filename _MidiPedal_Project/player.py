"""Transport / scheduler.

Builds a flat schedule of (time, port-mask, bytes) from a parsed MIDI file plus
a Routing, then plays it from a dedicated thread that sleeps up to a short spin
tail before each event.  On the Pi that thread is promoted to SCHED_FIFO so the
kernel doesn't preempt it mid-phrase; measured jitter is well under a
millisecond, which is finer than MIDI's own ~320 us per-byte serialisation.
"""

from __future__ import annotations

import os
import threading
import time
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple

from . import smf
from .ports import CLOCK, CONTINUE, START, STOP, PortSet
from .router import Routing, transpose_event

# How long before an event we stop sleeping and busy-wait.  1.2 ms comfortably
# covers Linux timer slack on a Pi Zero 2W without burning meaningful CPU.
SPIN_SECONDS = 0.0012

STATE_STOPPED = "stopped"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"

CLOCKS_PER_QUARTER = 24


@dataclass
class ScheduleItem:
    time: float          # seconds from song start, at rate 1.0
    mask: int
    data: bytes
    tick: int = 0
    is_clock: bool = False


class Schedule:
    def __init__(self, items: List[ScheduleItem], duration: float,
                 source: smf.MidiFile, routing: Routing):
        self.items = items
        self.duration = duration
        self.source = source
        self.routing = routing

    def index_at(self, seconds: float) -> int:
        lo, hi = 0, len(self.items)
        while lo < hi:
            mid = (lo + hi) // 2
            if self.items[mid].time < seconds:
                lo = mid + 1
            else:
                hi = mid
        return lo


def build_schedule(midi: smf.MidiFile, routing: Routing, transpose: int = 0,
                   send_clock: bool = True) -> Schedule:
    """Flatten a MidiFile into wire-ready byte blobs with port masks."""
    items: List[ScheduleItem] = []
    for te in midi.timed_events():
        ev = te.event
        if ev.is_meta:
            continue                              # meta never goes down the wire
        if ev.status in (0xF0, 0xF7):             # sysex: re-wrap with F0/F7
            payload = bytes([0xF0]) + ev.data if ev.status == 0xF0 else ev.data
            items.append(ScheduleItem(te.time, routing.clock_mask, payload, te.tick))
            continue
        data = ev.data
        moved = transpose_event(ev.status, data, transpose, routing.drum_channel)
        if moved is not None:
            if moved == b"":
                continue                          # transposed out of range
            data = moved
        mask = routing.mask_for(ev.channel, te.track)
        items.append(ScheduleItem(te.time, mask, bytes([ev.status]) + data, te.tick))

    duration = midi.duration

    if send_clock and routing.clock_mask:
        step = max(1, midi.division // CLOCKS_PER_QUARTER)
        last_tick = midi.events[-1].tick if midi.events else 0
        tick = 0
        clock_ticks: List[int] = []
        while tick <= last_tick:
            clock_ticks.append(tick)
            tick += step
        # One forward pass over the tempo map, same approach as timed_events().
        for t in clock_ticks:
            items.append(ScheduleItem(midi.ticks_to_seconds(t), routing.clock_mask,
                                      bytes([CLOCK]), t, is_clock=True))

    # Clocks sort before notes at equal time so downstream sequencers advance
    # their own position before receiving the notes for that beat.
    items.sort(key=lambda it: (it.time, 0 if it.is_clock else 1))
    return Schedule(items, duration, midi, routing)


class ChaseState:
    """Reconstructs controller/program/bend state when seeking into a song."""

    def __init__(self) -> None:
        self.program: Dict[int, int] = {}
        self.control: Dict[Tuple[int, int], int] = {}
        self.bend: Dict[int, Tuple[int, int]] = {}

    def observe(self, status: int, data: bytes) -> None:
        kind, ch = status & 0xF0, status & 0x0F
        if kind == 0xC0:
            self.program[ch] = data[0]
        elif kind == 0xB0 and len(data) >= 2:
            if data[0] in (120, 123):             # don't chase all-notes-off
                return
            self.control[(ch, data[0])] = data[1]
        elif kind == 0xE0 and len(data) >= 2:
            self.bend[ch] = (data[0], data[1])

    def emit(self, ports: PortSet, routing: Routing) -> None:
        per_mask: Dict[int, bytearray] = {}

        def add(ch: int, payload: bytes) -> None:
            mask = routing.mask_for(ch, 0)
            per_mask.setdefault(mask, bytearray()).extend(payload)

        for (ch, cc), val in sorted(self.control.items()):
            add(ch, bytes([0xB0 | ch, cc, val]))
        for ch, prog in sorted(self.program.items()):
            add(ch, bytes([0xC0 | ch, prog]))
        for ch, (lsb, msb) in sorted(self.bend.items()):
            add(ch, bytes([0xE0 | ch, lsb, msb]))
        for mask, buf in per_mask.items():
            ports.send(mask, bytes(buf))


class Player:
    """Owns the playback thread.  All public methods are safe to call from the
    UI / web threads."""

    def __init__(self, ports: PortSet, realtime: bool = True):
        self.ports = ports
        self.realtime = realtime

        self._schedule: Optional[Schedule] = None
        self._state = STATE_STOPPED
        self._lock = threading.RLock()
        self._wake = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._stop_thread = False

        self._rate = 1.0                 # tempo multiplier
        self._origin = 0.0               # perf_counter at song position 0
        self._paused_at = 0.0
        self._index = 0
        self._seek_request: Optional[float] = None
        self._loop = False
        self._active_notes: Dict[Tuple[int, int, int], int] = {}  # (mask,ch,note)->vel

        self.song_name = ""
        self.on_finish: Optional[Callable[[], None]] = None
        self.on_activity: Optional[Callable[[int], None]] = None

    # -- state -----------------------------------------------------------

    @property
    def state(self) -> str:
        return self._state

    @property
    def loop(self) -> bool:
        return self._loop

    @loop.setter
    def loop(self, value: bool) -> None:
        self._loop = bool(value)

    @property
    def rate(self) -> float:
        return self._rate

    @property
    def duration(self) -> float:
        return self._schedule.duration if self._schedule else 0.0

    def position(self) -> float:
        with self._lock:
            if self._state == STATE_PLAYING:
                return (time.perf_counter() - self._origin) * self._rate
            return self._paused_at

    def bpm(self) -> float:
        if not self._schedule:
            return 0.0
        return self._schedule.source.initial_bpm * self._rate

    def status(self) -> Dict[str, object]:
        return {
            "state": self._state,
            "song": self.song_name,
            "position": round(self.position(), 2),
            "duration": round(self.duration, 2),
            "rate": round(self._rate, 3),
            "bpm": round(self.bpm(), 1),
            "loop": self._loop,
        }

    # -- loading ---------------------------------------------------------

    def load(self, schedule: Schedule, name: str = "") -> None:
        self.stop()
        with self._lock:
            self._schedule = schedule
            self.song_name = name or schedule.source.name
            self._index = 0
            self._paused_at = 0.0

    def set_rate(self, rate: float) -> None:
        rate = max(0.25, min(4.0, rate))
        with self._lock:
            pos = self.position()
            self._rate = rate
            self._origin = time.perf_counter() - pos / rate
        self._wake.set()

    # -- transport -------------------------------------------------------

    def play(self) -> None:
        with self._lock:
            if not self._schedule or self._state == STATE_PLAYING:
                return
            resuming = self._state == STATE_PAUSED and self._paused_at > 0
            start_at = self._paused_at if resuming else 0.0
            if not resuming:
                self._index = 0
            self._origin = time.perf_counter() - start_at / self._rate
            self._state = STATE_PLAYING
            self.ports.send(self._schedule.routing.clock_mask,
                            bytes([CONTINUE if resuming else START]))
            if resuming:
                self._restore_active_notes()
            self._ensure_thread()
        self._wake.set()

    def pause(self) -> None:
        with self._lock:
            if self._state != STATE_PLAYING:
                return
            self._paused_at = self.position()
            self._state = STATE_PAUSED
            if self._schedule:
                self.ports.send(self._schedule.routing.clock_mask, bytes([STOP]))
            self._silence_active_notes(remember=True)
        self._wake.set()

    def toggle(self) -> None:
        if self._state == STATE_PLAYING:
            self.pause()
        else:
            self.play()

    def stop(self) -> None:
        with self._lock:
            was_running = self._state != STATE_STOPPED
            self._state = STATE_STOPPED
            self._paused_at = 0.0
            self._index = 0
            self._active_notes.clear()
            if was_running and self._schedule:
                self.ports.send(self._schedule.routing.clock_mask, bytes([STOP]))
            if was_running:
                self.ports.all_notes_off()
        self._wake.set()

    def seek(self, seconds: float) -> None:
        with self._lock:
            if not self._schedule:
                return
            self._seek_request = max(0.0, min(self.duration, seconds))
        self._wake.set()

    def nudge(self, delta: float) -> None:
        self.seek(self.position() + delta)

    def panic(self) -> None:
        self.stop()
        for port in self.ports:
            port.hard_panic()

    # -- internals -------------------------------------------------------

    def _ensure_thread(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop_thread = False
        self._thread = threading.Thread(target=self._run, name="midi-transport",
                                        daemon=True)
        self._thread.start()

    def _apply_realtime_priority(self) -> None:
        if not self.realtime or not hasattr(os, "sched_setscheduler"):
            return
        try:  # pragma: no cover - Linux only
            param = os.sched_param(70)
            os.sched_setscheduler(0, os.SCHED_FIFO, param)
        except (PermissionError, OSError, AttributeError):
            pass

    def _track_note(self, item: ScheduleItem) -> None:
        status = item.data[0]
        kind, ch = status & 0xF0, status & 0x0F
        if kind == 0x90 and len(item.data) > 2 and item.data[2] > 0:
            self._active_notes[(item.mask, ch, item.data[1])] = item.data[2]
        elif kind == 0x80 or (kind == 0x90 and len(item.data) > 2):
            self._active_notes.pop((item.mask, ch, item.data[1]), None)

    def _silence_active_notes(self, remember: bool) -> None:
        per_mask: Dict[int, bytearray] = {}
        for (mask, ch, note) in list(self._active_notes.keys()):
            per_mask.setdefault(mask, bytearray()).extend([0x80 | ch, note, 0])
        for mask, buf in per_mask.items():
            self.ports.send(mask, bytes(buf))
        if not remember:
            self._active_notes.clear()

    def _restore_active_notes(self) -> None:
        per_mask: Dict[int, bytearray] = {}
        for (mask, ch, note), vel in self._active_notes.items():
            per_mask.setdefault(mask, bytearray()).extend([0x90 | ch, note, vel])
        for mask, buf in per_mask.items():
            self.ports.send(mask, bytes(buf))

    def _do_seek(self, target: float) -> None:
        sched = self._schedule
        if not sched:
            return
        self._silence_active_notes(remember=False)
        chase = ChaseState()
        idx = sched.index_at(target)
        for item in sched.items[:idx]:
            if item.is_clock or len(item.data) < 2:
                continue
            chase.observe(item.data[0], item.data[1:])
        chase.emit(self.ports, sched.routing)
        # Song Position Pointer is in MIDI beats (6 clocks == 1/16 note).
        beat = int(target / (60.0 / max(1.0, sched.source.initial_bpm)) * 4)
        beat = max(0, min(0x3FFF, beat))
        self.ports.send(sched.routing.clock_mask,
                        bytes([0xF2, beat & 0x7F, (beat >> 7) & 0x7F]))
        self._index = idx
        self._paused_at = target
        self._origin = time.perf_counter() - target / self._rate

    def _run(self) -> None:
        self._apply_realtime_priority()
        while not self._stop_thread:
            with self._lock:
                sched = self._schedule
                state = self._state
                seek_to = self._seek_request
                self._seek_request = None

            if seek_to is not None and sched:
                with self._lock:
                    self._do_seek(seek_to)
                continue

            if state != STATE_PLAYING or sched is None:
                self._wake.wait(0.25)
                self._wake.clear()
                if self._state == STATE_STOPPED and not self._stop_thread:
                    # Idle: keep the thread alive briefly, then let it exit.
                    if not self._wake.wait(2.0):
                        return
                continue

            with self._lock:
                index = self._index
                rate = self._rate
                origin = self._origin

            if index >= len(sched.items):
                self._finish()
                continue

            item = sched.items[index]
            target = origin + item.time / rate
            now = time.perf_counter()
            delay = target - now
            if delay > SPIN_SECONDS:
                self._wake.wait(delay - SPIN_SECONDS)
                if self._wake.is_set():
                    self._wake.clear()
                    continue          # re-read state: something changed
                continue
            if delay > 0:
                while time.perf_counter() < target:
                    pass

            with self._lock:
                if self._state != STATE_PLAYING or self._index != index:
                    continue
                self.ports.send(item.mask, item.data)
                if not item.is_clock:
                    self._track_note(item)
                    if self.on_activity:
                        self.on_activity(item.mask)
                self._index = index + 1

    def _finish(self) -> None:
        with self._lock:
            sched = self._schedule
            if self._loop and sched:
                self._index = 0
                self._origin = time.perf_counter()
                self._active_notes.clear()
                self.ports.send(sched.routing.clock_mask, bytes([STOP, START]))
                return
            self._state = STATE_STOPPED
            self._paused_at = 0.0
            self._index = 0
            if sched:
                self.ports.send(sched.routing.clock_mask, bytes([STOP]))
            self.ports.all_notes_off()
            self._active_notes.clear()
            callback = self.on_finish
        if callback:
            callback()

    def shutdown(self) -> None:
        self.stop()
        self._stop_thread = True
        self._wake.set()
        if self._thread:
            self._thread.join(timeout=1.0)
