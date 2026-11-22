"""Routing: deciding which physical MIDI OUT each event leaves by.

A MIDI file has 16 channels; the pedal has two (optionally three) DIN/TRS
outputs.  Rather than invent a bespoke format we support a handful of modes
that cover how people actually use a hardware file player, plus a free-form
per-channel map for anything else.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

MASK_A = 0b001
MASK_B = 0b010
MASK_C = 0b100

MODE_ALL_A = "all_a"
MODE_ALL_B = "all_b"
MODE_MIRROR = "mirror"        # every event to both A and B
MODE_SPLIT = "split"          # channels <= split_channel -> A, rest -> B
MODE_ODD_EVEN = "odd_even"    # odd channels -> A, even -> B
MODE_BY_TRACK = "by_track"    # even track index -> A, odd -> B
MODE_CUSTOM = "custom"        # explicit per-channel mask

MODES = (MODE_ALL_A, MODE_ALL_B, MODE_MIRROR, MODE_SPLIT,
         MODE_ODD_EVEN, MODE_BY_TRACK, MODE_CUSTOM)

MODE_LABELS = {
    MODE_ALL_A: "All -> A",
    MODE_ALL_B: "All -> B",
    MODE_MIRROR: "Mirror A+B",
    MODE_SPLIT: "Split at ch",
    MODE_ODD_EVEN: "Odd/Even",
    MODE_BY_TRACK: "By track",
    MODE_CUSTOM: "Custom map",
}


@dataclass
class Routing:
    mode: str = MODE_SPLIT
    split_channel: int = 8            # 1-based; channels 1..8 -> A
    channel_map: Dict[int, int] = field(default_factory=dict)  # 0-based ch -> mask
    track_map: Dict[int, int] = field(default_factory=dict)    # track idx -> mask
    clock_mask: int = MASK_A | MASK_B  # which ports get MIDI clock/transport
    drum_channel: int = 9              # 0-based (channel 10), never transposed

    def mask_for(self, channel: int, track: int) -> int:
        """channel is 0-based, or -1 for non-channel events."""
        if channel < 0:
            # SysEx and the like follow whichever ports carry clock.
            return self.clock_mask
        if self.mode == MODE_ALL_A:
            return MASK_A
        if self.mode == MODE_ALL_B:
            return MASK_B
        if self.mode == MODE_MIRROR:
            return MASK_A | MASK_B
        if self.mode == MODE_SPLIT:
            return MASK_A if channel < self.split_channel else MASK_B
        if self.mode == MODE_ODD_EVEN:
            return MASK_A if channel % 2 == 0 else MASK_B
        if self.mode == MODE_BY_TRACK:
            if track in self.track_map:
                return self.track_map[track]
            return MASK_A if track % 2 == 0 else MASK_B
        if self.mode == MODE_CUSTOM:
            return self.channel_map.get(channel, MASK_A)
        return MASK_A

    def describe(self) -> str:
        if self.mode == MODE_SPLIT:
            return "Ch 1-%d -> A, %d-16 -> B" % (self.split_channel, self.split_channel + 1)
        return MODE_LABELS.get(self.mode, self.mode)

    def to_dict(self) -> Dict[str, object]:
        return {
            "mode": self.mode,
            "split_channel": self.split_channel,
            "channel_map": {str(k): v for k, v in self.channel_map.items()},
            "track_map": {str(k): v for k, v in self.track_map.items()},
            "clock_mask": self.clock_mask,
        }

    @classmethod
    def from_dict(cls, raw: Optional[Dict[str, object]]) -> "Routing":
        r = cls()
        if not raw:
            return r
        mode = str(raw.get("mode", r.mode))
        if mode in MODES:
            r.mode = mode
        try:
            r.split_channel = max(1, min(15, int(raw.get("split_channel", r.split_channel))))
        except (TypeError, ValueError):
            pass
        try:
            r.clock_mask = int(raw.get("clock_mask", r.clock_mask)) & 0b111
        except (TypeError, ValueError):
            pass
        for key, dest in (("channel_map", r.channel_map), ("track_map", r.track_map)):
            src = raw.get(key) or {}
            if isinstance(src, dict):
                for k, v in src.items():
                    try:
                        dest[int(k)] = int(v) & 0b111
                    except (TypeError, ValueError):
                        continue
        return r


def transpose_event(status: int, data: bytes, semitones: int,
                    drum_channel: int) -> Optional[bytes]:
    """Return transposed payload for note on/off, or None to leave as-is.

    Notes pushed outside 0..127 are dropped (returns b"") so we never emit an
    out-of-range data byte -- some synths latch on those.
    """
    kind = status & 0xF0
    if semitones == 0 or kind not in (0x80, 0x90, 0xA0):
        return None
    if (status & 0x0F) == drum_channel:
        return None
    note = data[0] + semitones
    if note < 0 or note > 127:
        return b""
    return bytes([note]) + data[1:]
