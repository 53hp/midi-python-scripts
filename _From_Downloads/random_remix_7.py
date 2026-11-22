"""
Chordominicon V2 — DFA Style Random Remix Generator

Track/Channel layout:
  Track 1 — Lead/Stab  — MIDI Channel 1  (device ch 1)  C2-G2, staggered stabs
  Track 2 — Bass       — MIDI Channel 2  (device ch 2)  DFA driving bass
  Track 3 — Chords     — MIDI Channel 3  (device ch 3)  DFA stab chords, octave 3
  Track 4 — Drums      — MIDI Channel 10 (device ch 10) DFA four-on-floor

DFA Style Rules:
  - Four on floor kick, always
  - Snare on 2 and 4, tight
  - 8th note hats, open hat offbeats
  - Clap layered with snare in chorus/peak
  - Ride in peak sections
  - Bass locked to kick, root + octave jumps, eighth note drive in chorus
  - Chord stabs punchy — beat 1 and beat 3, offbeat chop in chorus
  - Pads every 4 bars, sustained
  - Outro fade — notes thin out progressively
  - BPM biased toward 118-125

Fixed section durations (beats per chord):
  verse        = 8
  chorus       = 4
  bridge       = 2
  intro        = 4
  prechorus    = 2
  instrumental = 4
  outro        = 4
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

# ── FIXED SECTION DURATIONS (beats per chord) ─────────────────────────────────
SECTION_DUR = {
    'intro':        4,
    'verse':        8,
    'prechorus':    2,
    'chorus':       4,
    'bridge':       2,
    'instrumental': 4,
    'outro':        4,
}

# ── DRUM NOTES ────────────────────────────────────────────────────────────────
KICK=36; SNARE=38; CLAP=39; CHAT=42; OHAT=46; RIDE=51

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

def chord_notes(chord_str, octave=3):
    parsed = parse_chord(chord_str)
    if not parsed:
        return []
    root, intervals, _ = parsed
    base = 12 * (octave + 1) + root
    return sorted([base + i for i in intervals])

def apply_inversion(notes, inversion):
    if not notes or inversion == 0:
        return notes
    n = len(notes)
    inv = inversion % n
    return notes[inv:] + [note + 12 for note in notes[:inv]]

def transpose_into_range(note, lo, hi):
    while note < lo:
        note += 12
    while note > hi:
        note -= 12
    if lo <= note <= hi:
        return note
    return None

# ── SECTION PARSER ────────────────────────────────────────────────────────────
def parse_sections(chords_str):
    tokens = chords_str.split()
    sections = []
    current_tag = 'verse'
    current_chords = []
    TAG_MAP = {
        'intro':'intro','verse':'verse','pre-chorus':'prechorus',
        'chorus':'chorus','bridge':'bridge','instrumental':'instrumental','outro':'outro'
    }
    for token in tokens:
        if token.startswith('<') and token.endswith('>'):
            if current_chords:
                sections.append((current_tag, current_chords))
                current_chords = []
            tag_raw = re.sub(r'_\d+','',token.strip('<>')).lower()
            current_tag = TAG_MAP.get(tag_raw, tag_raw)
        else:
            parsed = parse_chord(token)
            if parsed:
                current_chords.append((token, parsed))
    if current_chords:
        sections.append((current_tag, current_chords))
    if len(sections) == 1:
        chords = sections[0][1]
        half = max(1, len(chords)//2)
        sections = [
            ('intro',  chords[:half]),
            ('verse',  chords),
            ('chorus', chords[half:] + chords[:half]),
            ('bridge', chords[:half]),
            ('outro',  chords[:half]),
        ]
    return sections

# ── BPM — biased toward DFA sweet spot 118-125 ────────────────────────────────
BPM_VOTES = {
    'soul':90,'gospel':90,'ballad':90,
    'classic rock':100,'funk':100,'disco':100,'r&b':100,'country':100,
    'art rock':108,'ambient':108,'folk':108,'dream pop':108,'downtempo':108,
    'alternative rock':118,'indie':118,'oxford indie':118,'permanent wave':118,
    'dance-punk':118,'disco-punk':118,
    'post-punk':125,'new wave':125,'synth-pop':125,
    'electronic':128,'dance':128,'techno':128,
    'punk':128,'noise rock':125,'hardcore':125,
}
ALLOWED_BPMS = [90,100,108,118,125,128]

def select_bpm(genres_str, decade):
    votes = []
    g = genres_str.lower() if genres_str else ''
    for tag, bpm in BPM_VOTES.items():
        if tag in g:
            votes.append(bpm)
    if not votes:
        try:
            d = int(float(decade))
            votes = [118] if d <= 1990 else [125]
        except:
            votes = [118]
    # DFA bias — pull toward 118-125 unless strongly pushed elsewhere
    votes += [118, 118]
    chosen = max(set(votes), key=votes.count)
    return min(ALLOWED_BPMS, key=lambda x: abs(x-chosen))

# ── KEY ───────────────────────────────────────────────────────────────────────
def infer_key(sections):
    root_counts = {}
    minor_count = 0
    total = 0
    for _, chords in sections:
        for raw, (root, intervals, _) in chords:
            root_counts[root] = root_counts.get(root,0)+1
            total += 1
            if 3 in intervals:
                minor_count += 1
    if not root_counts:
        return 'C', False
    tonic = max(root_counts, key=root_counts.get)
    is_minor = minor_count > total*0.4
    NAMES = ['C','Cs','D','Eb','E','F','Fs','G','Ab','A','Bb','B']
    return NAMES[tonic%12]+('m' if is_minor else ''), is_minor

# ── GENRE PROFILE ─────────────────────────────────────────────────────────────
def build_profile(genres_str, decade, bpm):
    g = genres_str.lower() if genres_str else ''
    try:
        d = int(float(decade))
    except:
        d = 0

    p = {}

    # Section velocities
    p['vel'] = {
        'intro':60, 'verse':80, 'prechorus':88,
        'chorus':100, 'bridge':90, 'instrumental':98, 'outro':65
    }

    # Velocity humanization
    if d <= 1975:
        p['vel_range'] = 12
    elif any(x in g for x in ['electronic','techno','synth-pop']):
        p['vel_range'] = 4
    else:
        p['vel_range'] = 8

    # Rest probability — DFA almost never rests
    p['rest_prob'] = 0.03

    # Stagger range for lead
    p['stagger_range'] = (0.35, 0.60)

    # Outro fade start (fraction through outro section)
    p['outro_fade_start'] = 0.5

    return p

# ── VELOCITY HUMANIZE ─────────────────────────────────────────────────────────
def hvel(base, vel_range):
    return max(1, min(127, base + random.randint(-vel_range, vel_range)))

# ── INSTRUMENTS — DFA palette ─────────────────────────────────────────────────
def select_instruments(genres_str):
    g = genres_str.lower() if genres_str else ''
    # lead, bass, chord
    if any(x in g for x in ['punk','alternative','post-punk']):
        return 4, 33, 4      # el piano lead, fingered bass, el piano stabs
    elif any(x in g for x in ['electronic','new wave','permanent wave','synth-pop']):
        return 2, 38, 2      # el piano, synth bass, el piano
    elif any(x in g for x in ['art rock','oxford indie']):
        return 4, 33, 0      # el piano, fingered bass, grand piano stabs
    elif any(x in g for x in ['soul','r&b','funk']):
        return 4, 35, 4
    elif any(x in g for x in ['folk','country']):
        return 24, 32, 25
    else:
        return 4, 33, 4      # default DFA — el piano all round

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

# ── TRACK 1 — LEAD/STAB (CH 0 = device ch 1) ─────────────────────────────────
# Bottom 2 chord notes, transposed into C2-G2
# DFA stab feel — short, punchy, staggered entry
def build_lead_track(sections, bpm, lead_inst, profile, inversion,
                     total_chords, outro_start_chord):
    t = MidiTrack()
    t.append(MetaMessage('set_tempo', tempo=bpm2tempo(bpm), time=0))
    t.append(MetaMessage('track_name', name='Lead', time=0))
    t.append(Message('program_change', channel=CH_LEAD, program=lead_inst, time=0))

    stagger_lo, stagger_hi = profile['stagger_range']
    vr  = profile['vel_range']
    chord_num = 0

    for section_name, chords in sections:
        base_vel  = profile['vel'].get(section_name, 75)
        dur_beats = SECTION_DUR.get(section_name, 4)
        slot      = tk(dur_beats)
        # DFA stabs — short, punchy, not sustained
        stab_len  = tk(0.35)
        gap       = slot - stab_len

        for raw, _ in chords:
            chord_num += 1

            # Outro fade
            if section_name == 'outro':
                outro_prog = (chord_num - outro_start_chord) / max(1, total_chords - outro_start_chord)
                if outro_prog > profile['outro_fade_start']:
                    fade_prob = (outro_prog - profile['outro_fade_start']) / (1 - profile['outro_fade_start'])
                    if random.random() < fade_prob:
                        t.append(non(CH_LEAD, 60, 0, slot))
                        continue

            raw_notes = chord_notes(raw, octave=2)[:2]
            notes = []
            for n in raw_notes:
                tn = transpose_into_range(n, LEAD_LO, LEAD_HI)
                if tn is not None and tn not in notes:
                    notes.append(tn)
            notes = sorted(notes)

            if not notes:
                t.append(non(CH_LEAD, 60, 0, slot))
                continue

            stagger_frac = random.uniform(stagger_lo, stagger_hi)
            half = int(stab_len * stagger_frac)
            v1 = hvel(base_vel, vr)
            v2 = hvel(base_vel + 5, vr)

            if len(notes) == 1:
                # Single stab on beat 1
                t.append(non(CH_LEAD, notes[0], v1))
                t.append(nof(CH_LEAD, notes[0], stab_len))
                # Second stab on beat 3 for DFA feel
                if dur_beats >= 4:
                    beat3 = tk(dur_beats * 0.5) - stab_len
                    t.append(non(CH_LEAD, notes[0], 0, beat3))
                    t.append(non(CH_LEAD, notes[0], hvel(base_vel-5, vr)))
                    t.append(nof(CH_LEAD, notes[0], stab_len))
                    remaining = slot - tk(dur_beats * 0.5)
                    t.append(non(CH_LEAD, notes[0], 0, remaining))
                else:
                    t.append(non(CH_LEAD, notes[0], 0, gap))
            else:
                low  = notes[0]
                high = notes[1]
                # Beat 1 stab — low fires, high staggered in
                t.append(non(CH_LEAD, low,  v1))
                t.append(non(CH_LEAD, high, v2, half))
                t.append(nof(CH_LEAD, low,  half))
                t.append(nof(CH_LEAD, high, 0))
                remaining_after_stab = slot - stab_len

                # Beat 3 stab on longer sections
                if dur_beats >= 4:
                    beat3_gap = tk(dur_beats * 0.5) - stab_len
                    t.append(non(CH_LEAD, low, 0, beat3_gap))
                    t.append(non(CH_LEAD, low,  hvel(base_vel-5, vr)))
                    t.append(non(CH_LEAD, high, hvel(base_vel, vr), half))
                    t.append(nof(CH_LEAD, low,  half))
                    t.append(nof(CH_LEAD, high, 0))
                    final_gap = slot - tk(dur_beats * 0.5)
                    t.append(non(CH_LEAD, low, 0, final_gap))
                else:
                    t.append(non(CH_LEAD, low, 0, remaining_after_stab))
    return t

# ── TRACK 2 — BASS (CH 1 = device ch 2) — DFA STYLE ──────────────────────────
# Locked to kick, root + octave jumps, eighth drive in chorus
# Root on every beat, octave up on beat 3, walk to next chord on beat 4
def build_bass_track(sections, bpm, bass_inst, profile,
                     total_chords, outro_start_chord):
    t = MidiTrack()
    t.append(MetaMessage('track_name', name='Bass', time=0))
    t.append(Message('program_change', channel=CH_BASS, program=bass_inst, time=0))

    vr       = profile['vel_range']
    chord_num = 0

    for section_name, chords in sections:
        base_vel  = profile['vel'].get(section_name, 85)
        dur_beats = SECTION_DUR.get(section_name, 4)
        roots     = [24 + root for _, (root, _, _) in chords]

        for idx, (raw, (root, intervals, is_power)) in enumerate(chords):
            chord_num += 1
            bn        = 24 + root       # octave 2
            bn_up     = bn + 12         # octave 3 — the jump
            fifth     = bn + 7
            next_root = roots[idx+1] if idx+1 < len(roots) else bn
            walk      = next_root if abs(next_root - bn) <= 7 else bn + (2 if next_root > bn else -2)

            # Outro fade
            if section_name == 'outro':
                outro_prog = (chord_num - outro_start_chord) / max(1, total_chords - outro_start_chord)
                if outro_prog > profile['outro_fade_start']:
                    fade_prob = (outro_prog - profile['outro_fade_start']) / (1 - profile['outro_fade_start'])
                    if random.random() < fade_prob * 0.7:
                        t.append(non(CH_BASS, bn, 0, tk(dur_beats)))
                        continue

            v  = lambda o=0: hvel(base_vel+o, vr)

            if section_name in ('chorus', 'instrumental'):
                # DFA chorus bass — driving 8th notes, locked tight
                # Beat 1: root, Beat 1.5: root, Beat 2: fifth,
                # Beat 2.5: root, Beat 3: octave up, Beat 3.5: root,
                # Beat 4: root, Beat 4.5: walk
                pattern = [
                    (bn,    tk(0.5), v(10)),
                    (bn,    tk(0.5), v()),
                    (fifth, tk(0.5), v(-5)),
                    (bn,    tk(0.5), v()),
                    (bn_up, tk(0.5), v(8)),
                    (bn,    tk(0.5), v()),
                    (bn,    tk(0.5), v(5)),
                    (walk,  tk(0.5), v(-10)),
                ]
                # Extend for longer sections
                beats_left = dur_beats
                step_beats = 0.5
                steps = int(dur_beats / step_beats)
                pat_len = len(pattern)
                for i in range(steps):
                    note, dur, vel = pattern[i % pat_len]
                    t.append(non(CH_BASS, note, vel))
                    t.append(nof(CH_BASS, note, dur))

            elif section_name == 'bridge':
                # Bridge — quarter notes, root only, tight
                for beat in range(max(1, dur_beats // 2)):
                    t.append(non(CH_BASS, bn, v(5)))
                    t.append(nof(CH_BASS, bn, tk(0.5)))
                    t.append(non(CH_BASS, bn, 0, tk(0.5)))
                    t.append(nof(CH_BASS, bn, tk(0)))

            elif section_name == 'intro':
                # Intro — sparse, just beat 1 and 3
                t.append(non(CH_BASS, bn, v()))
                t.append(nof(CH_BASS, bn, tk(1.5)))
                t.append(non(CH_BASS, bn, 0, tk(0.5)))
                t.append(non(CH_BASS, bn, v(-10)))
                t.append(nof(CH_BASS, bn, tk(1.5)))
                t.append(non(CH_BASS, bn, 0, tk(0.5)))

            else:
                # Verse/prechorus — quarter note DFA pump
                # Beat 1: root, Beat 2: root, Beat 3: octave up, Beat 4: walk
                beats = int(dur_beats)
                for beat in range(beats):
                    if beat == 0:
                        note = bn;    vel = v(10)
                    elif beat == beats - 2:
                        note = bn_up; vel = v(5)
                    elif beat == beats - 1:
                        note = walk;  vel = v(-8)
                    else:
                        note = bn;    vel = v()
                    t.append(non(CH_BASS, note, vel))
                    t.append(nof(CH_BASS, note, tk(1)))
    return t

# ── TRACK 3 — CHORDS (CH 2 = device ch 3) — DFA STABS ───────────────────────
# Short punchy stabs — beat 1 and beat 3
# Offbeat chop on the and-of-2 in chorus
# Pads every 4 bars sustained underneath
def build_chord_track(sections, bpm, chord_inst, profile, inversion,
                      total_chords, outro_start_chord):
    t = MidiTrack()
    t.append(MetaMessage('track_name', name='Chords', time=0))
    t.append(Message('program_change', channel=CH_CHORDS, program=chord_inst, time=0))

    vr        = profile['vel_range']
    chord_num = 0
    bar_count = 0

    for section_name, chords in sections:
        base_vel  = profile['vel'].get(section_name, 70)
        dur_beats = SECTION_DUR.get(section_name, 4)

        for raw, _ in chords:
            chord_num += 1
            bar_count += 1

            # Outro fade
            if section_name == 'outro':
                outro_prog = (chord_num - outro_start_chord) / max(1, total_chords - outro_start_chord)
                if outro_prog > profile['outro_fade_start']:
                    fade_prob = (outro_prog - profile['outro_fade_start']) / (1 - profile['outro_fade_start'])
                    if random.random() < fade_prob:
                        t.append(non(CH_CHORDS, 60, 0, tk(dur_beats)))
                        continue

            base_notes = chord_notes(raw, octave=3)
            if not base_notes:
                t.append(non(CH_CHORDS, 60, 0, tk(dur_beats)))
                continue

            notes = apply_inversion(base_notes, inversion)
            slot  = tk(dur_beats)

            # ── PAD layer every 4 bars — long sustained chord underneath ──────
            if bar_count % 4 == 1 and section_name != 'bridge':
                pad_notes = chord_notes(raw, octave=3)
                pad_dur   = tk(min(dur_beats * 4, 16))  # sustain up to 16 beats
                pad_vel   = hvel(base_vel - 18, vr)
                for n in pad_notes:
                    t.append(non(CH_CHORDS, n, pad_vel))
                for i, n in enumerate(pad_notes):
                    t.append(nof(CH_CHORDS, n, pad_dur if i==0 else 0))
                # Silence pad before stabs fire — stabs written on top via timing
                # Actually pad and stabs coexist — pad just decays naturally

            # ── STAB PATTERN ─────────────────────────────────────────────────
            stab_len = tk(0.3)
            v = hvel(base_vel, vr)

            if section_name in ('chorus', 'instrumental'):
                # DFA chorus — beat 1, and-of-2 offbeat chop, beat 3
                # Beat 1
                for n in notes:
                    t.append(non(CH_CHORDS, n, v))
                for i, n in enumerate(notes):
                    t.append(nof(CH_CHORDS, n, stab_len if i==0 else 0))

                # And of 2 — the DFA offbeat chop
                gap_to_andof2 = tk(1.5) - stab_len
                t.append(non(CH_CHORDS, notes[0], 0, gap_to_andof2))
                chop_v = hvel(base_vel - 8, vr)
                for n in notes[:2]:  # just 2 notes for the chop
                    t.append(non(CH_CHORDS, n, chop_v))
                for i, n in enumerate(notes[:2]):
                    t.append(nof(CH_CHORDS, n, stab_len if i==0 else 0))

                # Beat 3
                gap_to_beat3 = tk(dur_beats * 0.5) - tk(1.5) - stab_len
                t.append(non(CH_CHORDS, notes[0], 0, gap_to_beat3))
                v3 = hvel(base_vel - 3, vr)
                for n in notes:
                    t.append(non(CH_CHORDS, n, v3))
                for i, n in enumerate(notes):
                    t.append(nof(CH_CHORDS, n, stab_len if i==0 else 0))

                # Fill to end of bar
                remaining = slot - tk(dur_beats * 0.5) - stab_len
                if remaining > 0:
                    t.append(non(CH_CHORDS, notes[0], 0, remaining))

            elif section_name == 'bridge':
                # Bridge — single tight stab, beat 1 only
                for n in notes[:2]:
                    t.append(non(CH_CHORDS, n, hvel(base_vel+5, vr)))
                for i, n in enumerate(notes[:2]):
                    t.append(nof(CH_CHORDS, n, stab_len if i==0 else 0))
                remaining = slot - stab_len
                t.append(non(CH_CHORDS, notes[0], 0, remaining))

            elif section_name == 'intro':
                # Intro — sparse, beat 1 only, quieter
                intro_v = hvel(base_vel - 15, vr)
                for n in notes:
                    t.append(non(CH_CHORDS, n, intro_v))
                for i, n in enumerate(notes):
                    t.append(nof(CH_CHORDS, n, stab_len if i==0 else 0))
                remaining = slot - stab_len
                t.append(non(CH_CHORDS, notes[0], 0, remaining))

            else:
                # Verse/prechorus — beat 1 and beat 3 stabs
                for n in notes:
                    t.append(non(CH_CHORDS, n, v))
                for i, n in enumerate(notes):
                    t.append(nof(CH_CHORDS, n, stab_len if i==0 else 0))

                gap_to_beat3 = tk(dur_beats * 0.5) - stab_len
                t.append(non(CH_CHORDS, notes[0], 0, gap_to_beat3))
                v2 = hvel(base_vel - 5, vr)
                for n in notes:
                    t.append(non(CH_CHORDS, n, v2))
                for i, n in enumerate(notes):
                    t.append(nof(CH_CHORDS, n, stab_len if i==0 else 0))

                remaining = slot - tk(dur_beats * 0.5) - stab_len
                if remaining > 0:
                    t.append(non(CH_CHORDS, notes[0], 0, remaining))
    return t

# ── TRACK 4 — DRUMS (CH 9 = device ch 10) — DFA STYLE ────────────────────────
# Four on floor always, snare 2&4, 8th hats, open offbeats, clap in chorus
def build_drum_track(sections, bpm, profile):
    t = MidiTrack()
    t.append(MetaMessage('track_name', name='Drums', time=0))

    vr      = profile['vel_range']
    bar_num = 0

    def write_bar(hits, dur_beats=4):
        bar_len = tk(dur_beats)
        seen    = set()
        events  = []
        for note, offset, dur, vel in hits:
            key = (note, offset)
            if key not in seen:
                seen.add(key)
                events.append((offset, 'on',  note, dur, vel))
                events.append((min(offset+dur, bar_len), 'off', note, 0, 0))
        events.sort(key=lambda x: (x[0], 0 if x[1]=='on' else 1))
        prev = 0
        for tick, etype, note, _, vel in events:
            delta = tick - prev
            if etype=='on': t.append(non(CH_DRUMS, note, vel, delta))
            else:           t.append(nof(CH_DRUMS, note, delta))
            prev = tick
        remaining = bar_len - prev
        if remaining > 0:
            t.append(Message('note_on',channel=CH_DRUMS,note=KICK,velocity=0,time=remaining))

    for section_name, chords in sections:
        dur_beats    = SECTION_DUR.get(section_name, 4)
        bars_per_chord = max(1, dur_beats // 4)

        for _ in chords:
            for b in range(bars_per_chord):
                bar_num += 1
                h = []
                beat=tk(1); eighth=tk(0.5); sixteenth=tk(0.25)

                # ── KICK — four on floor always ───────────────────────────────
                for beat_n in range(4):
                    kvel = hvel(105 if beat_n == 0 else 98, vr)
                    h.append((KICK, beat_n*beat, eighth, kvel))

                # ── SNARE — 2 and 4, tight ────────────────────────────────────
                if section_name != 'intro' or bar_num > 2:
                    svel = hvel(95, vr)
                    h.append((SNARE, beat,   eighth, svel))
                    h.append((SNARE, 3*beat, eighth, svel))

                # ── CLAP — layered with snare in chorus/instrumental ──────────
                if section_name in ('chorus','instrumental'):
                    cvel = hvel(88, vr)
                    h.append((CLAP, beat,   eighth, cvel))
                    h.append((CLAP, 3*beat, eighth, cvel))

                # ── HATS — 8th notes, steady ─────────────────────────────────
                if section_name != 'intro' or bar_num > 1:
                    for i in range(8):
                        hvel_ = hvel(78 if i % 2 == 0 else 68, vr)
                        h.append((CHAT, i*eighth, sixteenth*2, hvel_))

                # ── OPEN HAT — offbeats, varies by bar ───────────────────────
                if section_name not in ('intro','bridge'):
                    # Alternate open hat positions per bar for variation
                    if bar_num % 2 == 0:
                        ohat_beats = [tk(1.75), tk(3.75)]
                    else:
                        ohat_beats = [tk(0.75), tk(2.75)]
                    for ob in ohat_beats:
                        h.append((OHAT, ob, eighth, hvel(72, vr)))

                # ── RIDE — peak sections ──────────────────────────────────────
                if section_name in ('chorus','instrumental') and bar_num % 4 == 0:
                    h.append((RIDE, 0, tk(4), hvel(65, vr)))

                # ── BRIDGE — sparse, no hats, just kick and snare ─────────────
                if section_name == 'bridge':
                    h = [(n,o,d,v) for n,o,d,v in h if n in (KICK,SNARE)]

                write_bar(h, dur_beats=4)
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

    sections                         = parse_sections(chords_raw)
    key_name, _                      = infer_key(sections)
    bpm                              = select_bpm(genres_str, decade)
    lead_inst, bass_inst, chord_inst = select_instruments(genres_str)
    profile                          = build_profile(genres_str, decade, bpm)
    inversion                        = random.choices([0,1,2,3], weights=[40,25,20,15])[0]
    inv_names                        = {0:'root position',1:'1st inversion',
                                        2:'2nd inversion',3:'3rd inversion'}
    filename                         = build_filename(genres_str, key_name, bpm)
    out_path                         = os.path.join(OUTPUT_DIR, filename)

    # Count total chords and find outro start
    total_chords      = sum(len(c) for _, c in sections)
    outro_start_chord = 0
    count = 0
    for sname, chords in sections:
        if sname == 'outro':
            outro_start_chord = count
            break
        count += len(chords)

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
    print(f"REMIX PARAMETERS")
    print(f"{'='*57}")
    print(f"  Key:          {key_name}")
    print(f"  BPM:          {bpm}")
    print(f"  Sections:     {[s[0] for s in sections]}")
    print(f"  Inversion:    {inv_names[inversion]} (whole song)")
    print(f"  Vel range:    ±{profile['vel_range']}")
    print(f"  Total chords: {total_chords}")
    print(f"  Filename:     {filename}")
    print(f"\n  Channel map:")
    print(f"    Track 1 — Lead/Stab  (C2-G2, DFA stabs)    → device ch 1")
    print(f"    Track 2 — Bass       (DFA pump, oct 2)      → device ch 2")
    print(f"    Track 3 — Chords     (DFA stabs + pads)     → device ch 3")
    print(f"    Track 4 — Drums      (DFA four-on-floor)    → device ch 10")

    mid = MidiFile(type=1, ticks_per_beat=TICKS_PER_BEAT)
    mid.tracks.append(build_lead_track(sections,  bpm, lead_inst,  profile,
                                       inversion, total_chords, outro_start_chord))
    mid.tracks.append(build_bass_track(sections,  bpm, bass_inst,  profile,
                                       total_chords, outro_start_chord))
    mid.tracks.append(build_chord_track(sections, bpm, chord_inst, profile,
                                        inversion, total_chords, outro_start_chord))
    mid.tracks.append(build_drum_track(sections,  bpm, profile))

    mid.save(out_path)

    print(f"\n{'='*57}")
    print(f"SAVED: {out_path}")
    print(f"Total bars: {total_chords}")
    print(f"{'='*57}")

if __name__ == '__main__':
    main()
