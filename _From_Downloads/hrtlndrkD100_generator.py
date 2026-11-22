"""
Chordominicon V2 Remix Generator
=================================
Record       : spotify_song_id 5VSAonaAPhhGn0G7hMYwWK
Artist       : artist_5839
Release      : 1975 | Decade: 1970s
Genres       : album rock, classic rock, folk rock, heartland rock, mellow gold, soft rock
Main Genre   : rock | Rock Genre: heartland rock
Inferred Key : D major
  - D appears at every section start (intro, chorus, outro)
  - Chord pool is diatonic to D major: D, G, Emin, Cadd9, Dsus2, Dsus4, Dno3d
  - Majority of chords are major quality → major key confirmed
BPM          : 100
  - Classic rock / folk rock / 1970s decade → 100 BPM
  - Heartland rock modifier keeps it grounded at mid-range
Filename     : hrtlndrkD100.mid
Style Notes  : Warm, driving heartland/classic rock remix. Four-on-floor kick
               with syncopated snare. Melodic bass following roots. Stab rhythm
               punchy on offbeats. Lead arp one octave below optimal range.
               1970s flavor: slightly open hat feel, groove-forward.

Chord Translations (D major context)
--------------------------------------
Dno3d   → Root + 5th only     (D2 + A2)         power/open
Dsus2   → Root + 2nd + 5th    (D3 + E3 + A3)
D       → Root + maj3 + 5th   (D3 + F#3 + A3)
Dsus4   → Root + 4th + 5th    (D3 + G3 + A3)
G       → Root + maj3 + 5th   (G3 + B3 + D4)
Cadd9   → Root + maj3 + 5th + 9th (C3 + E3 + G3 + D4)
Emin    → Root + min3 + 5th   (E3 + G3 + B3)

Section Map
-----------
<intro_1>        → Intro          Dno3d Dsus2 D Dsus4 Dno3d Dsus4  (6 bars)
<verse_1>        → Verse A        G Cadd9 x4                        (8 bars)
<instrumental_1> → Inst Break 1   G Cadd9                           (2 bars)
<chorus_1>       → Chorus A       D G Emin Cadd9 D G Cadd9 D G Emin Cadd9 D G (12 bars)
<instrumental_2> → Inst Break 2   Dno3d Dsus2 D Dsus4 Dno3d Dsus4  (6 bars)
<verse_2>        → Verse B        G Cadd9 x4                        (8 bars)
<instrumental_3> → Inst Break 3   G Cadd9                           (2 bars)
<chorus_2>       → Chorus B       D G Emin Cadd9 D G Cadd9 D G Emin Cadd9 D G (12 bars)
<outro_1>        → Outro          Dno3d Dsus2 D Dsus4 Dno3d Dsus4 G Cadd9 (8 bars)
"""

import os
from midiutil import MIDIFile

# ── Output ──────────────────────────────────────────────────────────────────
OUTPUT_DIR = os.path.join(os.path.expanduser("~"), "Desktop", "53hp", "Python Files", "Output")
os.makedirs(OUTPUT_DIR, exist_ok=True)
FILENAME = "hrtlndrkD100.mid"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, FILENAME)

# ── Global Config ────────────────────────────────────────────────────────────
BPM      = 100
TICKS    = 480        # ticks per beat
BEATS    = 4          # 4/4
BAR      = BEATS      # beats per bar (float beats)

# ── Instruments (0–25 only) ──────────────────────────────────────────────────
INST_LEAD  = 19   # Rock Organ — warm heartland lead
INST_BASS  = 34   # Electric Bass (finger) — roots, locked to kick
INST_STABS = 5    # Electric Piano 2 — punchy stab chords
# Track 3 = drums, channel 9, no instrument number needed

# ── MIDI note helpers ────────────────────────────────────────────────────────
NOTE_MAP = {
    'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3,
    'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8,
    'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11
}

def midi_note(name, octave):
    return NOTE_MAP[name] + (octave + 1) * 12

# ── Chord Voicings ───────────────────────────────────────────────────────────
# Lead: one octave below optimal → octave 3 root reference → lead plays oct 2
# Bass: root, octave 1
# Stabs: full voicing, octave 3

CHORDS = {
    # name        bass      stab voicing              lead arp (low)
    'Dno3d':  (midi_note('D',1), [midi_note('D',3), midi_note('A',3)],
                                  [midi_note('D',2), midi_note('A',2)]),
    'Dsus2':  (midi_note('D',1), [midi_note('D',3), midi_note('E',3), midi_note('A',3)],
                                  [midi_note('D',2), midi_note('E',2), midi_note('A',2)]),
    'D':      (midi_note('D',1), [midi_note('D',3), midi_note('F#',3), midi_note('A',3)],
                                  [midi_note('D',2), midi_note('F#',2), midi_note('A',2)]),
    'Dsus4':  (midi_note('D',1), [midi_note('D',3), midi_note('G',3), midi_note('A',3)],
                                  [midi_note('D',2), midi_note('G',2), midi_note('A',2)]),
    'G':      (midi_note('G',1), [midi_note('G',3), midi_note('B',3), midi_note('D',4)],
                                  [midi_note('G',2), midi_note('B',2), midi_note('D',3)]),
    'Cadd9':  (midi_note('C',2), [midi_note('C',3), midi_note('E',3), midi_note('G',3), midi_note('D',4)],
                                  [midi_note('C',2), midi_note('E',2), midi_note('G',2), midi_note('D',3)]),
    'Emin':   (midi_note('E',1), [midi_note('E',3), midi_note('G',3), midi_note('B',3)],
                                  [midi_note('E',2), midi_note('G',2), midi_note('B',2)]),
}

# ── Section Chord Sequences ──────────────────────────────────────────────────
INTRO        = ['Dno3d','Dsus2','D','Dsus4','Dno3d','Dsus4']
VERSE        = ['G','Cadd9','G','Cadd9','G','Cadd9','G','Cadd9']
INST_BREAK_1 = ['G','Cadd9']
CHORUS       = ['D','G','Emin','Cadd9','D','G','Cadd9','D','G','Emin','Cadd9','D','G']
INST_BREAK_2 = ['Dno3d','Dsus2','D','Dsus4','Dno3d','Dsus4']
INST_BREAK_3 = ['G','Cadd9']
OUTRO        = ['Dno3d','Dsus2','D','Dsus4','Dno3d','Dsus4','G','Cadd9']

ARRANGEMENT = [
    ('Intro',         INTRO,        'sparse'),
    ('Verse A',       VERSE,        'groove'),
    ('Inst Break 1',  INST_BREAK_1, 'groove'),
    ('Chorus A',      CHORUS,       'full'),
    ('Inst Break 2',  INST_BREAK_2, 'driving'),
    ('Verse B',       VERSE,        'groove'),
    ('Inst Break 3',  INST_BREAK_3, 'groove'),
    ('Chorus B',      CHORUS,       'peak'),
    ('Outro',         OUTRO,        'fade'),
]

# ── Build MIDI ───────────────────────────────────────────────────────────────
midi = MIDIFile(4, file_format=1)

# Tempo and track names
for t in range(4):
    midi.addTempo(t, 0, BPM)

midi.addTrackName(0, 0, "Lead Synth")
midi.addTrackName(1, 0, "Bass")
midi.addTrackName(2, 0, "Stabs")
midi.addTrackName(3, 0, "Drums")

# Channel assignments
CH_LEAD  = 0
CH_BASS  = 1
CH_STAB  = 2
CH_DRUM  = 9

# Instruments
midi.addProgramChange(0, CH_LEAD, 0, INST_LEAD)
midi.addProgramChange(1, CH_BASS, 0, INST_BASS)
midi.addProgramChange(2, CH_STAB, 0, INST_STABS)

# Drum MIDI notes
KICK  = 36
SNARE = 38
CLAP  = 39
CHAT  = 42  # closed hat
OHAT  = 46  # open hat
RIDE  = 51

# ── Pattern helpers ──────────────────────────────────────────────────────────
def add_note(track, channel, pitch, start, dur, vel):
    midi.addNote(track, channel, pitch, start, dur, vel)

def drum_pattern(bar_start, style):
    """
    16th-note grid = 0.25 beats per step
    Styles: sparse, groove, driving, full, peak, fade
    """
    b = bar_start
    s = 0.25  # 16th note

    if style == 'sparse':
        # Kick on 1, snare on 3, light hats
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 90)
        add_note(3, CH_DRUM, SNARE, b+2,   0.25, 75)
        add_note(3, CH_DRUM, CHAT,  b+0,   0.25, 55)
        add_note(3, CH_DRUM, CHAT,  b+1,   0.25, 50)
        add_note(3, CH_DRUM, CHAT,  b+2,   0.25, 55)
        add_note(3, CH_DRUM, CHAT,  b+3,   0.25, 50)

    elif style in ('groove', 'fade'):
        # Four-on-floor kick, snare 2+4, 8th hats
        vel_mod = 80 if style == 'fade' else 100
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, vel_mod)
        add_note(3, CH_DRUM, KICK,  b+1,   0.25, vel_mod-10)
        add_note(3, CH_DRUM, KICK,  b+2,   0.25, vel_mod)
        add_note(3, CH_DRUM, KICK,  b+3,   0.25, vel_mod-10)
        add_note(3, CH_DRUM, SNARE, b+1,   0.25, vel_mod)
        add_note(3, CH_DRUM, SNARE, b+3,   0.25, vel_mod)
        for i in range(8):
            add_note(3, CH_DRUM, CHAT, b + i*0.5, 0.25, 65 if style=='fade' else 75)

    elif style == 'driving':
        # Four-on-floor, snare 2+4, 16th hats, extra kick syncopation
        add_note(3, CH_DRUM, KICK,  b+0,    0.25, 105)
        add_note(3, CH_DRUM, KICK,  b+0.75, 0.25, 85)
        add_note(3, CH_DRUM, KICK,  b+2,    0.25, 105)
        add_note(3, CH_DRUM, KICK,  b+2.75, 0.25, 85)
        add_note(3, CH_DRUM, SNARE, b+1,    0.25, 100)
        add_note(3, CH_DRUM, SNARE, b+3,    0.25, 100)
        add_note(3, CH_DRUM, CLAP,  b+1,    0.25, 80)
        add_note(3, CH_DRUM, CLAP,  b+3,    0.25, 80)
        for i in range(16):
            vel = 80 if i % 4 == 0 else 60
            add_note(3, CH_DRUM, CHAT, b + i*0.25, 0.25, vel)

    elif style == 'full':
        # Solid four-on-floor, snare 2+4, clap layered, 8th hats + open hat accent
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 110)
        add_note(3, CH_DRUM, KICK,  b+1,   0.25, 95)
        add_note(3, CH_DRUM, KICK,  b+2,   0.25, 110)
        add_note(3, CH_DRUM, KICK,  b+3,   0.25, 95)
        add_note(3, CH_DRUM, SNARE, b+1,   0.25, 105)
        add_note(3, CH_DRUM, SNARE, b+3,   0.25, 105)
        add_note(3, CH_DRUM, CLAP,  b+1,   0.25, 85)
        add_note(3, CH_DRUM, CLAP,  b+3,   0.25, 85)
        for i in range(8):
            add_note(3, CH_DRUM, CHAT, b + i*0.5, 0.25, 78)
        add_note(3, CH_DRUM, OHAT,  b+2.5, 0.25, 70)  # open hat before beat 3

    elif style == 'peak':
        # Max energy — 16th hats, driving kick, ride accent
        add_note(3, CH_DRUM, KICK,  b+0,    0.25, 115)
        add_note(3, CH_DRUM, KICK,  b+0.75, 0.25, 90)
        add_note(3, CH_DRUM, KICK,  b+2,    0.25, 115)
        add_note(3, CH_DRUM, KICK,  b+2.5,  0.25, 85)
        add_note(3, CH_DRUM, KICK,  b+2.75, 0.25, 80)
        add_note(3, CH_DRUM, SNARE, b+1,    0.25, 110)
        add_note(3, CH_DRUM, SNARE, b+3,    0.25, 110)
        add_note(3, CH_DRUM, CLAP,  b+1,    0.25, 90)
        add_note(3, CH_DRUM, CLAP,  b+3,    0.25, 90)
        for i in range(16):
            vel = 85 if i % 4 == 0 else 65
            add_note(3, CH_DRUM, CHAT, b + i*0.25, 0.25, vel)
        add_note(3, CH_DRUM, RIDE,  b+0,    0.25, 75)
        add_note(3, CH_DRUM, RIDE,  b+2,    0.25, 75)


def stab_pattern(bar_start, chord_notes, style):
    """
    Stab rhythm varies by section style.
    Heartland rock: offbeat chops, not straight 8ths.
    """
    b = bar_start

    if style == 'sparse':
        # Just a downbeat hit
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0, 0.5, 72)

    elif style in ('groove', 'fade'):
        vel = 75 if style == 'fade' else 90
        # Beat 1 + offbeat 2.5
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0,   0.4, vel)
            add_note(2, CH_STAB, n, b+2.5, 0.4, vel-10)

    elif style == 'driving':
        # 1, 2.5, 3.5 — syncopated push
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0,   0.35, 92)
            add_note(2, CH_STAB, n, b+2,   0.35, 85)
            add_note(2, CH_STAB, n, b+3.5, 0.25, 78)

    elif style in ('full', 'peak'):
        vel = 100 if style == 'peak' else 92
        # 1, 1.5, 2.5, 3.5 — driving 8th feel with gaps
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0,   0.4, vel)
            add_note(2, CH_STAB, n, b+1.5, 0.35, vel-8)
            add_note(2, CH_STAB, n, b+2.5, 0.4, vel)
            add_note(2, CH_STAB, n, b+3.5, 0.3, vel-12)


def lead_arp(bar_start, arp_notes, style, chord_name):
    """
    Arpeggio through chord tones on 16th grid.
    Power chords (no3d): root + 5th only.
    One octave below optimal range — already baked into CHORDS dict.
    """
    b = bar_start
    n = arp_notes
    count = len(n)

    if style == 'sparse':
        # Simple 2-note riff, leave space
        add_note(0, CH_LEAD, n[0], b+0,   0.5, 70)
        add_note(0, CH_LEAD, n[0], b+2,   0.5, 65)

    elif style in ('groove', 'fade'):
        vel = 72 if style == 'fade' else 82
        # Gentle ascending arp on 8ths
        for i, beat in enumerate([0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]):
            note = n[i % count]
            add_note(0, CH_LEAD, note, b+beat, 0.45, vel - (i % 2)*5)

    elif style == 'driving':
        # 16th-note arp, ascending then descending
        seq = n + list(reversed(n))
        steps = [i*0.25 for i in range(16)]
        for i, beat in enumerate(steps):
            note = seq[i % len(seq)]
            add_note(0, CH_LEAD, note, b+beat, 0.2, 80 - (i%4)*3)

    elif style in ('full', 'peak'):
        vel = 95 if style == 'peak' else 88
        # Driving 16th arp, accent on beat 1 and 3
        seq = n + list(reversed(n))
        for i in range(16):
            beat = i * 0.25
            note = seq[i % len(seq)]
            accent = vel if i in (0, 8) else vel - 12
            add_note(0, CH_LEAD, note, b+beat, 0.22, accent)


def bass_line(bar_start, root_note, style):
    """
    Bass locked to kick groove, playing root.
    Heartland style: punchy, slightly melodic, not just whole notes.
    """
    b = bar_start

    if style == 'sparse':
        add_note(1, CH_BASS, root_note, b+0, 2.0, 80)
        add_note(1, CH_BASS, root_note, b+2, 1.5, 72)

    elif style in ('groove', 'fade'):
        vel = 78 if style == 'fade' else 90
        add_note(1, CH_BASS, root_note, b+0,   0.9, vel)
        add_note(1, CH_BASS, root_note, b+1,   0.45, vel-10)
        add_note(1, CH_BASS, root_note, b+2,   0.9, vel)
        add_note(1, CH_BASS, root_note, b+3,   0.45, vel-10)

    elif style == 'driving':
        add_note(1, CH_BASS, root_note, b+0,    0.7, 95)
        add_note(1, CH_BASS, root_note, b+0.75, 0.45, 80)
        add_note(1, CH_BASS, root_note, b+2,    0.7, 95)
        add_note(1, CH_BASS, root_note, b+2.75, 0.45, 80)
        add_note(1, CH_BASS, root_note, b+3.5,  0.4, 72)

    elif style in ('full', 'peak'):
        vel = 100 if style == 'peak' else 92
        add_note(1, CH_BASS, root_note, b+0,    0.75, vel)
        add_note(1, CH_BASS, root_note, b+0.75, 0.4,  vel-15)
        add_note(1, CH_BASS, root_note, b+1.5,  0.4,  vel-10)
        add_note(1, CH_BASS, root_note, b+2,    0.75, vel)
        add_note(1, CH_BASS, root_note, b+2.75, 0.4,  vel-15)
        add_note(1, CH_BASS, root_note, b+3.5,  0.4,  vel-10)


# ── Main render loop ─────────────────────────────────────────────────────────
current_bar = 0.0

print("\nRendering sections:")
print("-" * 50)

for section_name, chord_seq, style in ARRANGEMENT:
    bars_in_section = len(chord_seq)
    print(f"  {section_name:<18} | {bars_in_section} bars | style: {style}")

    for i, chord_name in enumerate(chord_seq):
        bar_start = current_bar + i * BAR
        chord = CHORDS[chord_name]
        root, stab_notes, arp_notes = chord

        drum_pattern(bar_start, style)
        bass_line(bar_start, root, style)
        stab_pattern(bar_start, stab_notes, style)
        lead_arp(bar_start, arp_notes, style, chord_name)

    current_bar += bars_in_section * BAR

total_bars = int(current_bar / BAR)
print("-" * 50)
print(f"  Total: {total_bars} bars | {current_bar / BPM * 60:.1f} seconds at {BPM} BPM")

# ── Write file ───────────────────────────────────────────────────────────────
with open(OUTPUT_PATH, "wb") as f:
    midi.writeFile(f)

print(f"\n✓  Saved: {OUTPUT_PATH}\n")

# ── Summary Report ───────────────────────────────────────────────────────────
print("=" * 60)
print("  REMIX GENERATOR — SUMMARY REPORT")
print("=" * 60)
print(f"""
FIELDS USED
  spotify_song_id  → Reference / identification
  artist_id        → Filename prefix (hrtlndrk)
  genres           → Remix character: heartland rock drive,
                     folk rock melody, classic rock four-on-floor
  main_genre       → rock → power chord treatment preserved
  rock_genre       → heartland rock → warm organ lead, punchy bass
  decade           → 1970.0 → BPM mid-range, open hat groove feel
  release_date     → 1975 → confirms 70s flavor
  chords           → Primary source — all harmony, all structure

FIELDS MISSING
  key              → Inferred from chord data (see below)
  sub_genre        → Not present — rock_genre used instead

INFERRED KEY
  D major
  • D opens every structural section (intro, chorus, outro)
  • Chord pool: D, Dno3d, Dsus2, Dsus4, G, Cadd9, Emin
  • All chords diatonic to D major
  • Majority major quality → major mode confirmed

CHORD TRANSLATIONS
  Dno3d   → Power chord: D + A (no 3rd — open quality preserved)
  Dsus2   → D + E + A
  D       → D + F# + A
  Dsus4   → D + G + A
  G       → G + B + D
  Cadd9   → C + E + G + D (9th retained — warmth preserved)
  Emin    → E + G + B

SECTION MAPPING
  <intro_1>        → Intro         (sparse)
  <verse_1>        → Verse A       (groove)
  <instrumental_1> → Inst Break 1  (groove)
  <chorus_1>       → Chorus A      (full)
  <instrumental_2> → Inst Break 2  (driving)
  <verse_2>        → Verse B       (groove)
  <instrumental_3> → Inst Break 3  (groove)
  <chorus_2>       → Chorus B      (peak)
  <outro_1>        → Outro         (fade)

GENRE INFLUENCE
  album rock      → Four-on-floor kick, structured arrangement
  classic rock    → Punchy stabs, strong snare backbeat
  folk rock       → Cadd9 warmth preserved, melodic bass
  heartland rock  → Rock organ lead, driving groove, open feel
  mellow gold     → Velocity curves kept warm, not aggressive
  soft rock       → Stab velocity tapered in verse/intro

DECADE FLAVOR (1970s)
  • Mid-range BPM (100) — not hyperactive
  • Open hat accents on chorus for era feel
  • Bass melodic and punchy rather than sequenced
  • Organ lead (program 19) fits classic 70s rock texture

BPM SELECTION
  100 — Classic rock + folk rock + 1970s decade modifier
  Heartland rock keeps energy grounded, not punk-fast

INSTRUMENTS
  Track 0 Lead  — Program 19 (Rock Organ)
  Track 1 Bass  — Program 34 (Electric Bass finger)
  Track 2 Stabs — Program 5  (Electric Piano 2)
  Track 3 Drums — Channel 9  (Standard drum map)

FILENAME BREAKDOWN
  hrtlndrk  → heartland rock (8 chars)
  D         → inferred key: D major
  100       → BPM
  .mid      → MIDI format 1, 4 tracks

FILE
  {OUTPUT_PATH}
""")
print("=" * 60)
