"""
Chordominicon V2 — Random Remix Generator

Track/Channel layout:
  Track 1 — Lead/Stab  — MIDI Channel 1  (device ch 1)  octave 2, clamped C2-G2 (MIDI 36-43)
  Track 2 — Bass       — MIDI Channel 2  (device ch 2)  octave 2, genre/decade style
  Track 3 — Chords     — MIDI Channel 3  (device ch 3)  octave 3, random inversion committed for whole song
  Track 4 — Drums      — MIDI Channel 10 (device ch 10)

Features:
  - Random inversion picked once at start, committed for entire song
  - Bassline style selected from genre tags and decade
  - Lead clamped to C2-G2
  - Random lowercase letter appended to filename to prevent overwrites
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
    rotated = notes[inv:] + [note + 12 for note in notes[:inv]]
    return rotated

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

# ── BASSLINE STYLE ────────────────────────────────────────────────────────────
def select_bass_style(genres_str, decade, bpm):
    g = genres_str.lower() if genres_str else ''
    try:
        d = int(float(decade))
    except:
        d = 0
    if any(x in g for x in ['punk','hardcore','noise rock']) or bpm >= 128:
        return 'driving'
    elif any(x in g for x in ['soul','funk','r&b','jazz']) or d <= 1975:
        return 'walking'
    elif any(x in g for x in ['new wave','synth-pop','electronic','permanent wave']) or (1978 <= d <= 1989):
        return 'syncopated'
    elif any(x in g for x in ['ambient','dream pop','downtempo','folk','country']):
        return 'sparse'
    else:
        return 'pump'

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

# ── TRACK 1 — LEAD/STAB (CH 0 = device ch 1) ─────────────────────────────────
def build_lead_track(sections, bpm, lead_inst):
    t = MidiTrack()
    t.append(MetaMessage('set_tempo', tempo=bpm2tempo(bpm), time=0))
    t.append(MetaMessage('track_name', name='Lead', time=0))
    t.append(Message('program_change', channel=CH_LEAD, program=lead_inst, time=0))

    slot      = tk(4)
    chord_gap = tk(0.05)
    sustain   = slot - chord_gap
    half      = sustain // 2

    for section_name, chords in sections:
        for raw, _ in chords:
            notes = chord_notes(raw, octave=2)[:2]
            notes = [n for n in notes if LEAD_LO <= n <= LEAD_HI]
            if not notes:
                t.append(non(CH_LEAD, 60, 0, slot))
                continue
            if len(notes) == 1:
                t.append(non(CH_LEAD, notes[0], 72))
                t.append(nof(CH_LEAD, notes[0], sustain))
                t.append(non(CH_LEAD, notes[0], 0, chord_gap))
            else:
                low  = notes[0]
                high = notes[1]
                t.append(non(CH_LEAD, low,  72))
                t.append(non(CH_LEAD, high, 78, half))
                t.append(nof(CH_LEAD, low,  half))
                t.append(nof(CH_LEAD, high, 0))
                t.append(non(CH_LEAD, low,  0, chord_gap))
    return t

# ── TRACK 2 — BASS (CH 1 = device ch 2) ──────────────────────────────────────
def build_bass_track(sections, bpm, bass_inst, style):
    t = MidiTrack()
    t.append(MetaMessage('track_name', name='Bass', time=0))
    t.append(Message('program_change', channel=CH_BASS, program=bass_inst, time=0))

    for _, chords in sections:
        roots = [24 + root for _, (root, _, _) in chords]
        for idx, (raw, (root, intervals, is_power)) in enumerate(chords):
            bn    = 24 + root
            fifth = bn + 7
            next_root = roots[idx+1] if idx+1 < len(roots) else bn

            if style == 'driving':
                for i in range(8):
                    vel = 90 if i % 2 == 0 else 75
                    t.append(non(CH_BASS, bn, vel))
                    t.append(nof(CH_BASS, bn, tk(0.5)))

            elif style == 'walking':
                third = bn + (3 if 3 in intervals else 4)
                step  = bn + 2 if next_root > bn else bn - 2
                t.append(non(CH_BASS, bn,    88)); t.append(nof(CH_BASS, bn,    tk(1)))
                t.append(non(CH_BASS, third, 75)); t.append(nof(CH_BASS, third, tk(1)))
                t.append(non(CH_BASS, fifth, 80)); t.append(nof(CH_BASS, fifth, tk(1)))
                t.append(non(CH_BASS, step,  70)); t.append(nof(CH_BASS, step,  tk(1)))

            elif style == 'syncopated':
                t.append(non(CH_BASS, bn, 88));  t.append(nof(CH_BASS, bn, tk(0.5)))
                t.append(non(CH_BASS, bn,  0, tk(1)));   t.append(nof(CH_BASS, bn, tk(0.5)))
                t.append(non(CH_BASS, bn, 82, tk(0.5))); t.append(nof(CH_BASS, bn, tk(0.5)))
                t.append(non(CH_BASS, bn,  0, tk(0.5))); t.append(nof(CH_BASS, bn, tk(0.5)))
                t.append(non(CH_BASS, bn, 72, tk(0.5))); t.append(nof(CH_BASS, bn, tk(1)))

            elif style == 'sparse':
                t.append(non(CH_BASS, bn, 80))
                t.append(nof(CH_BASS, bn, tk(1.8)))
                t.append(non(CH_BASS, bn,  0, tk(0.2)))
                t.append(non(CH_BASS, bn, 70))
                t.append(nof(CH_BASS, bn, tk(1.8)))
                t.append(non(CH_BASS, bn,  0, tk(0.2)))

            else:  # pump
                walk = fifth if is_power else bn
                t.append(non(CH_BASS, bn,   90)); t.append(nof(CH_BASS, bn,   tk(0.5)))
                t.append(non(CH_BASS, bn,   75)); t.append(nof(CH_BASS, bn,   tk(1)))
                t.append(non(CH_BASS, bn,   85)); t.append(nof(CH_BASS, bn,   tk(0.5)))
                t.append(non(CH_BASS, walk, 70)); t.append(nof(CH_BASS, walk, tk(0.5)))
                t.append(non(CH_BASS, bn,   80)); t.append(nof(CH_BASS, bn,   tk(1)))
    return t

# ── TRACK 3 — CHORDS (CH 2 = device ch 3) ────────────────────────────────────
def build_chord_track(sections, bpm, chord_inst, inversion):
    t = MidiTrack()
    t.append(MetaMessage('track_name', name='Chords', time=0))
    t.append(Message('program_change', channel=CH_CHORDS, program=chord_inst, time=0))

    slot      = tk(4)
    chord_gap = tk(0.05)
    sustain   = slot - chord_gap

    for section_name, chords in sections:
        for raw, _ in chords:
            base_notes = chord_notes(raw, octave=3)
            if not base_notes:
                t.append(non(CH_CHORDS, 60, 0, slot))
                continue
            notes = apply_inversion(base_notes, inversion)
            for n in notes:
                t.append(non(CH_CHORDS, n, 68))
            for i, n in enumerate(notes):
                t.append(nof(CH_CHORDS, n, sustain if i==0 else 0))
            t.append(non(CH_CHORDS, notes[0], 0, chord_gap))
    return t

# ── TRACK 4 — DRUMS (CH 9 = device ch 10) ────────────────────────────────────
def build_drum_track(sections, bpm):
    t = MidiTrack()
    t.append(MetaMessage('track_name', name='Drums', time=0))

    def bar_hits(section_type):
        h = []
        beat=tk(1); eighth=tk(0.5); sixteenth=tk(0.25)
        if section_type in ('chorus','instrumental'):
            for b in range(4): h.append((KICK, b*beat, eighth))
        elif section_type == 'intro':
            h+=[(KICK,0,eighth),(KICK,2*beat,eighth)]
        else:
            h+=[(KICK,0,eighth),(KICK,2*beat,eighth)]
        if section_type != 'intro':
            h+=[(SNARE,beat,eighth),(SNARE,3*beat,eighth)]
        if section_type in ('chorus','instrumental'):
            h+=[(CLAP,beat,eighth),(CLAP,3*beat,eighth)]
        if section_type in ('chorus','instrumental'):
            for i in range(16): h.append((CHAT, i*sixteenth, sixteenth))
            for b in [tk(0.75),tk(1.75),tk(2.75),tk(3.75)]:
                h.append((OHAT, b, eighth))
        elif section_type == 'bridge':
            for b in range(4): h.append((RIDE, b*beat, eighth))
        else:
            for i in range(8): h.append((CHAT, i*eighth, eighth))
            if section_type == 'verse':
                h+=[(OHAT,tk(0.75),eighth),(OHAT,tk(2.75),eighth)]
        return sorted(h, key=lambda x: x[1])

    for section_name, chords in sections:
        for _ in chords:
            hits    = bar_hits(section_name)
            bar_len = tk(4)
            seen    = set()
            events  = []
            for note, offset, dur in hits:
                key = (note, offset)
                if key not in seen:
                    seen.add(key)
                    events.append((offset, 'on',  note, dur))
                    events.append((min(offset+dur, bar_len), 'off', note, 0))
            events.sort(key=lambda x: (x[0], 0 if x[1]=='on' else 1))
            prev = 0
            for tick, etype, note, _ in events:
                delta = tick - prev
                if etype=='on': t.append(non(CH_DRUMS, note, 100, delta))
                else:           t.append(nof(CH_DRUMS, note, delta))
                prev = tick
            remaining = bar_len - prev
            if remaining > 0:
                t.append(Message('note_on',channel=CH_DRUMS,note=KICK,velocity=0,time=remaining))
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

    sections       = parse_sections(chords_raw)
    key_name, _    = infer_key(sections)
    bpm            = select_bpm(genres_str, decade)
    lead_inst, bass_inst, chord_inst = select_instruments(genres_str)
    bass_style     = select_bass_style(genres_str, decade, bpm)
    inversion      = random.choices([0,1,2,3], weights=[40,25,20,15])[0]
    inv_names      = {0:'root position',1:'1st inversion',2:'2nd inversion',3:'3rd inversion'}
    filename       = build_filename(genres_str, key_name, bpm)
    out_path       = os.path.join(OUTPUT_DIR, filename)

    print(f"\n{'='*55}")
    print(f"RECORD SELECTED")
    print(f"{'='*55}")
    print(f"  ID:         {song_id}")
    print(f"  Artist:     {artist_id}")
    print(f"  Genres:     {genres_str}")
    print(f"  Decade:     {decade}")
    print(f"  Release:    {release_date}")
    print(f"  Chords:     {chords_raw[:80]}...")
    print(f"\n{'='*55}")
    print(f"REMIX PARAMETERS")
    print(f"{'='*55}")
    print(f"  Key:        {key_name}")
    print(f"  BPM:        {bpm}")
    print(f"  Sections:   {[s[0] for s in sections]}")
    print(f"  Bass style: {bass_style}")
    print(f"  Inversion:  {inv_names[inversion]} (committed for whole song)")
    print(f"  Filename:   {filename}")
    print(f"\n  Channel map:")
    print(f"    Track 1 — Lead/Stab  (oct 2, C2-G2 only)       → device ch 1")
    print(f"    Track 2 — Bass       (oct 2, {bass_style})     → device ch 2")
    print(f"    Track 3 — Chords     (oct 3, {inv_names[inversion]}) → device ch 3")
    print(f"    Track 4 — Drums                                  → device ch 10")

    mid = MidiFile(type=1, ticks_per_beat=TICKS_PER_BEAT)
    mid.tracks.append(build_lead_track(sections,  bpm, lead_inst))
    mid.tracks.append(build_bass_track(sections,  bpm, bass_inst, bass_style))
    mid.tracks.append(build_chord_track(sections, bpm, chord_inst, inversion))
    mid.tracks.append(build_drum_track(sections,  bpm))

    mid.save(out_path)

    print(f"\n{'='*55}")
    print(f"SAVED: {out_path}")
    print(f"Total bars: {sum(len(c) for _,c in sections)}")
    print(f"{'='*55}")

if __name__ == '__main__':
    main()
