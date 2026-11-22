"""Standard MIDI File reader.

Deliberately dependency-free: the pedal has to boot fast on a Pi Zero 2W and we
want byte-exact control over what goes down the wire, so we parse SMF ourselves
instead of pulling in mido/python-rtmidi.

Produces a flat, absolute-time event list per song.  Tick->second conversion is
done with the full tempo map, so files with mid-song tempo ramps play correctly.
"""

from __future__ import annotations

import os
import struct
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

# Meta event types we care about
META_TEXT = 0x01
META_COPYRIGHT = 0x02
META_TRACK_NAME = 0x03
META_INSTRUMENT = 0x04
META_MARKER = 0x06
META_CHANNEL_PREFIX = 0x20
META_END_OF_TRACK = 0x2F
META_SET_TEMPO = 0x51
META_TIME_SIGNATURE = 0x58
META_KEY_SIGNATURE = 0x59

DEFAULT_TEMPO = 500000  # microseconds per quarter note == 120 BPM


class MidiFileError(ValueError):
    pass


@dataclass
class Event:
    """One channel-voice / sysex / meta event at an absolute tick."""

    tick: int
    track: int
    status: int                      # full status byte, or 0xFF for meta
    data: bytes                      # payload *excluding* the status byte
    meta_type: int = -1              # only valid when status == 0xFF

    @property
    def is_meta(self) -> bool:
        return self.status == 0xFF

    @property
    def is_channel(self) -> bool:
        return 0x80 <= self.status <= 0xEF

    @property
    def channel(self) -> int:
        """0-based channel, or -1 for non-channel events."""
        return (self.status & 0x0F) if self.is_channel else -1

    @property
    def kind(self) -> int:
        """High nibble of a channel status byte (0x90 == note on, ...)."""
        return self.status & 0xF0

    def raw(self) -> bytes:
        return bytes([self.status]) + self.data


@dataclass
class TimedEvent:
    """An Event resolved to wall-clock seconds from song start."""

    time: float
    tick: int
    track: int
    event: Event


@dataclass
class MidiFile:
    path: str
    format: int
    division: int                      # ticks per quarter note (PPQ)
    tracks: int
    events: List[Event] = field(default_factory=list)
    track_names: Dict[int, str] = field(default_factory=dict)
    tempo_map: List[Tuple[int, int]] = field(default_factory=list)  # (tick, usec/qn)
    time_signature: Tuple[int, int] = (4, 4)
    smpte_fps: float = 0.0             # non-zero => SMPTE timing, division is ticks/frame

    # ---- derived -------------------------------------------------------

    @property
    def name(self) -> str:
        return os.path.splitext(os.path.basename(self.path))[0]

    @property
    def initial_tempo(self) -> int:
        return self.tempo_map[0][1] if self.tempo_map else DEFAULT_TEMPO

    @property
    def initial_bpm(self) -> float:
        return 60_000_000.0 / self.initial_tempo

    @property
    def used_channels(self) -> List[int]:
        seen = set()
        for ev in self.events:
            if ev.is_channel:
                seen.add(ev.channel)
        return sorted(seen)

    def ticks_to_seconds(self, target_tick: int) -> float:
        """Walk the tempo map to convert an absolute tick to seconds."""
        if self.smpte_fps:
            return target_tick / (self.smpte_fps * self.division)
        seconds = 0.0
        prev_tick = 0
        tempo = DEFAULT_TEMPO
        for tick, new_tempo in self.tempo_map:
            if tick >= target_tick:
                break
            seconds += (tick - prev_tick) * tempo / (self.division * 1_000_000.0)
            prev_tick, tempo = tick, new_tempo
        seconds += (target_tick - prev_tick) * tempo / (self.division * 1_000_000.0)
        return seconds

    def timed_events(self) -> List[TimedEvent]:
        """All events in play order with absolute seconds attached.

        Computed in one forward pass rather than calling ticks_to_seconds per
        event, which would be quadratic on dense files.
        """
        out: List[TimedEvent] = []
        tempo_iter = list(self.tempo_map)
        ti = 0
        seconds = 0.0
        prev_tick = 0
        tempo = DEFAULT_TEMPO
        for ev in self.events:
            # advance through any tempo changes at or before this event
            while ti < len(tempo_iter) and tempo_iter[ti][0] <= ev.tick:
                t_tick, t_val = tempo_iter[ti]
                if not self.smpte_fps:
                    seconds += (t_tick - prev_tick) * tempo / (self.division * 1_000_000.0)
                prev_tick = t_tick
                tempo = t_val
                ti += 1
            if self.smpte_fps:
                at = ev.tick / (self.smpte_fps * self.division)
            else:
                at = seconds + (ev.tick - prev_tick) * tempo / (self.division * 1_000_000.0)
            out.append(TimedEvent(time=at, tick=ev.tick, track=ev.track, event=ev))
        return out

    @property
    def duration(self) -> float:
        if not self.events:
            return 0.0
        return self.ticks_to_seconds(self.events[-1].tick)


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------


def _read_varlen(buf: bytes, pos: int) -> Tuple[int, int]:
    value = 0
    for _ in range(4):
        if pos >= len(buf):
            raise MidiFileError("truncated variable-length quantity")
        byte = buf[pos]
        pos += 1
        value = (value << 7) | (byte & 0x7F)
        if not byte & 0x80:
            return value, pos
    raise MidiFileError("variable-length quantity longer than 4 bytes")


def _parse_track(buf: bytes, track_index: int, out: List[Event],
                 names: Dict[int, str], tempo_map: List[Tuple[int, int]],
                 time_sig: List[Tuple[int, int]]) -> None:
    pos = 0
    tick = 0
    running_status = 0
    end = len(buf)
    while pos < end:
        delta, pos = _read_varlen(buf, pos)
        tick += delta
        if pos >= end:
            break
        status = buf[pos]
        if status & 0x80:
            pos += 1
            if status < 0xF0:
                running_status = status
        else:
            if not running_status:
                raise MidiFileError("running status used before any status byte")
            status = running_status

        if status == 0xFF:                                   # meta
            if pos + 1 > end:
                break
            meta_type = buf[pos]
            pos += 1
            length, pos = _read_varlen(buf, pos)
            data = buf[pos:pos + length]
            pos += length
            if meta_type == META_END_OF_TRACK:
                out.append(Event(tick, track_index, 0xFF, data, META_END_OF_TRACK))
                break
            if meta_type == META_SET_TEMPO and len(data) == 3:
                tempo_map.append((tick, (data[0] << 16) | (data[1] << 8) | data[2]))
            elif meta_type == META_TRACK_NAME:
                names.setdefault(track_index, data.decode("latin-1", "replace").strip())
            elif meta_type == META_TIME_SIGNATURE and len(data) >= 2:
                time_sig.append((data[0], 1 << data[1]))
            out.append(Event(tick, track_index, 0xFF, data, meta_type))

        elif status in (0xF0, 0xF7):                         # sysex
            length, pos = _read_varlen(buf, pos)
            data = buf[pos:pos + length]
            pos += length
            out.append(Event(tick, track_index, status, data))

        else:                                                # channel voice
            nbytes = 1 if (status & 0xF0) in (0xC0, 0xD0) else 2
            data = buf[pos:pos + nbytes]
            if len(data) < nbytes:
                break
            pos += nbytes
            out.append(Event(tick, track_index, status, data))


def load(path: str) -> MidiFile:
    with open(path, "rb") as fh:
        blob = fh.read()

    if len(blob) < 14 or blob[0:4] != b"MThd":
        raise MidiFileError("not a Standard MIDI File (missing MThd)")

    hdr_len = struct.unpack(">I", blob[4:8])[0]
    fmt, ntracks, division = struct.unpack(">HHh", blob[8:14])
    pos = 8 + hdr_len

    smpte_fps = 0.0
    if division < 0:                       # SMPTE timing
        fps = -(division >> 8)
        if fps == 29:
            smpte_fps = 29.97
        else:
            smpte_fps = float(fps)
        division = division & 0xFF
    if division == 0:
        raise MidiFileError("invalid time division of 0")

    events: List[Event] = []
    names: Dict[int, str] = {}
    tempo_map: List[Tuple[int, int]] = []
    time_sig: List[Tuple[int, int]] = []

    track_index = 0
    while pos + 8 <= len(blob) and track_index < ntracks:
        chunk_id = blob[pos:pos + 4]
        chunk_len = struct.unpack(">I", blob[pos + 4:pos + 8])[0]
        body = blob[pos + 8:pos + 8 + chunk_len]
        pos += 8 + chunk_len
        if chunk_id != b"MTrk":
            continue                        # spec says skip unknown chunks
        _parse_track(body, track_index, events, names, tempo_map, time_sig)
        track_index += 1

    # Stable sort keeps same-tick ordering as written, but make sure note-offs
    # land before note-ons at an identical tick so re-triggered notes survive.
    def sort_key(ev: Event) -> Tuple[int, int, int]:
        if ev.is_meta:
            prio = 0
        elif ev.kind == 0x80 or (ev.kind == 0x90 and len(ev.data) > 1 and ev.data[1] == 0):
            prio = 1
        elif ev.kind in (0xB0, 0xC0):
            prio = 2
        else:
            prio = 3
        return (ev.tick, prio, ev.track)

    events.sort(key=sort_key)
    tempo_map.sort(key=lambda t: t[0])

    return MidiFile(
        path=path,
        format=fmt,
        division=division,
        tracks=track_index,
        events=events,
        track_names=names,
        tempo_map=tempo_map or [(0, DEFAULT_TEMPO)],
        time_signature=time_sig[0] if time_sig else (4, 4),
        smpte_fps=smpte_fps,
    )


def probe(path: str) -> Optional[Dict[str, object]]:
    """Cheap metadata read for library listings.  None if unreadable."""
    try:
        mf = load(path)
    except (OSError, MidiFileError):
        return None
    return {
        "name": mf.name,
        "duration": mf.duration,
        "bpm": mf.initial_bpm,
        "tracks": mf.tracks,
        "channels": mf.used_channels,
        "time_signature": "%d/%d" % mf.time_signature,
    }
