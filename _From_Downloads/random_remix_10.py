"""
Chordominicon V2 — DFA Loop Generator
Inspired by Cut Copy / LCD Soundsystem / The Rapture

Structure:
  - First 4 unique chords from CSV record, looped the whole track
  - Breakdown drops to first 2 chords only
  - Arp steps through chord tone intervals, density shifts per section
  - Bass walks root/fourth/fifth locked to kick
  - Chords come in immediately with bass from bar 1
  - DFA four-on-floor drums, section-aware layering
  - No CC automation
  - Outro fade

Track/Channel layout:
  Track 1 — Lead Arp   — MIDI Channel 1  (device ch 1)
  Track 2 — Bass       — MIDI Channel 2  (device ch 2)
  Track 3 — Chords     — MIDI Channel 3  (device ch 3)
  Track 4 — Drums      — MIDI Channel 10 (device ch 10)

Sections (positional):
  intro      0.00 - 0.12   bass + chords + kick, no lead
  build      0.12 - 0.22   lead enters sparse
  groove     0.22 - 0.42   full, lead quarter notes
  breakdown  0.42 - 0.52   2 chords, bass + kick stripped
  build2     0.52 - 0.62   rebuild, lead quarter notes
  peak       0.62 - 0.82   lead 8th notes, clap + ride
  outro      0.82 - 1.00   gradual fade

All tracks use per-bar delta timing — no absolute tick math.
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

# ── SECTIONS ─────────────────────────────────────────────────────────────────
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

# ── HELPERS ───────────────────────────────────────────────────────────────────
def tk(beats): return int(beats * TICKS_PER_BEAT)
def non(ch,n,v,t=0): return Message('note_on', channel=ch,note=n,velocity=v,time=t)
def nof(ch,n,t=0):   return Message('note_off',channel=ch,note=n,velocity=0,time=t)
def hvel(base, r=8): return max(1, min(127, base + random.randint(-r, r)))

BAR = tk(4)   # ticks in one bar — constant throughout

def write_bar_events(track, channel, raw_events, bar_ticks=None):
    """
    Write a list of (offset_from_bar_start, 'on'/'off', note, vel) events
    as proper delta-time MIDI messages, then pad to bar_ticks.
    All offsets are relative to bar start (0-based). Safe, no absolute math.
    """
    if bar_ticks is None:
        bar_ticks = BAR
    raw_events.sort(key=lambda x: (x[0], 0 if x[1]=='on' else 1))
    cursor = 0
    for offset, etype, note, vel in raw_events:
        delta = max(0, offset - cursor)
        if etype == 'on':
            track.append(non(channel, note, vel, delta))
        else:
            track.append(nof(channel, note, delta))
        cursor = offset
    remaining = bar_ticks - cursor
    if remaining > 0:
        track.append(Message('note_on', channel=channel,
                             note=0, velocity=0, time=remaining))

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

def chord_notes_from(root, intervals, octave=3):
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

def apply_inversion(notes, inversion):
    if not notes or inversion == 0:
        return notes
    inv = inversion % len(notes)
    return notes[inv:] + [n+12 for n in notes[:inv]]

# ── EXTRACT FIRST 4 UNIQUE CHORDS ────────────────────────────────────────────
def extract_loop_chords(chords_str):
    tokens     = chords_str.split()
    seen_roots = []
    loop       = []
    for token in tokens:
        if token.startswith('<') and token.endswith('>'):
            continue
        parsed = parse_chord(token)
        if parsed is None:
            continue
        root, intervals, is_power = parsed
        if root not in seen_roots:
            seen_roots.append(root)
            loop.append((token, root, intervals, is_power))
        if len(loop) == 4:
            break
    if len(loop) == 0:
        loop = [('C', 0, [0,4,7], False)]
    while len(loop) < 2:
        loop.append(loop[0])
    return loop

# ── BPM ───────────────────────────────────────────────────────────────────────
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
    votes += [118, 118]
    chosen = max(set(votes), key=votes.count)
    return min(ALLOWED_BPMS, key=lambda x: abs(x-chosen))

# ── KEY ───────────────────────────────────────────────────────────────────────
def infer_key(loop_chords):
    _, root, intervals, _ = loop_chords[0]
    is_minor = 3 in intervals
    NAMES = ['C','Cs','D','Eb','E','F','Fs','G','Ab','A','Bb','B']
    return NAMES[root%12]+('m' if is_minor else ''), is_minor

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

# ── TRACK 1 — LEAD ARP ────────────────────────────────────────────────────────
def build_lead_track(total_bars, bpm, lead_inst, loop_chords, breakdown_loop):
    t = MidiTrack()
    t.append(MetaMessage('set_tempo', tempo=bpm2tempo(bpm), time=0))
    t.append(MetaMessage('track_name', name='Lead', time=0))
    t.append(Message('program_change', channel=CH_LEAD, program=lead_inst, time=0))

    n_full  = len(loop_chords)
    n_break = len(breakdown_loop)

    for bar in range(total_bars):
        position   = bar / total_bars
        section    = get_section(position)
        outro_prog = max(0.0, (position - 0.82) / 0.18)

        if section == 'breakdown':
            _, root, intervals, _ = breakdown_loop[bar % n_break]
        else:
            _, root, intervals, _ = loop_chords[bar % n_full]

        # Arc up through intervals then back down
        notes_up      = list(intervals)
        notes_down    = list(reversed(intervals[:-1]))
        arp_intervals = notes_up + notes_down

        base      = 12 * 3 + root
        arp_notes = []
        for iv in arp_intervals:
            n = transpose_into_range(base + iv, LEAD_LO, LEAD_HI)
            if n is not None:
                arp_notes.append(n)

        # No lead in intro — silent bar
        if section == 'intro' or not arp_notes:
            t.append(Message('note_on', channel=CH_LEAD,
                             note=0, velocity=0, time=BAR))
            continue

        # Outro random dropout
        if section == 'outro' and random.random() < outro_prog * 0.8:
            t.append(Message('note_on', channel=CH_LEAD,
                             note=0, velocity=0, time=BAR))
            continue

        # Density per section
        if section == 'build':
            step_beats = 2.0; vel_base = 70
        elif section == 'groove':
            step_beats = 1.0; vel_base = 82
        elif section == 'breakdown':
            step_beats = 2.0; vel_base = 62
        elif section == 'build2':
            build_prog = min(1.0, (position - 0.52) / 0.10)
            step_beats = 1.0; vel_base = int(72 + build_prog * 15)
        elif section == 'peak':
            step_beats = 0.5; vel_base = 95
        else:  # outro
            step_beats = 1.0
            vel_base   = max(1, int(80 * (1.0 - outro_prog)))

        step_ticks    = tk(step_beats)
        note_ticks    = int(step_ticks * 0.8)
        steps_per_bar = int(round(4.0 / step_beats))
        arp_len       = len(arp_notes)

        raw = []
        for step in range(steps_per_bar):
            note   = arp_notes[(bar * steps_per_bar + step) % arp_len]
            offset = step * step_ticks
            vel    = hvel(vel_base, 8)
            raw.append((offset,              'on',  note, vel))
            raw.append((offset + note_ticks, 'off', note, 0))

        # Pad bar to BAR ticks
        bar_used = steps_per_bar * step_ticks
        if bar_used < BAR:
            raw.append((bar_used, 'on', 0, 0))   # silent padding event

        write_bar_events(t, CH_LEAD, raw)

    return t

# ── TRACK 2 — BASS ────────────────────────────────────────────────────────────
def build_bass_track(total_bars, bpm, bass_inst, loop_chords, breakdown_loop):
    t = MidiTrack()
    t.append(MetaMessage('track_name', name='Bass', time=0))
    t.append(Message('program_change', channel=CH_BASS, program=bass_inst, time=0))

    n_full  = len(loop_chords)
    n_break = len(breakdown_loop)

    for bar in range(total_bars):
        position   = bar / total_bars
        section    = get_section(position)
        outro_prog = max(0.0, (position - 0.82) / 0.18)

        if section == 'breakdown':
            _, root, intervals, is_power = breakdown_loop[bar % n_break]
            next_root = 24 + breakdown_loop[(bar+1) % n_break][1]
        else:
            _, root, intervals, is_power = loop_chords[bar % n_full]
            next_root = 24 + loop_chords[(bar+1) % n_full][1]

        bn     = 24 + root
        fifth  = bn + 7
        fourth = bn + 5
        walk   = next_root if abs(next_root - bn) <= 5 else (bn+2 if next_root > bn else bn-2)

        def bv(offset=0):
            base = 95 if section=='peak' else (85 if section in ('groove','build2') else 78)
            v    = hvel(base + offset, 7)
            if section == 'outro':
                v = int(v * max(0.1, 1.0 - outro_prog))
            return max(1, v)

        # Outro random bar dropout
        if section == 'outro' and random.random() < outro_prog * 0.7:
            t.append(Message('note_on', channel=CH_BASS,
                             note=0, velocity=0, time=BAR))
            continue

        raw = []

        if section == 'intro':
            # Beat 1 and 3, quiet — starts from bar 1
            for beat in [0, 2]:
                on_t  = tk(beat)
                off_t = on_t + tk(0.8)
                raw  += [(on_t,'on',bn,bv(-15)),(off_t,'off',bn,0)]

        elif section == 'breakdown':
            # Quarter notes, root only
            for beat in range(4):
                on_t  = tk(beat)
                off_t = on_t + tk(0.45)
                raw  += [(on_t,'on',bn,bv(-10)),(off_t,'off',bn,0)]

        elif section == 'peak':
            # 8th notes — root/fourth/fifth/walk
            pattern = [bn, bn, fourth, bn, fifth, bn, bn, walk]
            for i, note in enumerate(pattern):
                on_t  = tk(i * 0.5)
                off_t = on_t + tk(0.4)
                vel   = bv(8 if i==0 else (0 if i%2==0 else -8))
                raw  += [(on_t,'on',note,vel),(off_t,'off',note,0)]

        else:
            # Quarter note DFA pump — root, root, fifth, walk
            pattern = [bn, bn, fifth, walk]
            for beat in range(4):
                note  = pattern[beat]
                on_t  = tk(beat)
                off_t = on_t + tk(0.45)
                vel   = bv(8 if beat==0 else (-5 if beat==3 else 0))
                raw  += [(on_t,'on',note,vel),(off_t,'off',note,0)]

        write_bar_events(t, CH_BASS, raw)

    return t

# ── TRACK 3 — CHORDS ──────────────────────────────────────────────────────────
def build_chord_track(total_bars, bpm, chord_inst, loop_chords,
                      breakdown_loop, inversion):
    t = MidiTrack()
    t.append(MetaMessage('track_name', name='Chords', time=0))
    t.append(Message('program_change', channel=CH_CHORDS, program=chord_inst, time=0))

    n_full  = len(loop_chords)
    n_break = len(breakdown_loop)

    for bar in range(total_bars):
        position   = bar / total_bars
        section    = get_section(position)
        outro_prog = max(0.0, (position - 0.82) / 0.18)

        if section == 'breakdown':
            _, root, intervals, _ = breakdown_loop[bar % n_break]
        else:
            _, root, intervals, _ = loop_chords[bar % n_full]

        base_notes = chord_notes_from(root, intervals, octave=3)
        notes      = apply_inversion(base_notes, inversion)
        stab       = tk(0.28)

        vel_map = {
            'intro':58,'build':70,'groove':82,
            'breakdown':60,'build2':76,'peak':96,'outro':72
        }
        bv = hvel(vel_map.get(section, 75), 7)
        if section == 'outro':
            bv = max(1, int(bv * max(0.05, 1.0 - outro_prog)))
            if random.random() < outro_prog * 0.8:
                t.append(Message('note_on', channel=CH_CHORDS,
                                 note=0, velocity=0, time=BAR))
                continue

        raw = []

        # PAD every 4 bars — long sustain underneath, from bar 1
        if bar % 4 == 0 and section != 'breakdown':
            pad_notes = chord_notes_from(root, intervals, octave=3)
            pad_dur   = min(BAR * 4, tk(16))
            pad_vel   = max(1, bv - 22)
            for n in pad_notes:
                raw.append((0, 'on',  n, pad_vel))
                raw.append((pad_dur, 'off', n, 0))

        if section == 'intro':
            # Chords come in immediately — single stab beat 1, quiet
            for n in notes:
                raw.append((0,     'on',  n, max(1, bv-10)))
                raw.append((stab,  'off', n, 0))

        elif section == 'breakdown':
            # Single quiet stab beat 1 only
            for n in notes[:2]:
                raw.append((0,    'on',  n, bv))
                raw.append((stab, 'off', n, 0))

        elif section == 'peak':
            # Beat 1, and-of-2 chop, beat 3
            for n in notes:
                raw.append((0,    'on',  n, bv))
                raw.append((stab, 'off', n, 0))
            chop = tk(1.5)
            for n in notes[:2]:
                raw.append((chop,        'on',  n, max(1,bv-10)))
                raw.append((chop + stab, 'off', n, 0))
            b3 = tk(2)
            for n in notes:
                raw.append((b3,        'on',  n, max(1,bv-4)))
                raw.append((b3 + stab, 'off', n, 0))

        else:
            # Beat 1 and beat 3
            for n in notes:
                raw.append((0,    'on',  n, bv))
                raw.append((stab, 'off', n, 0))
            b3 = tk(2)
            for n in notes:
                raw.append((b3,        'on',  n, max(1,bv-6)))
                raw.append((b3 + stab, 'off', n, 0))

        write_bar_events(t, CH_CHORDS, raw)

    return t

# ── TRACK 4 — DRUMS ───────────────────────────────────────────────────────────
def build_drum_track(total_bars, bpm):
    t = MidiTrack()
    t.append(MetaMessage('track_name', name='Drums', time=0))

    bar_num = 0

    for bar in range(total_bars):
        bar_num   += 1
        position   = bar / total_bars
        section    = get_section(position)
        outro_prog = max(0.0, (position - 0.82) / 0.18)

        def dv(base, r=7):
            v = hvel(base, r)
            if section == 'outro':
                v = int(v * max(0.1, 1.0 - outro_prog))
                if random.random() < outro_prog * 0.6:
                    return 0
            return max(1, v)

        beat=tk(1); eighth=tk(0.5); sixteenth=tk(0.25)
        raw = []

        # KICK — four on floor, breakdown gets beats 1 and 3 only
        if section == 'breakdown':
            for b in [0, 2]:
                v = dv(100)
                if v: raw += [(tk(b),'on',KICK,v),(tk(b)+eighth,'off',KICK,0)]
        else:
            for b in range(4):
                v = dv(105 if b==0 else 98)
                if v: raw += [(tk(b),'on',KICK,v),(tk(b)+eighth,'off',KICK,0)]

        # SNARE — 2 and 4
        if section != 'intro' or bar_num > 3:
            for b in [1, 3]:
                v = dv(92)
                if v: raw += [(tk(b),'on',SNARE,v),(tk(b)+eighth,'off',SNARE,0)]

        # CLAP — peak only, with snare
        if section == 'peak':
            for b in [1, 3]:
                v = dv(85)
                if v: raw += [(tk(b),'on',CLAP,v),(tk(b)+eighth,'off',CLAP,0)]

        # HATS — 8th notes
        if section not in ('intro','breakdown') or bar_num > 2:
            for i in range(8):
                v = dv(80 if i%2==0 else 68)
                if v: raw += [(tk(i*0.5),'on',CHAT,v),(tk(i*0.5)+sixteenth,'off',CHAT,0)]

        # OPEN HAT — offbeats, alternating position per bar
        if section not in ('intro','breakdown'):
            ohat_pos = [tk(1.75),tk(3.75)] if bar_num%2==0 else [tk(0.75),tk(2.75)]
            for ob in ohat_pos:
                v = dv(72)
                if v: raw += [(ob,'on',OHAT,v),(ob+eighth,'off',OHAT,0)]

        # RIDE — offbeats in groove and peak
        if section in ('peak','groove'):
            for i in range(1, 8, 2):
                v = dv(62)
                if v: raw += [(tk(i*0.5),'on',RIDE,v),(tk(i*0.5)+sixteenth,'off',RIDE,0)]

        # BREAKDOWN — strip to kick and snare only
        if section == 'breakdown':
            raw = [(o,e,n,v) for o,e,n,v in raw if n in (KICK,SNARE)]

        write_bar_events(t, CH_DRUMS, raw)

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

    loop_chords    = extract_loop_chords(chords_raw)
    breakdown_loop = loop_chords[:2]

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
    print(f"  Breakdown:  {loop_chords[0][0]} → {loop_chords[1][0]}")
    print(f"\n{'='*57}")
    print(f"REMIX PARAMETERS")
    print(f"{'='*57}")
    print(f"  Key:          {key_name}")
    print(f"  BPM:          {bpm}")
    print(f"  Total bars:   {total_bars} (~6 min)")
    print(f"  Inversion:    {inv_names[inversion]}")
    print(f"  Filename:     {filename}")
    print(f"\n  Channel map:")
    print(f"    Track 1 — Lead Arp  (C2-G2 interval steps) → device ch 1")
    print(f"    Track 2 — Bass      (DFA pump, oct 2)       → device ch 2")
    print(f"    Track 3 — Chords    (stabs + pads, oct 3)   → device ch 3")
    print(f"    Track 4 — Drums     (DFA four-on-floor)     → device ch 10")
    print(f"\n  Sections:")
    for name, start, end in SECTIONS:
        print(f"    {name:<12} bars {int(start*total_bars):>3}–{int(end*total_bars):>3}")

    mid = MidiFile(type=1, ticks_per_beat=TICKS_PER_BEAT)
    mid.tracks.append(build_lead_track(total_bars,  bpm, lead_inst,
                                       loop_chords, breakdown_loop))
    mid.tracks.append(build_bass_track(total_bars,  bpm, bass_inst,
                                       loop_chords, breakdown_loop))
    mid.tracks.append(build_chord_track(total_bars, bpm, chord_inst,
                                        loop_chords, breakdown_loop, inversion))
    mid.tracks.append(build_drum_track(total_bars,  bpm))

    mid.save(out_path)

    print(f"\n{'='*57}")
    print(f"SAVED: {out_path}")
    print(f"{'='*57}")

if __name__ == '__main__':
    main()
