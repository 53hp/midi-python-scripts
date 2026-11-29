#!/usr/bin/env python3
"""
MIDI Bass Loop Cropper
======================

For every .mid / .midi file in a folder (searched recursively):

  1. Strips controller data. All Control Change (CC) messages, channel
     aftertouch, poly aftertouch and SysEx are removed. Notes (with their
     velocity), pitch bend, program changes and tempo / time-signature
     meta events are kept.
  2. Finds the bass line (track name "bass", a GM bass program 32-39, or
     otherwise the lowest-pitched melodic part; drums on channel 10 are
     never picked).
  3. Crops the song so it starts on the downbeat of the bar where the bass
     comes in. Tempo, time signature, program and pitch-bend state in force
     at that point are carried over to the new start.
  4. Makes it loop cleanly:
       - detects how many bars the bass phrase repeats over (1, 2, 4, 8, 16
         or 32 bars),
       - ends the file on a bar line that is a whole number of those
         phrases after the start, so the seam lands where the bass pattern
         restarts,
       - re-strikes notes held across the crop (pads) on beat 1,
       - cuts off any note still sounding at the loop point (no stuck
         notes) and drops notes that started before the crop,
       - puts End Of Track exactly on the loop point in every track, and
         adds "loopStart" / "loopEnd" markers.

Usage:
    python3 MIDI_Bass_Loop_Cropper.py "/path/to/midi folder"
    python3 MIDI_Bass_Loop_Cropper.py IN_FOLDER -o OUT_FOLDER
    python3 MIDI_Bass_Loop_Cropper.py IN_FOLDER --mode pattern --repeats 2

Modes:
    song     (default) keep everything from the bass entry to the end of the
             bass part, rounded to a whole number of bass phrases.
    pattern  keep only the first N phrases of the bass (--repeats, default 1),
             i.e. a short loop of the groove.

The original files are never changed; results go to OUT_FOLDER (default:
"<input folder>_bassloop"), keeping the same sub-folder structure.

Requires: pip install mido
"""

import argparse
import math
import os
import sys
from collections import defaultdict

try:
    import mido
except ImportError:
    sys.exit("This script needs mido:  pip3 install mido")


STRIP_TYPES = {"control_change", "aftertouch", "polytouch", "sysex"}
DRUM_CHANNEL = 9  # MIDI channel 10
PERIOD_CANDIDATES = (1, 2, 4, 8, 16, 32)
PERIOD_MATCH_THRESHOLD = 0.7


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def to_abs(track):
    """Track -> list of [abs_tick, msg]."""
    out, t = [], 0
    for msg in track:
        t += msg.time
        out.append([t, msg])
    return out


def is_note_on(msg):
    return msg.type == "note_on" and msg.velocity > 0


def is_note_off(msg):
    return msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0)


def bar_grid(mid, until_tick):
    """Return the tick of every bar line from 0 up past until_tick,
    following any time-signature changes in the file."""
    tpb = mid.ticks_per_beat
    ts = []
    for track in mid.tracks:
        for t, m in to_abs(track):
            if m.type == "time_signature":
                ts.append((t, m.numerator, m.denominator))
    ts.sort()
    if not ts or ts[0][0] > 0:
        ts.insert(0, (0, 4, 4))

    bars = []
    tick, i = 0, 0
    num, den = ts[0][1], ts[0][2]
    while tick <= until_tick:
        # apply any time-signature change that falls on/before this bar line
        while i + 1 < len(ts) and ts[i + 1][0] <= tick:
            i += 1
            num, den = ts[i][1], ts[i][2]
        bars.append(tick)
        bar_len = int(round(num * tpb * 4 / den))
        tick += max(bar_len, 1)
    bars.append(tick)
    return bars


def bar_index(bars, tick):
    """Index of the bar containing tick."""
    lo, hi = 0, len(bars) - 1
    while lo < hi:
        mid_ = (lo + hi + 1) // 2
        if bars[mid_] <= tick:
            lo = mid_
        else:
            hi = mid_ - 1
    return lo


# --------------------------------------------------------------------------
# bass detection
# --------------------------------------------------------------------------

def find_bass(mid, force_track=None, force_channel=None):
    """Return (track_index, channel) of the bass part, or None."""
    parts = defaultdict(lambda: {"pitches": [], "program": None, "name": ""})
    for ti, track in enumerate(mid.tracks):
        name = ""
        programs = {}
        for t, m in to_abs(track):
            if m.type == "track_name":
                name = m.name or ""
            elif m.type == "program_change":
                programs.setdefault(m.channel, m.program)
            elif is_note_on(m):
                p = parts[(ti, m.channel)]
                p["pitches"].append(m.note)
        for (pti, ch), p in parts.items():
            if pti == ti:
                p["name"] = name
                if ch in programs:
                    p["program"] = programs[ch]

    candidates = []
    for (ti, ch), p in parts.items():
        if force_track is not None and ti != force_track:
            continue
        if force_channel is not None and ch != force_channel:
            continue
        if ch == DRUM_CHANNEL and force_channel is None:
            continue
        if len(p["pitches"]) < 4:
            continue
        pitches = sorted(p["pitches"])
        median = pitches[len(pitches) // 2]
        mean = sum(pitches) / len(pitches)
        score = 0.0
        lname = p["name"].lower()
        if "bass" in lname and "drum" not in lname:
            score += 100
        if p["program"] is not None and 32 <= p["program"] <= 39:
            score += 80
        # lower is more bass-like; median 36 (C2) scores ~+40, 72 scores ~0
        score += max(0, 72 - median) * 1.1 + max(0, 72 - mean) * 0.1
        # mostly monophonic / low parts are favoured slightly
        if median < 52:
            score += 10
        candidates.append((score, ti, ch, median, p["name"]))

    if not candidates:
        return None
    candidates.sort(reverse=True)
    best = candidates[0]
    return best[1], best[2], best[3], best[4]


def bass_notes(mid, ti, ch):
    """List of (start, end, pitch) for the bass part."""
    notes, open_ = [], {}
    for t, m in to_abs(mid.tracks[ti]):
        if getattr(m, "channel", None) != ch:
            continue
        if is_note_on(m):
            open_.setdefault(m.note, []).append(t)
        elif is_note_off(m) and open_.get(m.note):
            s = open_[m.note].pop(0)
            notes.append((s, t, m.note))
    notes.sort()
    return notes


# --------------------------------------------------------------------------
# loop analysis
# --------------------------------------------------------------------------

def bar_signatures(notes, bars, first_bar, last_bar, tpb):
    """One hashable fingerprint per bar: (16th-note slot, pitch) pairs."""
    grid = max(tpb // 4, 1)
    sigs = []
    for b in range(first_bar, last_bar):
        s, e = bars[b], bars[b + 1]
        sigs.append(frozenset(
            (int(round((n[0] - s) / grid)), n[2]) for n in notes if s <= n[0] < e
        ))
    return sigs


def detect_period(sigs):
    """Bar count the bass repeats over, or None.

    Scores every candidate length; takes the shortest one that repeats
    nearly as well as the best (so an 8-bar phrase whose two halves differ
    slightly isn't mistaken for a 4-bar one)."""
    n = len(sigs)
    scores = {}
    for p in PERIOD_CANDIDATES:
        if n < 2 * p:
            break
        pairs = [(sigs[i], sigs[i + p]) for i in range(n - p)]
        pairs = [(a, b) for a, b in pairs if a or b]  # ignore silent/silent
        if len(pairs) < p:
            continue
        scores[p] = sum(1 for a, b in pairs if a == b) / len(pairs)
    good = {p: r for p, r in scores.items() if r >= PERIOD_MATCH_THRESHOLD}
    if not good:
        return None
    best = max(good.values())
    return min(p for p, r in good.items() if r >= best - 0.05)


def best_seam(sigs, unit, total_bars, max_trim=16):
    """Longest loop length (whole units, trimming at most max_trim bars off
    the end) whose last bars -> first bars transition really occurs in the
    bass part. Tries a 2-bar match first, then a 1-bar match."""
    n = len(sigs)
    top = (total_bars // unit) * unit
    for k in (2, 1):
        if n < 2 * k or not all(sigs[:k]):
            continue
        head = sigs[:k]
        entries = {tuple(sigs[j - k:j]) for j in range(k, n - k + 1) if sigs[j:j + k] == head}
        L = top
        while L >= max(unit, top - max_trim):
            tail = tuple(sigs[L - k:L])
            if all(tail) and tail in entries:
                return L
            L -= unit
    return None


# --------------------------------------------------------------------------
# main per-file processing
# --------------------------------------------------------------------------

def process(path, out_path, args):
    mid = mido.MidiFile(path, clip=True)
    tpb = mid.ticks_per_beat

    found = find_bass(mid, args.bass_track, args.bass_channel)
    if not found:
        return "SKIP  no bass part found"
    bti, bch, bmedian, bname = found
    notes = bass_notes(mid, bti, bch)
    if not notes:
        return "SKIP  bass part has no complete notes"

    song_end = max(t for tr in mid.tracks for t, _ in to_abs(tr))
    bars = bar_grid(mid, max(song_end, notes[-1][1]) + 1)

    # ---- where does the loop start? ------------------------------------
    first_bar = bar_index(bars, notes[0][0])
    if not args.keep_pickup:
        # bass only plays a pickup at the very end of the first bar -> start
        # on the next downbeat (the pickup comes back at the loop seam)
        s, e = bars[first_bar], bars[first_bar + 1]
        in_bar = [n for n in notes if s <= n[0] < e]
        if in_bar and all(n[0] >= s + (e - s) * 0.75 for n in in_bar):
            first_bar += 1
    start = bars[first_bar]

    # ---- where does the bass end? ---------------------------------------
    # judged by where the last bass note STARTS, so a note ringing a few
    # ticks over a bar line doesn't add an empty bar
    last_note_start = max(n[0] for n in notes)
    last_bar = bar_index(bars, max(last_note_start, start)) + 1  # exclusive
    total_bars = max(last_bar - first_bar, 1)

    sigs = bar_signatures(notes, bars, first_bar, last_bar, tpb)
    period = args.phrase_bars or detect_period(sigs) or 4
    # loop in whole groups of --bar-group bars (default 4) as well as whole
    # bass phrases, so a 1-bar riff doesn't give a 121-bar loop
    unit = math.lcm(period, max(args.bar_group, 1))

    if args.mode == "pattern":
        loop_bars = unit * args.repeats
    else:
        # round DOWN to whole units: rounding up would pad the end with
        # bars the bass doesn't play in, which leaves a hole at the seam
        loop_bars = (total_bars // unit) * unit or unit
        # prefer the longest length whose seam (last 2 bars -> first 2 bars)
        # really happens somewhere in the song's bass, so the loop point
        # sounds like the song carrying on
        seam = best_seam(sigs, unit, total_bars)
        if seam:
            loop_bars = seam
    if args.max_bars:
        loop_bars = min(loop_bars, max((args.max_bars // unit) * unit, unit))
    loop_bars = max(loop_bars, 1)

    while first_bar + loop_bars >= len(bars):
        bars.append(bars[-1] + (bars[-1] - bars[-2]))
    end = bars[first_bar + loop_bars]
    length = end - start

    # ---- rebuild every track --------------------------------------------
    out = mido.MidiFile(type=mid.type, ticks_per_beat=tpb)
    stripped = 0
    for ti, track in enumerate(mid.tracks):
        events = to_abs(track)
        state = {}          # carried-over state at the crop point
        keep_meta = []      # names etc. (no time meaning)
        body = []           # (tick, order, msg)
        sounding = {}       # (ch, note) -> count, for notes started in range
        order = 0

        # notes held across the crop point (e.g. long pad chords): re-strike
        # them on beat 1 so the loop doesn't start with a hole in it
        held, offs_at_start = {}, {}
        for t, m in events:
            if t > start:
                break
            key = (getattr(m, "channel", None), getattr(m, "note", None))
            if is_note_on(m) and t < start:
                held.setdefault(key, []).append(m)
            elif is_note_off(m) and held.get(key):
                held[key].pop(0)
                if t == start:
                    offs_at_start[key] = offs_at_start.get(key, 0) + 1
        if not args.no_restrike:
            for key, ons in held.items():
                if key[0] == DRUM_CHANNEL:
                    continue
                for m in ons:
                    sounding[key] = sounding.get(key, 0) + 1
                    body.append((0, 2, order, m.copy(time=0)))
                    order += 1

        for t, m in events:
            if m.type in STRIP_TYPES:
                stripped += 1
                continue
            if m.type == "end_of_track":
                continue
            if m.type == "marker" and m.text in ("loopStart", "loopEnd"):
                continue

            if t < start:
                if m.is_meta:
                    if m.type in ("set_tempo", "time_signature", "key_signature"):
                        state[m.type] = m
                    elif m.type in ("track_name", "instrument_name", "copyright"):
                        keep_meta.append(m)
                elif m.type == "program_change":
                    state[("prog", m.channel)] = m
                elif m.type == "pitchwheel":
                    state[("pw", m.channel)] = m
                continue  # notes before the crop are dropped

            if t >= end:
                # only note-offs for notes we let through matter; they get
                # cut to the loop point below
                continue

            rel = t - start
            if is_note_on(m):
                key = (m.channel, m.note)
                sounding[key] = sounding.get(key, 0) + 1
                body.append((rel, 2, order, m))
            elif is_note_off(m):
                key = (m.channel, m.note)
                if t == start and offs_at_start.get(key):
                    offs_at_start[key] -= 1  # ended a pre-crop note
                elif sounding.get(key):
                    sounding[key] -= 1
                    body.append((rel, 0, order, m))
                # else: off for a note that began before the crop -> drop
            else:
                body.append((rel, 1, order, m))
            order += 1

        # notes still on at the loop point -> close them exactly there
        for (ch, note), cnt in sounding.items():
            for _ in range(cnt):
                body.append((length, 0, order, mido.Message("note_off", channel=ch, note=note, velocity=0)))
                order += 1

        head = list(keep_meta)
        for k in ("set_tempo", "time_signature", "key_signature"):
            if k in state and not any(b[0] == 0 and b[3].type == k for b in body):
                head.append(state[k])
        for k, m in state.items():
            if isinstance(k, tuple):
                head.append(m)
        if ti == 0:
            head.insert(0, mido.MetaMessage("marker", text="loopStart"))

        body.sort(key=lambda x: (x[0], x[1], x[2]))
        timeline = [(0, h) for h in head] + [(b[0], b[3]) for b in body]
        if ti == 0:
            timeline.append((length, mido.MetaMessage("marker", text="loopEnd")))

        new = mido.MidiTrack()
        prev = 0
        for t, m in timeline:
            new.append(m.copy(time=t - prev))
            prev = t
        new.append(mido.MetaMessage("end_of_track", time=length - prev))
        out.tracks.append(new)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    out.save(out_path)

    label = bname or f"track {bti}"
    return (f"OK    bass='{label}' ch{bch + 1}  starts bar {first_bar + 1}  "
            f"phrase {period} bar{'s' if period != 1 else ''}  loop {loop_bars} bars  "
            f"({stripped} CC/aftertouch/sysex removed)")


def main():
    ap = argparse.ArgumentParser(description="Strip CCs, crop to the bass entry and make the bass loop cleanly.")
    ap.add_argument("input", help="folder of MIDI files (or a single .mid file)")
    ap.add_argument("-o", "--output", help="output folder (default: <input>_bassloop)")
    ap.add_argument("--mode", choices=("song", "pattern"), default="song",
                    help="song: keep from bass entry to end (default); pattern: just the bass phrase")
    ap.add_argument("--repeats", type=int, default=1, help="phrases to keep in pattern mode (default 1)")
    ap.add_argument("--phrase-bars", type=int, help="force the bass phrase length in bars instead of detecting it")
    ap.add_argument("--bar-group", type=int, default=4,
                    help="loop length is always a multiple of this many bars (default 4; 1 = off)")
    ap.add_argument("--max-bars", type=int, help="cap the loop length (rounded down to whole phrases)")
    ap.add_argument("--bass-track", type=int, help="force the bass track index (0-based)")
    ap.add_argument("--bass-channel", type=int, help="force the bass MIDI channel (1-16)")
    ap.add_argument("--no-restrike", action="store_true",
                    help="don't re-strike notes (pads etc.) held across the crop point")
    ap.add_argument("--keep-pickup", action="store_true",
                    help="start on the bar of a pickup note instead of the next downbeat")
    args = ap.parse_args()
    if args.bass_channel is not None:
        args.bass_channel -= 1

    src = os.path.abspath(os.path.expanduser(args.input))
    if os.path.isfile(src):
        files = [src]
        root = os.path.dirname(src)
        default_out = root + "_bassloop"
    else:
        root = src
        default_out = src.rstrip(os.sep) + "_bassloop"
        files = []
        for d, _, names in os.walk(root):
            for n in sorted(names):
                if n.lower().endswith((".mid", ".midi")) and not n.startswith("._"):
                    files.append(os.path.join(d, n))
    dst = os.path.abspath(os.path.expanduser(args.output)) if args.output else default_out
    if dst == root:
        sys.exit("Output folder must be different from the input folder.")

    ok = skip = fail = 0
    for f in files:
        rel = os.path.relpath(f, root)
        try:
            result = process(f, os.path.join(dst, rel), args)
        except Exception as e:  # corrupt files etc.
            result = f"FAIL  {type(e).__name__}: {e}"
        print(f"{rel}\n    {result}")
        if result.startswith("OK"):
            ok += 1
        elif result.startswith("SKIP"):
            skip += 1
        else:
            fail += 1
    print(f"\nDone: {ok} written, {skip} skipped, {fail} failed  ->  {dst}")


if __name__ == "__main__":
    main()
