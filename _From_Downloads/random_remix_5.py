"""
Chordominicon V2 — Random Remix Generator v2

Track/Channel layout:
  Track 1 — Lead/Stab  — MIDI Channel 1  (device ch 1)  C2-G2 range, staggered
  Track 2 — Bass       — MIDI Channel 2  (device ch 2)  octave 2, genre/decade style
  Track 3 — Chords     — MIDI Channel 3  (device ch 3)  octave 3, random inversion
  Track 4 — Drums      — MIDI Channel 10 (device ch 10)

Features v2:
  - Chord duration varies by section (not always 4 beats)
  - Lead transposes into C2-G2 window instead of dropping notes
  - Drum fills every 4 or 8 bars + hat variation between bars
  - Velocity humanization throughout
  - Stagger timing on lead varies per chord
  - Occasional rest bars (drums only) for tension
  - Section dynamics — chorus loud, verse mid, bridge sparse
  - All of the above shift with genre and decade
  - Random inversion committed for whole song
  - Bassline style from genre/decade
  - Random lowercase letter suffix on filename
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
    """Transpose a note into range by shifting octaves."""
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

# ── BPM ───────────────────────────────────────────────────────────────────────
BPM_VOTES = {
    'soul':90,'gospel':90,'ballad':90,
    'classic rock':100,'funk':100,'disco':100,'r&b':100,'country':100,
    'art rock':108,'ambient':108,'folk':108,'dream pop':108,'downtempo':108,
    'alternative rock':118,'indie':118,'oxford indie':118,'permanent wave':118,
    'dance-punk':118,'disco-punk':118,
    'post-punk':125,'new wave':125,'synth-pop':125,
    'electronic':128,'dance':128,'techno':128,
    'punk':138,'noise rock':138,'hardcore':138,
}
ALLOWED_BPMS = [90,100,108,118,125,128,138]

def select_bpm(genres_str, decade):
    votes = []
    g = genres_str.lower() if genres_str else ''
    for tag, bpm in BPM_VOTES.items():
        if tag in g:
            votes.append(bpm)
    if not votes:
        try:
            d = int(float(decade))
            votes = [100] if d<=1970 else [118] if d<=1990 else [125]
        except:
            votes = [118]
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

# ── GENRE/DECADE PROFILE ──────────────────────────────────────────────────────
def build_profile(genres_str, decade, bpm):
    """
    Returns a dict of musical personality settings derived from genre and decade.
    Everything that changes with genre/era lives here.
    """
    g = genres_str.lower() if genres_str else ''
    try:
        d = int(float(decade))
    except:
        d = 0

    p = {}

    # ── Chord duration per section (in beats) ─────────────────────────────────
    # punk/electronic = tight 2-beat chords, ambient/folk = long 8-beat chords
    if any(x in g for x in ['punk','hardcore','noise rock']) or bpm >= 128:
        p['chord_dur'] = {'intro':2,'verse':2,'prechorus':2,'chorus':2,
                          'bridge':4,'instrumental':2,'outro':2}
    elif any(x in g for x in ['ambient','dream pop','folk','downtempo']):
        p['chord_dur'] = {'intro':8,'verse':8,'prechorus':4,'chorus':4,
                          'bridge':8,'instrumental':8,'outro':8}
    elif any(x in g for x in ['soul','r&b','funk','jazz']):
        p['chord_dur'] = {'intro':4,'verse':4,'prechorus':2,'chorus':2,
                          'bridge':4,'instrumental':4,'outro':4}
    else:
        p['chord_dur'] = {'intro':4,'verse':4,'prechorus':2,'chorus':2,
                          'bridge':8,'instrumental':4,'outro':4}

    # ── Section velocity (base, then humanized around this) ───────────────────
    if any(x in g for x in ['punk','hardcore','noise rock']) or bpm >= 128:
        p['vel'] = {'intro':70,'verse':90,'prechorus':95,'chorus':110,
                    'bridge':60,'instrumental':105,'outro':65}
    elif any(x in g for x in ['ambient','dream pop','downtempo']):
        p['vel'] = {'intro':50,'verse':60,'prechorus':65,'chorus':75,
                    'bridge':45,'instrumental':70,'outro':50}
    elif any(x in g for x in ['soul','r&b','funk']):
        p['vel'] = {'intro':65,'verse':80,'prechorus':88,'chorus':100,
                    'bridge':70,'instrumental':95,'outro':60}
    else:
        p['vel'] = {'intro':60,'verse':78,'prechorus':85,'chorus':100,
                    'bridge':60,'instrumental':95,'outro':62}

    # ── Humanize velocity range (±n from base) ────────────────────────────────
    # older decades = more human feel, electronic = tighter
    if d <= 1975:
        p['vel_range'] = 14
    elif any(x in g for x in ['electronic','techno','synth-pop']):
        p['vel_range'] = 4
    else:
        p['vel_range'] = 9

    # ── Fill frequency (every N bars) ─────────────────────────────────────────
    if any(x in g for x in ['punk','hardcore']):
        p['fill_every'] = 4
    elif any(x in g for x in ['funk','soul','r&b','jazz']):
        p['fill_every'] = 4
    elif any(x in g for x in ['ambient','dream pop','folk']):
        p['fill_every'] = 16
    else:
        p['fill_every'] = 8

    # ── Hat variation style ───────────────────────────────────────────────────
    if any(x in g for x in ['funk','soul','r&b']) or d <= 1975:
        p['hat_style'] = 'swing'      # swing 16ths, open hat accents
    elif any(x in g for x in ['electronic','techno','new wave']) or (1978<=d<=1989):
        p['hat_style'] = 'machine'    # tight, occasional skip
    elif any(x in g for x in ['punk','hardcore','noise rock']):
        p['hat_style'] = 'thrash'     # 16ths hard, no variation
    else:
        p['hat_style'] = 'standard'   # 8ths with open hat variation

    # ── Rest bar probability ──────────────────────────────────────────────────
    # ambient/folk = more rests, punk = almost never
    if any(x in g for x in ['ambient','dream pop','folk','downtempo']):
        p['rest_prob'] = 0.12
    elif any(x in g for x in ['punk','hardcore']):
        p['rest_prob'] = 0.01
    elif any(x in g for x in ['jazz','soul','funk']):
        p['rest_prob'] = 0.08
    else:
        p['rest_prob'] = 0.04

    # ── Stagger variation range (fraction of bar, min and max) ────────────────
    # jazz/soul = more variation, electronic = tighter
    if any(x in g for x in ['jazz','soul','funk']) or d <= 1975:
        p['stagger_range'] = (0.25, 0.65)
    elif any(x in g for x in ['electronic','techno']):
        p['stagger_range'] = (0.45, 0.55)
    else:
        p['stagger_range'] = (0.33, 0.60)

    # ── Bass style ────────────────────────────────────────────────────────────
    if any(x in g for x in ['punk','hardcore','noise rock']) or bpm >= 128:
        p['bass_style'] = 'driving'
    elif any(x in g for x in ['soul','funk','r&b','jazz']) or d <= 1975:
        p['bass_style'] = 'walking'
    elif any(x in g for x in ['new wave','synth-pop','electronic','permanent wave']) or (1978<=d<=1989):
        p['bass_style'] = 'syncopated'
    elif any(x in g for x in ['ambient','dream pop','downtempo','folk','country']):
        p['bass_style'] = 'sparse'
    else:
        p['bass_style'] = 'pump'

    return p

# ── VELOCITY HUMANIZE ─────────────────────────────────────────────────────────
def hvel(base, vel_range):
    """Return humanized velocity clamped to 1-127."""
    return max(1, min(127, base + random.randint(-vel_range, vel_range)))

# ── INSTRUMENTS ───────────────────────────────────────────────────────────────
def select_instruments(genres_str):
    g = genres_str.lower() if genres_str else ''
    if any(x in g for x in ['punk','alternative']):
        return 1, 33, 5
    elif any(x in g for x in ['electronic','synth','new wave','permanent wave']):
        return 2, 38, 4
    elif any(x in g for x in ['art rock','oxford indie']):
        return 4, 33, 2
    elif any(x in g for x in ['soul','r&b','funk']):
        return 4, 35, 3
    elif any(x in g for x in ['folk','country']):
        return 24, 32, 25
    else:
        return 2, 33, 5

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

# ── TRACK 1 — LEAD/STAB ───────────────────────────────────────────────────────
# Bottom 2 chord notes, transposed into C2-G2
# Low fires immediately, high enters at random stagger point, both end together
def build_lead_track(sections, bpm, lead_inst, profile, inversion):
    t = MidiTrack()
    t.append(MetaMessage('set_tempo', tempo=bpm2tempo(bpm), time=0))
    t.append(MetaMessage('track_name', name='Lead', time=0))
    t.append(Message('program_change', channel=CH_LEAD, program=lead_inst, time=0))

    stagger_lo, stagger_hi = profile['stagger_range']
    vr = profile['vel_range']

    for section_name, chords in sections:
        base_vel = profile['vel'].get(section_name, 75)
        dur_beats = profile['chord_dur'].get(section_name, 4)
        slot      = tk(dur_beats)
        chord_gap = tk(0.05)
        sustain   = slot - chord_gap

        for raw, _ in chords:
            # Get bottom 2 notes, transpose into range instead of dropping
            raw_notes = chord_notes(raw, octave=2)[:2]
            notes = []
            for n in raw_notes:
                tn = transpose_into_range(n, LEAD_LO, LEAD_HI)
                if tn is not None and tn not in notes:
                    notes.append(tn)
            notes = sorted(notes)

            # Rest bar check
            if random.random() < profile['rest_prob']:
                t.append(non(CH_LEAD, 60, 0, slot))
                continue

            if not notes:
                t.append(non(CH_LEAD, 60, 0, slot))
                continue

            # Random stagger point per chord
            stagger_frac = random.uniform(stagger_lo, stagger_hi)
            half = int(sustain * stagger_frac)

            v1 = hvel(base_vel, vr)
            v2 = hvel(base_vel + 5, vr)

            if len(notes) == 1:
                t.append(non(CH_LEAD, notes[0], v1))
                t.append(nof(CH_LEAD, notes[0], sustain))
                t.append(non(CH_LEAD, notes[0], 0, chord_gap))
            else:
                low  = notes[0]
                high = notes[1]
                t.append(non(CH_LEAD, low,  v1))
                t.append(non(CH_LEAD, high, v2, half))
                t.append(nof(CH_LEAD, low,  half))
                t.append(nof(CH_LEAD, high, 0))
                t.append(non(CH_LEAD, low,  0, chord_gap))
    return t

# ── TRACK 2 — BASS ────────────────────────────────────────────────────────────
def build_bass_track(sections, bpm, bass_inst, profile):
    t = MidiTrack()
    t.append(MetaMessage('track_name', name='Bass', time=0))
    t.append(Message('program_change', channel=CH_BASS, program=bass_inst, time=0))

    style = profile['bass_style']
    vr    = profile['vel_range']

    for section_name, chords in sections:
        base_vel  = profile['vel'].get(section_name, 80)
        dur_beats = profile['chord_dur'].get(section_name, 4)
        roots     = [24 + root for _, (root, _, _) in chords]

        for idx, (raw, (root, intervals, is_power)) in enumerate(chords):
            bn        = 24 + root
            fifth     = bn + 7
            next_root = roots[idx+1] if idx+1 < len(roots) else bn

            # Rest bar
            if random.random() < profile['rest_prob']:
                t.append(non(CH_BASS, bn, 0, tk(dur_beats)))
                continue

            v = lambda offset=0: hvel(base_vel + offset, vr)

            if style == 'driving':
                steps = int(dur_beats * 2)
                for i in range(steps):
                    t.append(non(CH_BASS, bn, v(5 if i%2==0 else -5)))
                    t.append(nof(CH_BASS, bn, tk(0.5)))

            elif style == 'walking':
                third = bn + (3 if 3 in intervals else 4)
                step  = bn + 2 if next_root > bn else bn - 2
                beat  = dur_beats / 4
                t.append(non(CH_BASS, bn,    v(8)));  t.append(nof(CH_BASS, bn,    tk(beat)))
                t.append(non(CH_BASS, third, v(-5))); t.append(nof(CH_BASS, third, tk(beat)))
                t.append(non(CH_BASS, fifth, v()));   t.append(nof(CH_BASS, fifth, tk(beat)))
                t.append(non(CH_BASS, step,  v(-10)));t.append(nof(CH_BASS, step,  tk(beat)))

            elif style == 'syncopated':
                # Adapted to chord duration
                unit = tk(dur_beats / 8)
                t.append(non(CH_BASS, bn, v(8)));  t.append(nof(CH_BASS, bn, unit*2))
                t.append(non(CH_BASS, bn, v(),  unit*2)); t.append(nof(CH_BASS, bn, unit*2))
                t.append(non(CH_BASS, bn, v(2), unit)); t.append(nof(CH_BASS, bn, unit))
                t.append(non(CH_BASS, bn, 0,    unit)); t.append(nof(CH_BASS, bn, unit))
                t.append(non(CH_BASS, bn, v(-8),unit)); t.append(nof(CH_BASS, bn, unit*3))

            elif style == 'sparse':
                half = tk(dur_beats / 2)
                t.append(non(CH_BASS, bn, v()));
                t.append(nof(CH_BASS, bn, int(half*0.9)))
                t.append(non(CH_BASS, bn, 0, int(half*0.1)))
                t.append(non(CH_BASS, bn, v(-10)))
                t.append(nof(CH_BASS, bn, int(half*0.9)))
                t.append(non(CH_BASS, bn, 0, int(half*0.1)))

            else:  # pump
                walk = fifth if is_power else bn
                t.append(non(CH_BASS, bn,   v(10))); t.append(nof(CH_BASS, bn,   tk(0.5)))
                t.append(non(CH_BASS, bn,   v(-5))); t.append(nof(CH_BASS, bn,   tk(1)))
                t.append(non(CH_BASS, bn,   v(5)));  t.append(nof(CH_BASS, bn,   tk(0.5)))
                t.append(non(CH_BASS, walk, v(-10)));t.append(nof(CH_BASS, walk, tk(0.5)))
                t.append(non(CH_BASS, bn,   v()));   t.append(nof(CH_BASS, bn,   tk(dur_beats-2.5)))
    return t

# ── TRACK 3 — CHORDS ──────────────────────────────────────────────────────────
def build_chord_track(sections, bpm, chord_inst, profile, inversion):
    t = MidiTrack()
    t.append(MetaMessage('track_name', name='Chords', time=0))
    t.append(Message('program_change', channel=CH_CHORDS, program=chord_inst, time=0))

    vr = profile['vel_range']

    for section_name, chords in sections:
        base_vel  = profile['vel'].get(section_name, 70)
        dur_beats = profile['chord_dur'].get(section_name, 4)
        slot      = tk(dur_beats)
        chord_gap = tk(0.05)
        sustain   = slot - chord_gap

        for raw, _ in chords:
            base_notes = chord_notes(raw, octave=3)
            if not base_notes:
                t.append(non(CH_CHORDS, 60, 0, slot))
                continue

            # Rest bar
            if random.random() < profile['rest_prob']:
                t.append(non(CH_CHORDS, 60, 0, slot))
                continue

            notes = apply_inversion(base_notes, inversion)
            v = hvel(base_vel, vr)

            for n in notes:
                t.append(non(CH_CHORDS, n, v))
            for i, n in enumerate(notes):
                t.append(nof(CH_CHORDS, n, sustain if i==0 else 0))
            t.append(non(CH_CHORDS, notes[0], 0, chord_gap))
    return t

# ── DRUM FILL ─────────────────────────────────────────────────────────────────
def drum_fill(style, vr):
    """One bar fill — returns list of (note, tick_offset, dur_ticks)."""
    h = []
    beat=tk(1); eighth=tk(0.5); sixteenth=tk(0.25)

    if style == 'thrash':
        # Snare run on 16ths second half
        for i in range(8): h.append((KICK,  i*eighth, eighth))
        for i in range(8,16): h.append((SNARE, i*sixteenth, sixteenth))
    elif style == 'machine':
        # Clap every 16th, kick on 1
        h.append((KICK, 0, eighth))
        for i in range(16): h.append((CLAP, i*sixteenth, sixteenth))
    elif style == 'swing':
        # Snare fills on off beats
        for i in range(4): h.append((KICK, i*beat, eighth))
        for i in [1,3,5,7,9,11,13,15]: h.append((SNARE, i*sixteenth, sixteenth))
    else:
        # Standard: snare roll last 2 beats
        h.append((KICK, 0, eighth))
        h.append((KICK, beat, eighth))
        for i in range(8, 16): h.append((SNARE, i*sixteenth, sixteenth))
        h.append((OHAT, 0, eighth))
        h.append((OHAT, eighth, eighth))

    return sorted(h, key=lambda x: x[1])

# ── DRUM BAR ──────────────────────────────────────────────────────────────────
def drum_bar(section_type, hat_style, vr, bar_num):
    """One bar of drums, hat variation per bar_num."""
    h = []
    beat=tk(1); eighth=tk(0.5); sixteenth=tk(0.25)

    # Kick
    if section_type in ('chorus','instrumental'):
        for b in range(4): h.append((KICK, b*beat, eighth))
    elif section_type == 'intro':
        h+=[(KICK,0,eighth),(KICK,2*beat,eighth)]
    elif section_type == 'bridge':
        h.append((KICK, 0, eighth))
    else:
        h+=[(KICK,0,eighth),(KICK,2*beat,eighth)]

    # Snare
    if section_type != 'intro':
        h+=[(SNARE,beat,eighth),(SNARE,3*beat,eighth)]

    # Clap
    if section_type in ('chorus','instrumental'):
        h+=[(CLAP,beat,eighth),(CLAP,3*beat,eighth)]

    # Hats — vary by style and bar number
    if hat_style == 'thrash':
        for i in range(16): h.append((CHAT, i*sixteenth, sixteenth))

    elif hat_style == 'machine':
        # Every 8th, occasional skip on bar 3 of 4
        for i in range(8):
            if bar_num % 4 == 2 and i == 6:
                continue  # skip one hat
            h.append((CHAT, i*eighth, eighth))
        # Open hat accent varies
        accent = [tk(1.75), tk(3.75)] if bar_num % 2 == 0 else [tk(0.75), tk(2.75)]
        for b in accent: h.append((OHAT, b, eighth))

    elif hat_style == 'swing':
        # 16th note swing feel — every 8th plus off 16ths
        for i in range(8): h.append((CHAT, i*eighth, eighth))
        # Add off-16ths on alternating bars
        if bar_num % 2 == 0:
            for b in [tk(0.25), tk(1.25), tk(2.25), tk(3.25)]:
                h.append((CHAT, b, sixteenth))
        # Open hat varies
        for b in [tk(0.75), tk(2.75)]: h.append((OHAT, b, eighth))

    else:  # standard
        for i in range(8): h.append((CHAT, i*eighth, eighth))
        # Open hat pattern shifts each bar
        if section_type == 'verse':
            ohat_beats = [tk(0.75), tk(2.75)] if bar_num % 2 == 0 else [tk(1.75), tk(3.75)]
            for b in ohat_beats: h.append((OHAT, b, eighth))
        elif section_type in ('chorus','instrumental'):
            for b in [tk(0.75),tk(1.75),tk(2.75),tk(3.75)]: h.append((OHAT, b, eighth))

    # Bridge — ride instead of hats
    if section_type == 'bridge':
        h = [(n,o,d) for n,o,d in h if n not in (CHAT,OHAT)]
        for b in range(4): h.append((RIDE, b*beat, eighth))

    return sorted(h, key=lambda x: x[1])

# ── WRITE DRUM BAR TO TRACK ───────────────────────────────────────────────────
def write_drum_bar(t, hits, vr, dur_beats=4):
    bar_len = tk(dur_beats)
    seen    = set()
    events  = []
    for note, offset, dur in hits:
        key = (note, offset)
        if key not in seen:
            seen.add(key)
            v = max(1, min(127, 100 + random.randint(-vr, vr)))
            events.append((offset, 'on',  note, dur, v))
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

# ── TRACK 4 — DRUMS ───────────────────────────────────────────────────────────
def build_drum_track(sections, bpm, profile):
    t = MidiTrack()
    t.append(MetaMessage('track_name', name='Drums', time=0))

    hat_style  = profile['hat_style']
    fill_every = profile['fill_every']
    vr         = profile['vel_range']
    bar_num    = 0

    for section_name, chords in sections:
        dur_beats = profile['chord_dur'].get(section_name, 4)
        bars_per_chord = max(1, int(dur_beats / 4))

        for chord_idx, _ in enumerate(chords):
            for b in range(bars_per_chord):
                bar_num += 1

                # Fill bar?
                is_fill = (bar_num % fill_every == 0)

                if is_fill:
                    hits = drum_fill(hat_style, vr)
                else:
                    hits = drum_bar(section_name, hat_style, vr, bar_num)

                write_drum_bar(t, hits, vr, dur_beats=4)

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

    sections            = parse_sections(chords_raw)
    key_name, _         = infer_key(sections)
    bpm                 = select_bpm(genres_str, decade)
    lead_inst, bass_inst, chord_inst = select_instruments(genres_str)
    profile             = build_profile(genres_str, decade, bpm)
    inversion           = random.choices([0,1,2,3], weights=[40,25,20,15])[0]
    inv_names           = {0:'root position',1:'1st inversion',2:'2nd inversion',3:'3rd inversion'}
    filename            = build_filename(genres_str, key_name, bpm)
    out_path            = os.path.join(OUTPUT_DIR, filename)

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
    print(f"  Bass style:   {profile['bass_style']}")
    print(f"  Hat style:    {profile['hat_style']}")
    print(f"  Fill every:   {profile['fill_every']} bars")
    print(f"  Rest prob:    {int(profile['rest_prob']*100)}% per chord")
    print(f"  Vel range:    ±{profile['vel_range']}")
    print(f"  Inversion:    {inv_names[inversion]} (whole song)")
    print(f"  Chord durs:   {profile['chord_dur']}")
    print(f"  Filename:     {filename}")
    print(f"\n  Channel map:")
    print(f"    Track 1 — Lead/Stab  (C2-G2, transposed) → device ch 1")
    print(f"    Track 2 — Bass       ({profile['bass_style']})       → device ch 2")
    print(f"    Track 3 — Chords     ({inv_names[inversion]})  → device ch 3")
    print(f"    Track 4 — Drums      ({profile['hat_style']} hats)    → device ch 10")

    mid = MidiFile(type=1, ticks_per_beat=TICKS_PER_BEAT)
    mid.tracks.append(build_lead_track(sections,  bpm, lead_inst,  profile, inversion))
    mid.tracks.append(build_bass_track(sections,  bpm, bass_inst,  profile))
    mid.tracks.append(build_chord_track(sections, bpm, chord_inst, profile, inversion))
    mid.tracks.append(build_drum_track(sections,  bpm, profile))

    mid.save(out_path)

    print(f"\n{'='*57}")
    print(f"SAVED: {out_path}")
    print(f"Total bars: {sum(len(c) for _,c in sections)}")
    print(f"{'='*57}")

if __name__ == '__main__':
    main()
