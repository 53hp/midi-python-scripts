"""
Chordominicon V2 — Random Remix Generator
Picks a random song from my_chord_collection.csv and builds a 4-track MIDI remix.
"""

import csv
import random
import re
import os
from collections import Counter
from mido import MidiFile, MidiTrack, Message, MetaMessage

# ── PATHS ─────────────────────────────────────────────────────────────────────
CSV_PATH   = "/Users/danoconnor/Desktop/MIDI Library/Python/my_chord_collection.csv"
OUTPUT_DIR = "file:///Users/danoconnor/Desktop/53hp/Output"

# ── CONSTANTS ─────────────────────────────────────────────────────────────────
ALLOWED_BPM    = [90, 100, 108, 118, 125, 128, 138]
TICKS_PER_BEAT = 480

# Drum MIDI notes (6 sounds only)
KICK       = 36
SNARE      = 38
CLAP       = 39
CLOSED_HAT = 42
OPEN_HAT   = 46
RIDE       = 51

# ── NOTE TABLES ───────────────────────────────────────────────────────────────
NOTE_MAP = {
    'C':0,'Cs':1,'Db':1,'D':2,'Ds':3,'Eb':3,
    'E':4,'F':5,'Fs':6,'Gb':6,'G':7,'Gs':8,'Ab':8,
    'A':9,'As':10,'Bb':10,'B':11
}
NOTE_NAMES = ['C','Cs','D','Eb','E','F','Fs','G','Ab','A','Bb','B']

# ── GENRE → BPM VOTES ────────────────────────────────────────────────────────
GENRE_BPM = {
    'ambient':    [90],      'drone':      [90],
    'slowcore':   [90,100],  'folk':       [100,108],
    'blues':      [100,108], 'jazz':       [108],
    'soul':       [100,108], 'r&b':        [100,108],
    'hip hop':    [90,100],  'hip-hop':    [90,100],
    'rap':        [90,100],  'pop':        [118,125],
    'indie pop':  [118,125], 'synth':      [118,125,128],
    'electronic': [125,128], 'dance':      [125,128],
    'house':      [128],     'techno':     [128,138],
    'disco':      [118,125], 'funk':       [100,118],
    'rock':       [118,125], 'indie':      [118,125],
    'alternative':[118,125], 'punk':       [138],
    'metal':      [138],     'post-punk':  [125,138],
    'art rock':   [118],     'progressive':[108,118],
    'wave':       [118,125], 'melancholia':[100,108],
    'shoegaze':   [118],     'grunge':     [118,138],
    'permanent':  [118,125],
}

# ── CHORD PARSING ─────────────────────────────────────────────────────────────

def extract_root(s):
    """Pull root note string + remaining suffix from start of token."""
    if len(s) >= 2 and s[1] in ('s','b') and s[0] in 'CDEFGAB':
        cand = s[:2]
        if cand in NOTE_MAP:
            return cand, s[2:]
    if s and s[0] in 'CDEFGAB':
        return s[0], s[1:]
    return None, s

def parse_root_semitone(s):
    root, _ = extract_root(s)
    return NOTE_MAP.get(root) if root else None

def parse_quality(suffix):
    """Return (quality_label, semitone_intervals_list)."""
    s = suffix.lower()
    if 'no3d' in s:
        return 'power', [0,7]
    if 'dim7' in s:
        return 'dim7', [0,3,6,9]
    if 'dim' in s:
        return 'dim',  [0,3,6]
    if 'm7b5' in s or 'min7b5' in s:
        return 'min7b5',[0,3,6,10]
    is_minor = bool(re.match(r'(min|m)(?!aj)', s))
    if 'maj9'  in s: return 'maj9', [0,4,7,11,14]
    if 'maj7'  in s: return 'maj7', [0,4,7,11]
    if 'sus4'  in s: return 'sus4', [0,5,7]
    if 'sus2'  in s: return 'sus2', [0,2,7]
    if is_minor and '9' in s:  return 'min9', [0,3,7,10,14]
    if is_minor and '7' in s:  return 'min7', [0,3,7,10]
    if '7sus'  in s: return '7sus', [0,5,7,10]
    if re.search(r'(?<!ma)(?<!mi)7', s): return 'dom7', [0,4,7,10]
    if 'add9'  in s or 'add2' in s:
        return ('minadd9',[0,3,7,14]) if is_minor else ('add9',[0,4,7,14])
    if 'add11' in s: return 'add11',[0,4,7,17]
    if 'add13' in s:
        return ('minadd13',[0,3,7,21]) if is_minor else ('add13',[0,4,7,21])
    if 'maj11' in s: return 'maj11',[0,4,7,11,17]
    if is_minor:     return 'min',  [0,3,7]
    return 'maj', [0,4,7]

def parse_chord(token):
    """Parse one chord token → dict or None."""
    if not token or token.startswith('<'):
        return None
    bass_semi = None
    main = token
    if '/' in token:
        main, bass_part = token.split('/',1)
        bass_semi = parse_root_semitone(bass_part)
    root_str, suffix = extract_root(main)
    if root_str is None:
        return None
    root_semi = NOTE_MAP.get(root_str)
    if root_semi is None:
        return None
    quality, intervals = parse_quality(suffix)
    return {
        'root':      root_str,
        'semitone':  root_semi,
        'quality':   quality,
        'intervals': intervals,
        'bass':      bass_semi if bass_semi is not None else root_semi,
        'token':     token,
    }

def parse_chord_string(chords_str):
    """Return (flat_chord_list, sections_dict, section_order_list)."""
    tokens  = chords_str.strip().split()
    sections      = {}
    section_order = []
    current       = 'default'
    chord_list    = []

    for tok in tokens:
        if tok.startswith('<') and tok.endswith('>'):
            current = tok[1:-1]
            if current not in sections:
                sections[current] = []
                section_order.append(current)
        else:
            ch = parse_chord(tok)
            if ch:
                sections.setdefault(current, []).append(ch)
                if current not in section_order:
                    section_order.append(current)
                chord_list.append(ch)

    return chord_list, sections, section_order

# ── KEY DETECTION ─────────────────────────────────────────────────────────────

def detect_key(chord_list):
    if not chord_list:
        return 0, False
    root_counts  = Counter(c['semitone'] for c in chord_list)
    minor_count  = sum(1 for c in chord_list if 'min' in c['quality'] or 'dim' in c['quality'])
    is_minor     = minor_count > len(chord_list) * 0.4
    tonic        = root_counts.most_common(1)[0][0]
    return tonic, is_minor

def semitone_to_name(s):
    return NOTE_NAMES[s % 12]

# ── BPM SELECTION ─────────────────────────────────────────────────────────────

def select_bpm(genres_str):
    genres_lower = (genres_str or '').lower()
    votes = []
    for key, bpms in GENRE_BPM.items():
        if key in genres_lower:
            votes.extend(bpms)
    if not votes:
        return 118
    counts = Counter(votes)
    best, best_n = 118, 0
    for b in ALLOWED_BPM:
        if counts.get(b,0) > best_n:
            best_n = counts[b]
            best   = b
    return best

# ── INSTRUMENT SELECTION (0–25 only) ─────────────────────────────────────────

def select_instruments(genres_str):
    gl = (genres_str or '').lower()
    if any(g in gl for g in ('electronic','synth','wave','techno','house')):
        return 19, 0, 0    # Organ lead
    if any(g in gl for g in ('rock','punk','metal','grunge','shoegaze')):
        return 25, 0, 0    # Steel guitar lead
    if any(g in gl for g in ('jazz','soul','blues')):
        return 0,  0, 0    # Grand piano
    if any(g in gl for g in ('folk','country','acoustic')):
        return 24, 0, 0    # Nylon guitar
    if any(g in gl for g in ('disco','funk','dance')):
        return 19, 0, 0    # Organ
    return 0, 0, 0         # Default: grand piano

# ── MIDI CONSTRUCTION ─────────────────────────────────────────────────────────

def chord_notes(chord, octave):
    base = 12 * octave + chord['semitone']
    return [min(127, max(0, base + i)) for i in chord['intervals']]

def build_arrangement(chord_list, sections, section_order, max_chords=96):
    """Flatten sections into a single ordered chord list."""
    if set(section_order) <= {'default'} or not section_order:
        return (chord_list or [])[:max_chords]

    arr = []
    for sec in section_order:
        arr.extend(sections.get(sec, []))
        if len(arr) >= max_chords:
            break
    return arr[:max_chords] if arr else chord_list[:max_chords]

def write_note(track, channel, note, velocity, duration_ticks, delta=0):
    track.append(Message('note_on',  channel=channel, note=note, velocity=velocity, time=delta))
    track.append(Message('note_off', channel=channel, note=note, velocity=0,        time=duration_ticks))

def drum_context(genres_str, decade):
    """Return a dict of drum behaviour flags based on genre + decade."""
    gl  = (genres_str or '').lower()
    dec = int(float(decade)) if decade and str(decade).strip() not in ('', 'nan') else 2000

    ctx = {
        'hat':          CLOSED_HAT,   # default hi-hat sound
        'kick_every':   True,         # 4-on-the-floor kick
        'snare_vel_lo': 80, 'snare_vel_hi': 100,
        'kick_vel_lo':  90, 'kick_vel_hi':  118,
        'ghost_lo':     5,  'ghost_hi':     18,   # CHH on beat (ghost)
        'accent_lo':    82, 'accent_hi':    112,  # CHH off-beat (accented)
        'clap_freq':    8,    # every N chord slots, layer clap on snare
        'open_freq':    4,    # every N slots, open hat on last off-beat
        'extra_kick':   False,  # syncopated extra kick
        'mechanical':   False,  # flat velocities (electronic)
        'sparse':       False,  # drop some hits (ambient/folk)
        'swing':        False,  # shuffle feel (jazz/blues)
    }

    # ── DECADE SHAPING ───────────────────────────────────────────────────
    if dec <= 1969:
        ctx['hat']        = RIDE          # 60s: ride cymbal
        ctx['accent_lo']  = 70; ctx['accent_hi'] = 95
        ctx['clap_freq']  = 999           # no clap in 60s
        ctx['open_freq']  = 8

    elif dec <= 1979:                      # 70s: groovy, ride, harder kick
        ctx['hat']        = RIDE if any(g in gl for g in ('jazz','soul','funk','blues')) else CLOSED_HAT
        ctx['kick_vel_lo'] = 95; ctx['kick_vel_hi'] = 120
        ctx['snare_vel_lo'] = 85
        ctx['clap_freq']  = 999
        ctx['extra_kick'] = 'funk' in gl or 'soul' in gl

    elif dec <= 1989:                      # 80s: mechanical, clap-heavy, gated snare
        ctx['mechanical'] = any(g in gl for g in ('synth','electronic','wave','new wave','post-punk'))
        ctx['clap_freq']  = 2             # clap almost every snare
        ctx['snare_vel_lo'] = 90; ctx['snare_vel_hi'] = 110  # punchy gated snare
        ctx['kick_vel_lo'] = 100; ctx['kick_vel_hi'] = 120
        if ctx['mechanical']:
            ctx['ghost_lo'] = 3; ctx['ghost_hi'] = 8   # very quiet ghosts
            ctx['accent_lo'] = 90; ctx['accent_hi'] = 110

    elif dec <= 1999:                      # 90s
        if any(g in gl for g in ('grunge','alternative','alt rock','noise')):
            ctx['snare_vel_lo'] = 95; ctx['snare_vel_hi'] = 115
            ctx['open_freq']  = 3        # open hats more often
            ctx['kick_vel_lo'] = 95
        elif any(g in gl for g in ('electronic','techno','house','dance')):
            ctx['mechanical'] = True
            ctx['ghost_lo'] = 3; ctx['ghost_hi'] = 8
        elif any(g in gl for g in ('jazz','blues')):
            ctx['hat']   = RIDE
            ctx['swing'] = True
        elif any(g in gl for g in ('shoegaze','dream pop','ambient')):
            ctx['sparse'] = True
            ctx['snare_vel_lo'] = 70; ctx['snare_vel_hi'] = 90

    elif dec <= 2009:                      # 00s
        if any(g in gl for g in ('indie','art rock','baroque','chamber')):
            ctx['open_freq'] = 6
        elif any(g in gl for g in ('electronic','dance')):
            ctx['mechanical'] = True

    else:                                  # 2010s+
        if any(g in gl for g in ('indie pop','art pop','bedroom')):
            ctx['ghost_lo'] = 8; ctx['ghost_hi'] = 25  # more audible ghost
        elif any(g in gl for g in ('electronic','synth')):
            ctx['mechanical'] = True; ctx['clap_freq'] = 2

    # ── GENRE OVERRIDES (always applied on top of decade) ───────────────
    if any(g in gl for g in ('jazz',)):
        ctx['hat'] = RIDE; ctx['swing'] = True; ctx['sparse'] = True
        ctx['clap_freq'] = 999
    if any(g in gl for g in ('folk','acoustic','singer-songwriter')):
        ctx['sparse'] = True; ctx['hat'] = RIDE
        ctx['accent_lo'] = 55; ctx['accent_hi'] = 80
        ctx['ghost_lo'] = 3; ctx['ghost_hi'] = 10
        ctx['clap_freq'] = 999
    if any(g in gl for g in ('ambient','drone')):
        ctx['sparse'] = True; ctx['kick_every'] = False
        ctx['clap_freq'] = 999; ctx['open_freq'] = 999
    if any(g in gl for g in ('metal','punk','hardcore')):
        ctx['kick_vel_lo'] = 110; ctx['kick_vel_hi'] = 127
        ctx['snare_vel_lo'] = 105; ctx['snare_vel_hi'] = 127
        ctx['clap_freq'] = 999

    return ctx


def build_midi(arrangement, bpm, tonic_semi, is_minor,
               lead_inst, bass_inst, stab_inst,
               genres_str='', decade=2000):

    tpb       = TICKS_PER_BEAT
    tempo_us  = int(60_000_000 / bpm)
    beats_per = 2           # each chord slot = 2 beats
    slot      = beats_per * tpb
    t16       = tpb // 4   # one 16th note

    mid = MidiFile(type=1, ticks_per_beat=tpb)

   # ── TRACK 0: tempo map + lead arp (single middle note, chord-aligned) ────
t0 = MidiTrack(); mid.tracks.append(t0)
t0.append(MetaMessage('set_tempo', tempo=tempo_us, time=0))
t0.append(MetaMessage('time_signature', numerator=4, denominator=4, time=0))
t0.append(MetaMessage('track_name', name='Lead Arp', time=0))
t0.append(Message('program_change', channel=0, program=lead_inst, time=0))

for chord in arrangement:
    all_notes = chord_notes(chord, octave=3)
    if not all_notes:
        # Play silent dummy note to keep timing aligned with chords
        t0.append(Message('note_on', channel=0, note=60, velocity=0, time=slot))
        continue
    
    # Sort notes and pick the middle one
    sorted_notes = sorted(all_notes)
    num_notes = len(sorted_notes)
    
    # Pick middle note (or closest if odd number)
    mid_idx = num_notes // 2
    note = sorted_notes[mid_idx]
    
    # Play at start of chord slot, sustain for duration minus small gap
    t0.append(Message('note_on', channel=0, note=note, velocity=75, time=0))
    
    # Calculate offset: full slot minus 16 tick gap (like Track 2)
    note_duration = slot - 16
    
    t0.append(Message('note_off', channel=0, note=note, velocity=0, 
                       time=note_duration))
    
    # Tiny gap before next chord (same as Track 2's chord_gap)
    t0.append(Message('note_on', channel=0, note=60, velocity=0, time=16))

t0.append(MetaMessage('end_of_track', time=0))

    # ── TRACK 1: bass (root/slash bass, octave 2, locked quarter notes) ──
    t1 = MidiTrack(); mid.tracks.append(t1)
    t1.append(MetaMessage('track_name', name='Bass', time=0))
    t1.append(Message('program_change', channel=1, program=bass_inst, time=0))

    for chord in arrangement:
        bn = min(127, max(0, 12*2 + chord['bass']))
        # Two quarter-note hits per slot
        write_note(t1, 1, bn, 95, tpb - 10, delta=0)
        t1.append(Message('note_on', channel=1, note=bn, velocity=0, time=10))  # tiny gap
        write_note(t1, 1, bn, 85, tpb - 10, delta=0)
        t1.append(Message('note_on', channel=1, note=bn, velocity=0, time=10))
    t1.append(MetaMessage('end_of_track', time=0))

    # ── TRACK 2: sustained chords (full slot, octave 3) ──────────────────
    t2 = MidiTrack(); mid.tracks.append(t2)
    t2.append(MetaMessage('track_name', name='Chords', time=0))
    t2.append(Message('program_change', channel=2, program=stab_inst, time=0))

    chord_gap = 16   # tiny gap between chord changes (ticks)

    for chord in arrangement:
        notes = chord_notes(chord, octave=3)[:4]   # up to 4 voices
        if not notes:
            t2.append(Message('note_on', channel=2, note=60, velocity=0, time=slot))
            continue

        sustain = slot - chord_gap

        # All voices on simultaneously
        for i, n in enumerate(notes):
            t2.append(Message('note_on',  channel=2, note=n, velocity=70, time=0))
        # All voices off after sustain (first carries delta, rest = 0)
        for i, n in enumerate(notes):
            t2.append(Message('note_off', channel=2, note=n, velocity=0,
                               time=sustain if i == 0 else 0))
        # Gap silence
        t2.append(Message('note_on', channel=2, note=notes[0], velocity=0, time=chord_gap))

    t2.append(MetaMessage('end_of_track', time=0))

    # ── TRACK 3: drums — ghost/accent style shaped by genre + decade ─────
    t3 = MidiTrack(); mid.tracks.append(t3)
    t3.append(MetaMessage('track_name', name='Drums', time=0))

    ctx = drum_context(genres_str, decade)
    hat = ctx['hat']

    abs_events = []
    def add(tick, note, vel):
        # Flatten velocity if mechanical; clamp to 1-127
        if ctx['mechanical']:
            vel = max(1, min(127, vel))
        else:
            vel = max(1, min(127, vel + random.randint(-4, 4)))
        abs_events.append((tick, note, vel))

    def rv(lo, hi):
        """Random velocity, flat if mechanical."""
        if ctx['mechanical']:
            return (lo + hi) // 2
        return random.randint(lo, hi)

    for ci, _ in enumerate(arrangement):
        base = ci * slot

        # ── SPARSE MODE (ambient / folk / slow acoustic) ─────────────────
        if ctx['sparse']:
            if ci % 2 == 0:
                add(base,         KICK,  rv(ctx['kick_vel_lo'], ctx['kick_vel_hi']))
                add(base,         hat,   rv(ctx['ghost_lo'],    ctx['ghost_hi']))
            add(base + t16*2, hat,       rv(ctx['accent_lo'],   ctx['accent_hi']))
            add(base + t16*4, SNARE,     rv(ctx['snare_vel_lo'],ctx['snare_vel_hi']))
            add(base + t16*6, hat,       rv(ctx['accent_lo'],   ctx['accent_hi']))
            continue

        # ── STANDARD PATTERN ─────────────────────────────────────────────
        # Beat 1 of slot
        if ctx['kick_every'] or ci % 2 == 0:
            add(base,           KICK, rv(ctx['kick_vel_lo'], ctx['kick_vel_hi']))
        add(base,               hat,  rv(ctx['ghost_lo'],    ctx['ghost_hi']))   # ghost on beat

        # 8th off-beat accent
        add(base + t16*2,       hat,  rv(ctx['accent_lo'],   ctx['accent_hi']))

        # Extra syncopated kick before beat 2 (funk/70s)
        if ctx['extra_kick'] and ci % 2 == 0:
            add(base + t16*3,   KICK, rv(70, 90))

        # Occasional 16th ghost hat before off-beat
        if not ctx['mechanical'] and ci % 3 == 2:
            add(base + t16*3,   hat,  rv(15, 35))

        # Beat 2 of slot — SNARE (= beats 2 & 4 globally)
        add(base + t16*4,       KICK,  rv(ctx['kick_vel_lo'], ctx['kick_vel_hi']))
        add(base + t16*4,       SNARE, rv(ctx['snare_vel_lo'],ctx['snare_vel_hi']))
        add(base + t16*4,       hat,   rv(ctx['ghost_lo'],    ctx['ghost_hi']))   # ghost on beat

        # Clap layered on snare (frequency = ctx['clap_freq'])
        if ci % ctx['clap_freq'] == ctx['clap_freq'] - 1:
            add(base + t16*4,   CLAP,  rv(80, 100))

        # 8th off-beat accent
        add(base + t16*6,       hat,   rv(ctx['accent_lo'],   ctx['accent_hi']))

        # Open hat at phrase end (frequency = ctx['open_freq'])
        if ci % ctx['open_freq'] == ctx['open_freq'] - 1:
            add(base + t16*6,   OPEN_HAT, rv(45, 70))

        # Extra syncopated kick after snare (funk)
        if ctx['extra_kick'] and ci % 4 == 1:
            add(base + t16*5,   KICK,  rv(65, 85))

    abs_events.sort(key=lambda x: (x[0], x[1]))

    # Group simultaneous events; first in batch carries the delta, rest get 0
    cur = 0
    i   = 0
    while i < len(abs_events):
        abs_t = abs_events[i][0]
        batch = []
        while i < len(abs_events) and abs_events[i][0] == abs_t:
            batch.append(abs_events[i])
            i += 1
        delta = abs_t - cur
        for j, (_, note, vel) in enumerate(batch):
            t3.append(Message('note_on',  channel=9, note=note, velocity=vel, time=delta if j == 0 else 0))
            t3.append(Message('note_off', channel=9, note=note, velocity=0,   time=1))
        cur = abs_t + 1

    t3.append(MetaMessage('end_of_track', time=0))

    return mid

# ── FILENAME ──────────────────────────────────────────────────────────────────

def make_filename(genres_str, tonic_semi, is_minor, bpm):
    raw   = re.sub(r"[^a-zA-Z]", '', genres_str or 'unknown')
    slug  = raw[:8].lower().ljust(8,'x')[:8]
    key   = semitone_to_name(tonic_semi)
    qual  = 'min' if is_minor else ''
    return f"{slug}{key}{qual}{bpm}.mid"

# ── MAIN ──────────────────────────────────────────────────────────────────────

def main():
    random.seed()  # ensure true randomness each run

    with open(CSV_PATH, encoding='utf-8') as f:
        all_rows = [r for r in csv.DictReader(f) if r.get('chords','').strip()]

    if not all_rows:
        print("No rows found!"); return

    # Prefer songs with full metadata (decade + genres + artist)
    rich = [r for r in all_rows
            if r.get('decade','').strip() and r.get('genres','').strip()
            and r.get('artist_name','').strip()]
    rows = rich if rich else all_rows
    row = random.choice(rows)

    print(f"\n🎲 Random pick:")
    print(f"   ID:      {row.get('id','?')}")
    print(f"   Artist:  {row.get('artist_name','?')}")
    print(f"   Genres:  {row.get('genres','?')}")
    print(f"   Decade:  {row.get('decade','?')}")
    print(f"   Release: {row.get('release_date','?')}")

    chord_list, sections, section_order = parse_chord_string(row['chords'])
    if not chord_list:
        print("No parseable chords — try again."); return

    print(f"   Chords:  {len(chord_list)} tokens parsed")

    tonic, is_minor = detect_key(chord_list)
    key_name        = semitone_to_name(tonic)
    bpm             = select_bpm(row.get('genres',''))
    lead, bass_i, stab_i = select_instruments(row.get('genres',''))

    print(f"   Key:     {key_name} {'minor' if is_minor else 'major'}")
    print(f"   BPM:     {bpm}")
    print(f"   Lead:    program {lead}  Bass: {bass_i}  Stab: {stab_i}")

    arrangement = build_arrangement(chord_list, sections, section_order)
    print(f"   Arranged:{len(arrangement)} chord slots")

    mid = build_midi(arrangement, bpm, tonic, is_minor, lead, bass_i, stab_i,
                     genres_str=row.get('genres',''),
                     decade=row.get('decade', 2000))

    fname    = make_filename(row.get('genres',''), tonic, is_minor, bpm)
    out_path = os.path.join(OUTPUT_DIR, fname)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    mid.save(out_path)

    # Save a copy of this script alongside the MIDI so you can recreate it later
    script_name = fname.replace('.mid', '.py')
    script_out  = os.path.join(OUTPUT_DIR, script_name)
    import shutil
    shutil.copy2(__file__, script_out)

    print(f"\n✅  Saved → {fname}")
    print(f"   Script  → {script_name}")
    print(f"   Folder  → {OUTPUT_DIR}")

    return out_path, fname, row

if __name__ == '__main__':
    main()
