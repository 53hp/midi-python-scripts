"""
Chordominicon V2 — DFA Loop Generator
Inspired by Cut Copy / LCD Soundsystem / The Rapture

Structure:
  - First 4 unique chords from CSV record, looped the whole track
  - Breakdown drops to first 2 chords only
  - Arp steps through chord tone intervals, density shifts per section
  - Bass walks root/fourth/fifth locked to kick
  - DFA four-on-floor drums, section-aware layering
  - No CC automation
  - Outro fade

Track/Channel layout:
  Track 1 — Lead Arp   — MIDI Channel 1  (device ch 1)
  Track 2 — Bass       — MIDI Channel 2  (device ch 2)
  Track 3 — Chords     — MIDI Channel 3  (device ch 3)
  Track 4 — Drums      — MIDI Channel 10 (device ch 10)

Sections (positional, not tag-based):
  intro      0.00 - 0.12   bass + kick only, no lead
  build      0.12 - 0.22   chords in, lead sparse (half bar steps)
  groove     0.22 - 0.42   full arrangement, lead quarter notes
  breakdown  0.42 - 0.52   2 chords only, bass + kick, stripped back
  build2     0.52 - 0.62   rebuild, lead quarter notes
  peak       0.62 - 0.82   lead 8th notes, clap + ride in
  outro      0.82 - 1.00   gradual fade
"""

import os
import re
import random
import csv
from mido import MidiFile, MidiTrack, Message, MetaMessage, bpm2tempo

# ── PATHS ─────────────────────────────────────────────────────────────────────
CSV_PATH   = "/Users/danoconnor/Desktop/MIDI Library/Python/my_chord_collection.csv"
OUTPUT_DIR = "/Users/danoconnor/Desktop/MIDI Library/Python/Output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

TICKS_PER_BEAT = 480

# ── CHANNEL MAP ───────────────────────────────────────────────────────────────
CH_LEAD   = 0   # device ch 1
CH_BASS   = 1   # device ch 2
CH_CHORDS = 2   # device ch 3
CH_DRUMS  = 9   # device ch 10

# ── LEAD NOTE RANGE ───────────────────────────────────────────────────────────
LEAD_LO = 36    # C2
LEAD_HI = 43    # G2

# ── DRUM NOTES ────────────────────────────────────────────────────────────────
KICK=36; SNARE=38; CLAP=39; CHAT=42; OHAT=46; RIDE=51

# ── SECTIONS (positional 0.0-1.0) ────────────────────────────────────────────
SECTIONS = [
    ('intro',     0.00, 0.12),
    ('build',     0.12, 0.22),
    ('groove',    0.22, 0.42),
    ('breakdown', 0.42, 0.52),
    ('build2',    0.52, 0.62),
    ('peak',      0.62, 0.82),
    ('outro',     0.82, 1.00),
]

def get_section(position):
    for name, start, end in SECTIONS:
        if start <= position < end:
            return name
    return 'outro'

# ── NOTE MAP ──────────────────────────────────────────────────────────────────
NOTE_MAP = {
    'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,
    'F#':6,'Fs':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11
}

# ── LOAD CSV ──────────────────────────────────────────────────────────────────
def load_random_record(path):
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = [r for r in reader if r.get('chords','').strip()]
    return random.choice(rows)

# ── CHORD PARSER ──────────────────────────────────────────────────────────────
def parse_chord(chord_str):
    chord_str = chord_str.strip()
    if not chord_str or chord_str.startswith('<'):
        return None
    if '/' in chord_str:
        chord_str = chord_str.split('/')[0]
    root = None
    suffix = ''
    for name in sorted(NOTE_MAP.keys(), key=len, reverse=True):
        if chord_str.startswith(name):
            root = NOTE_MAP[name]
            suffix = chord_str[len(name):]
            break
    if root is None:
        return None
    is_power = False
    if 'no3d' in suffix:
        intervals = [0, 7]; is_power = True
    elif 'min7' in suffix or 'm7' in suffix:
        intervals = [0, 3, 7, 10]
    elif 'maj7' in suffix:
        intervals = [0, 4, 7, 11]
    elif 'dim' in suffix:
        intervals = [0, 3, 6]
    elif 'aug' in suffix:
        intervals = [0, 4, 8]
    elif 'sus4' in suffix:
        intervals = [0, 5, 7]
    elif 'sus2' in suffix:
        intervals = [0, 2, 7]
    elif 'add9' in suffix or 'add2' in suffix:
        intervals = [0, 4, 7, 14]
    elif '7' in suffix and 'maj' not in suffix:
        intervals = [0, 4, 7, 10]
    elif 'min' in suffix or (suffix.startswith('m') and not suffix.startswith('maj')):
        intervals = [0, 3, 7]
    else:
        intervals = [0, 4, 7]
    return (root, intervals, is_power)

def chord_notes(root, intervals, octave=3):
    base = 12 * (octave + 1) + root
    return sorted([base + i for i in intervals])

def transpose_into_range(note, lo, hi):
    while note < lo:
        note += 12
    while note > hi:
        note -= 12
    if lo <= note <= hi:
        return note
    return None

# ── EXTRACT FIRST 4 UNIQUE CHORDS FROM CSV ────────────────────────────────────
def extract_loop_chords(chords_str):
    """
    Pull first 4 unique chords from the record.
    Returns list of (raw_str, root, intervals, is_power) tuples.
    """
    tokens = chords_str.split()
    seen_roots = []
    loop_chords = []

    for token in tokens:
        if token.startswith('<') and token.endswith('>'):
            continue
        parsed = parse_chord(token)
        if parsed is None:
            continue
        root, intervals, is_power = parsed
        # Deduplicate by root
        if root not in seen_roots:
            seen_roots.append(root)
            loop_chords.append((token, root, intervals, is_power))
        if len(loop_chords) == 4:
            break

    # If fewer than 2 chords found, just repeat what we have
    if len(loop_chords) == 0:
        return [(('C', 0, [0,4,7], False))]
    while len(loop_chords) < 2:
        loop_chords.append(loop_chords[0])

    return loop_chords

# ── BPM — DFA biased 118-125 ──────────────────────────────────────────────────
BPM_VOTES = {
    'soul':100,'gospel':100,'ballad':100,
    'classic rock':118,'funk':118,'disco':118,'r&b':118,'country':100,
    'art rock':118,'ambient':108,'folk':108,'dream pop':118,'downtempo':108,
    'alternative rock':118,'indie':118,'oxford indie':118,'permanent wave':118,
    'dance-punk':118,'disco-punk':118,
    'post-punk':125,'new wave':125,'synth-pop':125,
    'electronic':125,'dance':125,'techno':125,
    'punk':125,'noise rock':118,'hardcore':118,
}
ALLOWED_BPMS = [100,108,118,125,128]

def select_bpm(genres_str, decade):
    votes = []
    g = genres_str.lower() if genres_str else ''
    for tag, bpm in BPM_VOTES.items():
        if tag in g:
            votes.append(bpm)
    if not votes:
        votes = [118]
    # DFA bias toward 118
    votes += [118, 118]
    chosen = max(set(votes), key=votes.count)
    return min(ALLOWED_BPMS, key=lambda x: abs(x-chosen))

# ── KEY ───────────────────────────────────────────────────────────────────────
def infer_key(loop_chords):
    # First chord root = tonic
    _, root, intervals, _ = loop_chords[0]
    is_minor = 3 in intervals
    NAMES = ['C','Cs','D','Eb','E','F','Fs','G','Ab','A','Bb','B']
    return NAMES[root % 12] + ('m' if is_minor else ''), is_minor

# ── TOTAL BARS ────────────────────────────────────────────────────────────────
def calc_total_bars(bpm, minutes=6.0):
    return int((minutes * 60) / (4 * 60 / bpm))

# ── INSTRUMENTS ───────────────────────────────────────────────────────────────
def select_instruments(genres_str):
    g = genres_str.lower() if genres_str else ''
    if any(x in g for x in ['punk','alternative','post-punk']):
        return 4, 33, 4
    elif any(x in g for x in ['electronic','new wave','permanent wave','synth-pop']):
        return 2, 38, 2
    elif any(x in g for x in ['art rock','oxford indie']):
        return 4, 33, 0
    elif any(x in g for x in ['soul','r&b','funk']):
        return 4, 35, 4
    elif any(x in g for x in ['folk','country']):
        return 24, 32, 25
    else:
        return 4, 33, 4

# ── FILENAME ──────────────────────────────────────────────────────────────────
def build_filename(genres_str, key_name, bpm):
    g = genres_str.lower() if genres_str else ''
    if 'punk' in g:                  prefix='discpunk'
    elif 'art rock' in g:            prefix='artrock_'
    elif 'oxford indie' in g:        prefix='oxindiek'
    elif 'permanent wave' in g:      prefix='permwave'
    elif 'new wave' in g:            prefix='newwavek'
    elif 'electronic' in g:          prefix='elecbeat'
    elif 'soul' in g or 'r&b' in g:  prefix='soulgrov'
    elif 'folk' in g:                prefix='folkbeat'
    else:                            prefix='remixtrk'
    rand_letter = random.choice('abcdefghijklmnopqrstuvwxyz')
    return f"{prefix[:8]}{key_name}{bpm}{rand_letter}.mid"

# ── HELPERS ───────────────────────────────────────────────────────────────────
def tk(beats): return int(beats * TICKS_PER_BEAT)
def non(ch,n,v,t=0): return Message('note_on', channel=ch,note=n,velocity=v,time=t)
def nof(ch,n,t=0):   return Message('note_off',channel=ch,note=n,velocity=0,time=t)
def hvel(base, r=8): return max(1, min(127, base + random.randint(-r, r)))

def get_chord_for_bar(bar, loop_chords, full_loop, breakdown_loop):
    """Return chord tuple for this bar based on which loop is active."""
    n = len(full_loop)
    return full_loop[bar % n]

# ── TRACK 1 — LEAD ARP (CH 0 = device ch 1) ──────────────────────────────────
# All timing handled as per-bar deltas from 0 — no absolute tick math
def build_lead_track(total_bars, bpm, lead_inst, loop_chords, breakdown_loop):
    t = MidiTrack()
    t.append(MetaMessage('set_tempo', tempo=bpm2tempo(bpm), time=0))
    t.append(MetaMessage('track_name', name='Lead', time=0))
    t.append(Message('program_change', channel=CH_LEAD, program=lead_inst, time=0))

    n_full  = len(loop_chords)
    n_break = len(breakdown_loop)
    BAR     = tk(4)   # ticks per bar — constant

    for bar in range(total_bars):
        position = bar / total_bars
        section  = get_section(position)

        # Which chord this bar
        if section == 'breakdown':
            _, root, intervals, _ = breakdown_loop[bar % n_break]
        else:
            _, root, intervals, _ = loop_chords[bar % n_full]

        # Arc up through chord intervals then back down
        notes_up      = list(intervals)
        notes_down    = list(reversed(intervals[:-1]))
        arp_intervals = notes_up + notes_down

        # Transpose each into C2-G2
        base      = 12 * 3 + root
        arp_notes = []
        for interval in arp_intervals:
            n = transpose_into_range(base + interval, LEAD_LO, LEAD_HI)
            if n is not None:
                arp_notes.append(n)

        # Density and velocity per section
        if section == 'intro':
            # Silent — just write a silent bar and move on
            t.append(Message('note_on', channel=CH_LEAD,
                             note=60, velocity=0, time=BAR))
            continue

        if not arp_notes:
            t.append(Message('note_on', channel=CH_LEAD,
                             note=60, velocity=0, time=BAR))
            continue

        if section == 'build':
            step_beats = 2.0;  vel_base = 70
        elif section == 'groove':
            step_beats = 1.0;  vel_base = 82
        elif section == 'breakdown':
            step_beats = 2.0;  vel_base = 62
        elif section == 'build2':
            build_prog = min(1.0, (position - 0.52) / 0.10)
            step_beats = 1.0;  vel_base = int(72 + build_prog * 15)
        elif section == 'peak':
            step_beats = 0.5;  vel_base = 95
        else:  # outro
            outro_prog = (position - 0.82) / 0.18
            if random.random() < outro_prog * 0.8:
                t.append(Message('note_on', channel=CH_LEAD,
                                 note=60, velocity=0, time=BAR))
                continue
            step_beats = 1.0
            vel_base   = max(1, int(80 * (1.0 - outro_prog)))

        step_ticks    = tk(step_beats)
        note_ticks    = int(step_ticks * 0.8)
        gap_ticks     = step_ticks - note_ticks
        steps_per_bar = int(round(4.0 / step_beats))
        arp_len       = len(arp_notes)

        # Build per-bar event list with offsets from bar start (0-based)
        # List of (offset_from_bar_start, 'on'/'off', note, vel)
        raw = []
        for step in range(steps_per_bar):
            note   = arp_notes[(bar * steps_per_bar + step) % arp_len]
            offset = step * step_ticks
            vel    = hvel(vel_base, 8)
            raw.append((offset,              'on',  note, vel))
            raw.append((offset + note_ticks, 'off', note, 0))

        raw.sort(key=lambda x: (x[0], 0 if x[1]=='on' else 1))

        # Write events as deltas, all relative within bar
        cursor = 0
        for offset, etype, note, vel in raw:
            delta = offset - cursor
            if delta < 0:
                delta = 0
            if etype == 'on':
                t.append(non(CH_LEAD, note, vel, delta))
            else:
                t.append(nof(CH_LEAD, note, delta))
            cursor = offset

        # Pad remaining ticks to complete the bar
        bar_used = steps_per_bar * step_ticks
        remaining = BAR - bar_used
        if remaining > 0:
            t.append(Message('note_on', channel=CH_LEAD,
                             note=60, velocity=0, time=remaining))
        elif remaining < 0:
            # Safety — shouldn't happen but clamp
            pass

    return t

# ── TRACK 2 — BASS (CH 1 = device ch 2) — DFA STYLE ──────────────────────────
# Root/fourth/fifth walking, locked to kick, 8th notes in peak
def build_bass_track(total_bars, bpm, bass_inst, loop_chords, breakdown_loop):
    t = MidiTrack()
    t.append(MetaMessage('track_name', name='Bass', time=0))
    t.append(Message('program_change', channel=CH_BASS, program=bass_inst, time=0))

    n_full  = len(loop_chords)
    n_break = len(breakdown_loop)

    for bar in range(total_bars):
        position = bar / total_bars
        section  = get_section(position)

        if section == 'breakdown':
            _, root, intervals, is_power = breakdown_loop[bar % n_break]
        else:
            _, root, intervals, is_power = loop_chords[bar % n_full]

        bn    = 24 + root          # octave 2
        fifth = bn + 7
        fourth = bn + 5
        # Next chord root for walking
        if section == 'breakdown':
            next_root = 24 + breakdown_loop[(bar+1) % n_break][1]
        else:
            next_root = 24 + loop_chords[(bar+1) % n_full][1]
        walk = next_root if abs(next_root - bn) <= 5 else (bn+2 if next_root > bn else bn-2)

        outro_prog = max(0, (position - 0.82) / 0.18)

        def bv(offset=0):
            base = 95 if section == 'peak' else (85 if section in ('groove','build2') else 78)
            v = hvel(base + offset, 7)
            if section == 'outro':
                v = int(v * max(0.1, 1.0 - outro_prog))
            return max(1, v)

        events = []

        if section == 'intro':
            # Beat 1 and 3 only, quiet
            for beat in [0, 2]:
                on  = tk(bar*4 + beat)
                off = on + tk(0.8)
                events += [(on,'on',bn,bv(-15)),(off,'off',bn,0)]

        elif section == 'breakdown':
            # Quarter notes, root only
            for beat in range(4):
                on  = tk(bar*4 + beat)
                off = on + tk(0.45)
                events += [(on,'on',bn,bv(-10)),(off,'off',bn,0)]

        elif section == 'peak':
            # 8th notes — driving, root/fourth/fifth/walk pattern
            pattern = [bn, bn, fourth, bn, fifth, bn, bn, walk]
            for i, note in enumerate(pattern):
                on  = tk(bar*4 + i*0.5)
                off = on + tk(0.4)
                vel = bv(8 if i==0 else (0 if i%2==0 else -8))
                events += [(on,'on',note,vel),(off,'off',note,0)]

        else:
            # Quarter note DFA pump — root, root, fifth, walk
            pattern = [bn, bn, fifth, walk]
            # Extend for longer durations
            for beat in range(4):
                note = pattern[beat % len(pattern)]
                on   = tk(bar*4 + beat)
                off  = on + tk(0.45)
                vel  = bv(8 if beat==0 else (-5 if beat==3 else 0))
                events += [(on,'on',note,vel),(off,'off',note,0)]

            # Outro random dropout
            if section == 'outro' and random.random() < outro_prog * 0.7:
                events = []
                t.append(Message('note_on',channel=CH_BASS,note=bn,velocity=0,
                                time=tk(4)))
                continue

        events.sort(key=lambda x: (x[0], 0 if x[1]=='on' else 1))
        prev = 0
        for tick, etype, note, vel in events:
            delta = tick - prev
            if etype=='on': t.append(non(CH_BASS, note, vel, delta))
            else:           t.append(nof(CH_BASS, note, delta))
            prev = tick

        bar_end = tk((bar+1)*4)
        if prev < bar_end:
            t.append(Message('note_on',channel=CH_BASS,note=bn,
                            velocity=0,time=bar_end-prev))

    return t

# ── TRACK 3 — CHORDS (CH 2 = device ch 3) — DFA STABS ───────────────────────
# Short stabs beat 1 + beat 3, offbeat chop in peak
# Pads every 4 bars underneath, long sustain
def build_chord_track(total_bars, bpm, chord_inst, loop_chords, breakdown_loop, inversion):
    t = MidiTrack()
    t.append(MetaMessage('track_name', name='Chords', time=0))
    t.append(Message('program_change', channel=CH_CHORDS, program=chord_inst, time=0))

    n_full  = len(loop_chords)
    n_break = len(breakdown_loop)

    def inv_notes(root, intervals, octave=3):
        notes = chord_notes(root, intervals, octave)
        if not notes or inversion == 0:
            return notes
        inv = inversion % len(notes)
        return notes[inv:] + [n+12 for n in notes[:inv]]

    for bar in range(total_bars):
        position  = bar / total_bars
        section   = get_section(position)
        outro_prog = max(0, (position - 0.82) / 0.18)

        if section == 'breakdown':
            _, root, intervals, _ = breakdown_loop[bar % n_break]
        else:
            _, root, intervals, _ = loop_chords[bar % n_full]

        notes     = inv_notes(root, intervals, octave=3)
        stab_len  = tk(0.28)
        bar_ticks = tk(4)
        bar_start = tk(bar * 4)

        def cv(base, offset=0):
            v = hvel(base + offset, 7)
            if section == 'outro':
                v = int(v * max(0.05, 1.0 - outro_prog))
                if random.random() < outro_prog * 0.8:
                    return 0
            return max(1, v)

        vel_map = {
            'intro':55,'build':68,'groove':80,
            'breakdown':58,'build2':75,'peak':95,'outro':70
        }
        base_vel = vel_map.get(section, 75)

        events = []

        # ── PAD every 4 bars, long sustain underneath ─────────────────────────
        if bar % 4 == 0 and section not in ('intro','breakdown'):
            pad_notes = chord_notes(root, intervals, octave=3)
            pad_dur   = tk(16)   # 4 bars sustained
            pad_vel   = cv(base_vel - 22)
            if pad_vel > 0:
                for n in pad_notes:
                    events.append((bar_start, 'on',  n, pad_vel))
                    events.append((bar_start + pad_dur, 'off', n, 0))

        if section == 'intro':
            # No stabs, just pad occasionally
            pass

        elif section == 'breakdown':
            # Single quiet stab beat 1 only
            v = cv(base_vel)
            if v > 0:
                for n in notes[:2]:
                    events.append((bar_start, 'on',  n, v))
                    events.append((bar_start + stab_len, 'off', n, 0))

        elif section == 'peak':
            # Beat 1, and-of-2 chop, beat 3
            v1 = cv(base_vel)
            v2 = cv(base_vel - 10)
            v3 = cv(base_vel - 4)
            if v1 > 0:
                # Beat 1
                for n in notes:
                    events.append((bar_start, 'on', n, v1))
                    events.append((bar_start + stab_len, 'off', n, 0))
                # And of 2 — offbeat chop (2 notes only)
                chop = bar_start + tk(1.5)
                for n in notes[:2]:
                    events.append((chop, 'on',  n, v2))
                    events.append((chop + stab_len, 'off', n, 0))
                # Beat 3
                b3 = bar_start + tk(2)
                for n in notes:
                    events.append((b3, 'on',  n, v3))
                    events.append((b3 + stab_len, 'off', n, 0))

        else:
            # Beat 1 and beat 3
            v1 = cv(base_vel)
            v2 = cv(base_vel - 6)
            if v1 > 0:
                for n in notes:
                    events.append((bar_start, 'on',  n, v1))
                    events.append((bar_start + stab_len, 'off', n, 0))
                b3 = bar_start + tk(2)
                for n in notes:
                    events.append((b3, 'on',  n, v2))
                    events.append((b3 + stab_len, 'off', n, 0))

        if not events:
            t.append(Message('note_on',channel=CH_CHORDS,note=60,
                            velocity=0,time=bar_ticks))
            continue

        events.sort(key=lambda x: (x[0], 0 if x[1]=='on' else 1))
        # Clip to bar boundaries for safety
        bar_end = bar_start + bar_ticks
        events = [(tick, etype, note, vel)
                  for tick,etype,note,vel in events
                  if tick >= bar_start]

        prev = bar_start
        for tick, etype, note, vel in events:
            if tick > bar_end:
                break
            delta = tick - prev
            if etype=='on': t.append(non(CH_CHORDS, note, vel, delta))
            else:           t.append(nof(CH_CHORDS, note, delta))
            prev = tick

        if prev < bar_end:
            t.append(Message('note_on',channel=CH_CHORDS,note=60,
                            velocity=0,time=bar_end-prev))

    return t

# ── TRACK 4 — DRUMS (CH 9 = device ch 10) — DFA ──────────────────────────────
def build_drum_track(total_bars, bpm):
    t = MidiTrack()
    t.append(MetaMessage('track_name', name='Drums', time=0))

    bar_num = 0

    def write_bar(hits, bar_ticks):
        seen   = set()
        events = []
        for note, offset, dur, vel in hits:
            key = (note, offset)
            if key not in seen:
                seen.add(key)
                events.append((offset, 'on',  note, dur, vel))
                events.append((min(offset+dur, bar_ticks), 'off', note, 0, 0))
        events.sort(key=lambda x: (x[0], 0 if x[1]=='on' else 1))
        prev = 0
        for tick, etype, note, _, vel in events:
            delta = tick - prev
            if etype=='on': t.append(non(CH_DRUMS, note, vel, delta))
            else:           t.append(nof(CH_DRUMS, note, delta))
            prev = tick
        remaining = bar_ticks - prev
        if remaining > 0:
            t.append(Message('note_on',channel=CH_DRUMS,
                            note=KICK,velocity=0,time=remaining))

    for bar in range(total_bars):
        bar_num  += 1
        position  = bar / total_bars
        section   = get_section(position)
        outro_prog = max(0, (position - 0.82) / 0.18)
        bar_ticks = tk(4)
        h = []
        beat=tk(1); eighth=tk(0.5); sixteenth=tk(0.25)

        def dv(base, r=7):
            v = hvel(base, r)
            if section == 'outro':
                v = int(v * max(0.1, 1.0 - outro_prog))
                if random.random() < outro_prog * 0.6:
                    return 0
            return max(1, v)

        # ── KICK — four on floor always (except breakdown sparse) ─────────────
        if section == 'breakdown':
            # Just beat 1 and 3 in breakdown
            for b in [0, 2]:
                v = dv(100)
                if v: h.append((KICK, b*beat, eighth, v))
        else:
            for b in range(4):
                v = dv(105 if b==0 else 98)
                if v: h.append((KICK, b*beat, eighth, v))

        # ── SNARE — 2 and 4 ───────────────────────────────────────────────────
        if section not in ('intro',) or bar_num > 3:
            for b in [1, 3]:
                v = dv(92)
                if v: h.append((SNARE, b*beat, eighth, v))

        # ── CLAP — layered with snare in peak ─────────────────────────────────
        if section == 'peak':
            for b in [1, 3]:
                v = dv(85)
                if v: h.append((CLAP, b*beat, eighth, v))

        # ── HATS — 8th notes ─────────────────────────────────────────────────
        if section not in ('intro','breakdown') or bar_num > 2:
            for i in range(8):
                v = dv(80 if i%2==0 else 68)
                if v: h.append((CHAT, i*eighth, sixteenth, v))

        # ── OPEN HAT — offbeats, alternating pattern ─────────────────────────
        if section not in ('intro','breakdown'):
            ohat_positions = [tk(1.75),tk(3.75)] if bar_num%2==0 else [tk(0.75),tk(2.75)]
            for ob in ohat_positions:
                v = dv(72)
                if v: h.append((OHAT, ob, eighth, v))

        # ── RIDE — every offbeat 16th in peak and groove ─────────────────────
        if section in ('peak','groove'):
            for i in range(1, 8, 2):   # odd 8th positions
                v = dv(62)
                if v: h.append((RIDE, i*eighth, sixteenth, v))

        # ── BREAKDOWN — strip everything except kick and snare ────────────────
        if section == 'breakdown':
            h = [(n,o,d,v) for n,o,d,v in h if n in (KICK,SNARE)]

        write_bar(h, bar_ticks)

    return t

# ── MAIN ──────────────────────────────────────────────────────────────────────
def main():
    print("Loading CSV and picking random record...")
    record = load_random_record(CSV_PATH)

    chords_raw   = record.get('chords','')
    genres_str   = record.get('genres', record.get('main_genre',''))
    decade       = record.get('decade','')
    artist_id    = record.get('artist_id','')
    release_date = record.get('release_date','')
    song_id      = record.get('id', record.get('song_id','unknown'))

    # Extract 4 chord loop from CSV
    loop_chords    = extract_loop_chords(chords_raw)
    breakdown_loop = loop_chords[:2]   # First 2 chords for breakdown

    key_name, _                      = infer_key(loop_chords)
    bpm                              = select_bpm(genres_str, decade)
    total_bars                       = calc_total_bars(bpm, minutes=6.0)
    lead_inst, bass_inst, chord_inst = select_instruments(genres_str)
    inversion                        = random.choices([0,1,2,3], weights=[40,25,20,15])[0]
    inv_names                        = {0:'root position',1:'1st inversion',
                                        2:'2nd inversion',3:'3rd inversion'}
    filename                         = build_filename(genres_str, key_name, bpm)
    out_path                         = os.path.join(OUTPUT_DIR, filename)

    print(f"\n{'='*57}")
    print(f"RECORD SELECTED")
    print(f"{'='*57}")
    print(f"  ID:           {song_id}")
    print(f"  Artist:       {artist_id}")
    print(f"  Genres:       {genres_str}")
    print(f"  Decade:       {decade}")
    print(f"  Release:      {release_date}")
    print(f"  Chords:       {chords_raw[:80]}...")
    print(f"\n{'='*57}")
    print(f"LOOP CHORDS (whole track)")
    print(f"{'='*57}")
    for i, (raw, root, intervals, _) in enumerate(loop_chords):
        print(f"  Chord {i+1}: {raw}")
    print(f"  Breakdown: {loop_chords[0][0]} → {loop_chords[1][0]}")
    print(f"\n{'='*57}")
    print(f"REMIX PARAMETERS")
    print(f"{'='*57}")
    print(f"  Key:          {key_name}")
    print(f"  BPM:          {bpm}")
    print(f"  Total bars:   {total_bars} (~6 min)")
    print(f"  Inversion:    {inv_names[inversion]}")
    print(f"  Filename:     {filename}")
    print(f"\n  Channel map:")
    print(f"    Track 1 — Lead Arp   (C2-G2, interval steps) → device ch 1")
    print(f"    Track 2 — Bass       (DFA pump, root/4th/5th) → device ch 2")
    print(f"    Track 3 — Chords     (stabs + pads)           → device ch 3")
    print(f"    Track 4 — Drums      (DFA four-on-floor)       → device ch 10")
    print(f"\n  Sections:")
    for name, start, end in SECTIONS:
        print(f"    {name:<12} {int(start*total_bars):>3}–{int(end*total_bars):>3} bars")

    mid = MidiFile(type=1, ticks_per_beat=TICKS_PER_BEAT)
    mid.tracks.append(build_lead_track(total_bars, bpm, lead_inst,
                                       loop_chords, breakdown_loop))
    mid.tracks.append(build_bass_track(total_bars, bpm, bass_inst,
                                       loop_chords, breakdown_loop))
    mid.tracks.append(build_chord_track(total_bars, bpm, chord_inst,
                                        loop_chords, breakdown_loop, inversion))
    mid.tracks.append(build_drum_track(total_bars, bpm))

    mid.save(out_path)

    print(f"\n{'='*57}")
    print(f"SAVED: {out_path}")
    print(f"{'='*57}")

if __name__ == '__main__':
    main()
