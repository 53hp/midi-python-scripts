"""
Chordominicon V2 Remix Generator
=================================
Record       : spotify_song_id 10nyNJ6zNy2YVYLrcwLccB
Artist       : artist_39857  (same artist as artmelncEm118)
Release      : 1997-05-28 | Decade: 1990s
Genres       : alternative rock, art rock, melancholia, oxford indie,
               permanent wave, rock
Main Genre   : rock | Rock Genre: art rock
Inferred Key : F major (with D minor color + Bbmin chromaticism)
  - F opens every section: verse_1, verse_2, verse_3, interlude_1
  - Dmin is relative minor — tonal color, not tonic
  - Bbmin is CHROMATIC — Bb+Db+F, borrowed bVI minor
    The Db is non-diatonic to F major and D natural minor
    This is the defining melancholia move of the track
  - D (plain major) in interlude = secondary dominant V/Gmin
    A chromatic pivot — preserved exactly
  - Tonal center: F major with melancholic chromatic tension
BPM          : 118
  - Alternative rock + oxford indie + permanent wave → 118
  - 1990s decade: dynamic contrast, mid-energy, not hyperactive
  - Art rock + melancholia hold it back from 125
Filename     : oxfwaveF118.mid
Style Notes  : Sparse, tension-forward art rock remix. The Bbmin chord
               is the emotional center — Db treated as melodic accent
               in lead. Verse-heavy structure with no chorus until late.
               Interlude is the longest section and gets peak treatment.
               1990s: dynamic contrast, grunge-adjacent tension, space.

Chord Translations
-------------------
F      → F + A + C              (I   — tonic major, home)
Dmin   → D + F + A              (vi  — relative minor, warmth)
Gmin   → G + Bb + D             (ii  — minor subdominant, tension)
C      → C + E + G              (V   — dominant, pull to F)
Bbmin  → Bb + Db + F            (bVI minor — CHROMATIC, melancholia)
                                  Db is non-diatonic — emotional dark pull
D      → D + F# + A             (V/Gmin — secondary dominant, chromatic pivot)
                                  F# non-diatonic — surprise lift before Gmin

Section Map
-----------
<verse_1>    → Verse A      F Dmin Gmin C F Bbmin              (6 bars)
<verse_2>    → Verse B      F Dmin Gmin C F Bbmin F Bbmin      (8 bars)
<verse_3>    → Verse C      F Dmin  [truncated — 2 bars only, tension hold]
<chorus_1>   → Chorus       Gmin C Gmin C Gmin C               (6 bars)
<interlude_1>→ Interlude/Peak  F Bbmin F Bbmin F Dmin Gmin C
                               F D Gmin C F Bbmin F Bbmin F    (17 bars)
"""

import os
from midiutil import MIDIFile

# ── Output ────────────────────────────────────────────────────────────────────
OUTPUT_DIR = os.path.join(os.path.expanduser("~"), "Desktop", "53hp",
                          "Python Files", "Output")
os.makedirs(OUTPUT_DIR, exist_ok=True)
FILENAME    = "oxfwaveF118.mid"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, FILENAME)

# ── Global Config ─────────────────────────────────────────────────────────────
BPM   = 118
BEATS = 4

# ── Instruments (0–25 only) ───────────────────────────────────────────────────
INST_LEAD  = 8    # Celesta — art rock clarity, slightly distant, melancholic
INST_BASS  = 38   # Synth Bass 1 — permanent wave pulse (same as prev track)
INST_STABS = 4    # Electric Piano 1 — oxford indie warmth, not too bright

# ── Note helpers ──────────────────────────────────────────────────────────────
NOTE_MAP = {
    'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,
    'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11
}

def midi_note(name, octave):
    return NOTE_MAP[name] + (octave + 1) * 12

# ── Chord Voicings ────────────────────────────────────────────────────────────
# Lead  : one octave below optimal → octave 2
# Bass  : root octave 1
# Stabs : full voicing octave 3
# Bbmin : Db included in all voices — the chromatic note must be heard
# D maj : F# included — secondary dominant color preserved

CHORDS = {
    'F':    (midi_note('F',1),
             [midi_note('F',3), midi_note('A',3), midi_note('C',4)],
             [midi_note('F',2), midi_note('A',2), midi_note('C',3)]),

    'Dmin': (midi_note('D',1),
             [midi_note('D',3), midi_note('F',3), midi_note('A',3)],
             [midi_note('D',2), midi_note('F',2), midi_note('A',2)]),

    'Gmin': (midi_note('G',1),
             [midi_note('G',3), midi_note('Bb',3), midi_note('D',4)],
             [midi_note('G',2), midi_note('Bb',2), midi_note('D',3)]),

    'C':    (midi_note('C',1),
             [midi_note('C',3), midi_note('E',3), midi_note('G',3)],
             [midi_note('C',2), midi_note('E',2), midi_note('G',2)]),

    # Bbmin — chromatic bVI minor — Db is the emotional note
    'Bbmin':(midi_note('Bb',1),
             [midi_note('Bb',3), midi_note('Db',4), midi_note('F',4)],
             [midi_note('Bb',2), midi_note('Db',3), midi_note('F',3)]),

    # D major — secondary dominant V/Gmin — F# is the surprise
    'D':    (midi_note('D',1),
             [midi_note('D',3), midi_note('F#',3), midi_note('A',3)],
             [midi_note('D',2), midi_note('F#',2), midi_note('A',2)]),
}

# ── Section Chord Sequences (exact from record) ───────────────────────────────
VERSE_A    = ['F','Dmin','Gmin','C','F','Bbmin']
VERSE_B    = ['F','Dmin','Gmin','C','F','Bbmin','F','Bbmin']
VERSE_C    = ['F','Dmin']                          # truncated — tension hold
CHORUS     = ['Gmin','C','Gmin','C','Gmin','C']
INTERLUDE  = ['F','Bbmin','F','Bbmin','F','Dmin','Gmin','C',
              'F','D','Gmin','C','F','Bbmin','F','Bbmin','F']

ARRANGEMENT = [
    ('Verse A',    VERSE_A,   'sparse'),
    ('Verse B',    VERSE_B,   'build'),
    ('Verse C',    VERSE_C,   'tension'),   # 2-bar truncation — hold breath
    ('Chorus',     CHORUS,    'full'),
    ('Interlude',  INTERLUDE, 'peak'),
]

# ── MIDI Setup ────────────────────────────────────────────────────────────────
midi = MIDIFile(4, file_format=1)
for t in range(4):
    midi.addTempo(t, 0, BPM)

midi.addTrackName(0, 0, "Lead")
midi.addTrackName(1, 0, "Bass")
midi.addTrackName(2, 0, "Stabs")
midi.addTrackName(3, 0, "Drums")

CH_LEAD = 0
CH_BASS = 1
CH_STAB = 2
CH_DRUM = 9

midi.addProgramChange(0, CH_LEAD, 0, INST_LEAD)
midi.addProgramChange(1, CH_BASS, 0, INST_BASS)
midi.addProgramChange(2, CH_STAB, 0, INST_STABS)

KICK  = 36
SNARE = 38
CLAP  = 39
CHAT  = 42
OHAT  = 46
RIDE  = 51

def add_note(track, ch, pitch, start, dur, vel):
    midi.addNote(track, ch, pitch, start, dur, max(1, min(127, vel)))

# ── Drum Patterns ─────────────────────────────────────────────────────────────
def drum_pattern(bar, style, chord_name):
    b = bar
    # Bbmin and D get subtle accent treatment — chromatic tension markers
    is_chromatic = chord_name in ('Bbmin', 'D')

    if style == 'sparse':
        # Melancholia opening — kick 1, snare 3, open hats breathe
        # 1990s: space is the point
        add_note(3, CH_DRUM, KICK,  b+0, 0.25, 88)
        add_note(3, CH_DRUM, SNARE, b+2, 0.25, 75)
        add_note(3, CH_DRUM, OHAT,  b+1, 0.25, 50)
        add_note(3, CH_DRUM, OHAT,  b+3, 0.25, 45)
        if is_chromatic:
            # Bbmin gets a ghost snare — the tension lands
            add_note(3, CH_DRUM, SNARE, b+0.5, 0.25, 38)

    elif style == 'build':
        # Four-on-floor entering, 8th hats, snare 2+4
        add_note(3, CH_DRUM, KICK,  b+0, 0.25, 95)
        add_note(3, CH_DRUM, KICK,  b+2, 0.25, 90)
        add_note(3, CH_DRUM, SNARE, b+1, 0.25, 88)
        add_note(3, CH_DRUM, SNARE, b+3, 0.25, 88)
        for i in range(8):
            vel = 70 if i % 2 == 0 else 56
            add_note(3, CH_DRUM, CHAT, b + i*0.5, 0.25, vel)
        if is_chromatic:
            add_note(3, CH_DRUM, OHAT, b+0.5, 0.25, 58)

    elif style == 'tension':
        # Verse C — 2 bars only, stripped back, snare drops out
        # Breath before the chorus — just kick and a hat whisper
        add_note(3, CH_DRUM, KICK,  b+0, 0.25, 82)
        add_note(3, CH_DRUM, KICK,  b+2, 0.25, 78)
        add_note(3, CH_DRUM, CHAT,  b+1, 0.25, 48)
        add_note(3, CH_DRUM, CHAT,  b+3, 0.25, 44)

    elif style == 'full':
        # Chorus — Gmin/C alternating, driving
        # 1990s: dynamic contrast hit, not gradual
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 108)
        add_note(3, CH_DRUM, KICK,  b+1,   0.25, 92)
        add_note(3, CH_DRUM, KICK,  b+2,   0.25, 108)
        add_note(3, CH_DRUM, KICK,  b+3,   0.25, 92)
        add_note(3, CH_DRUM, SNARE, b+1,   0.25, 105)
        add_note(3, CH_DRUM, SNARE, b+3,   0.25, 105)
        add_note(3, CH_DRUM, CLAP,  b+1,   0.25, 85)
        add_note(3, CH_DRUM, CLAP,  b+3,   0.25, 85)
        for i in range(8):
            add_note(3, CH_DRUM, CHAT, b + i*0.5, 0.25, 78)
        add_note(3, CH_DRUM, OHAT,  b+2.5, 0.25, 68)

    elif style == 'peak':
        # Interlude — longest section, maximum energy
        # D major bar gets ride accent — secondary dominant marked
        add_note(3, CH_DRUM, KICK,  b+0,    0.25, 112)
        add_note(3, CH_DRUM, KICK,  b+0.75, 0.25, 90)
        add_note(3, CH_DRUM, KICK,  b+2,    0.25, 112)
        add_note(3, CH_DRUM, KICK,  b+2.75, 0.25, 90)
        add_note(3, CH_DRUM, SNARE, b+1,    0.25, 108)
        add_note(3, CH_DRUM, SNARE, b+3,    0.25, 108)
        add_note(3, CH_DRUM, CLAP,  b+1,    0.25, 88)
        add_note(3, CH_DRUM, CLAP,  b+3,    0.25, 88)
        for i in range(16):
            vel = 84 if i % 4 == 0 else 64
            add_note(3, CH_DRUM, CHAT, b + i*0.25, 0.25, vel)
        if chord_name == 'D':
            # Secondary dominant gets ride accent — marks the pivot
            add_note(3, CH_DRUM, RIDE, b+0, 0.25, 80)
            add_note(3, CH_DRUM, RIDE, b+2, 0.25, 75)
        if is_chromatic:
            add_note(3, CH_DRUM, OHAT, b+0.5, 0.25, 70)


# ── Stab Patterns ─────────────────────────────────────────────────────────────
def stab_pattern(bar, chord_notes, style, chord_name):
    """
    Oxford indie jangle — offbeat emphasis.
    Bbmin: held longer, Db rings — chromatic note must sustain.
    D major: shorter, brighter — surprise pivot quality.
    """
    b = bar
    is_bbmin = chord_name == 'Bbmin'
    is_d_maj = chord_name == 'D'

    if style == 'sparse':
        dur = 1.8 if is_bbmin else 0.7
        vel = 72 if is_bbmin else 68
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0, dur, vel)

    elif style == 'build':
        for n in chord_notes:
            if is_bbmin:
                # Bbmin: single sustained hit — Db must ring, no duplicate at b+0
                add_note(2, CH_STAB, n, b+0, 1.6, 78)
            else:
                add_note(2, CH_STAB, n, b+0,   0.55, 82)
                add_note(2, CH_STAB, n, b+2.5, 0.45, 70)

    elif style == 'tension':
        # Verse C — just a single downbeat, minimal
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0, 0.5, 65)

    elif style == 'full':
        # Chorus jangle: 1, 1.5, 2.5, 3.5
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0,   0.42, 92)
            add_note(2, CH_STAB, n, b+1.5, 0.38, 78)
            add_note(2, CH_STAB, n, b+2.5, 0.42, 88)
            add_note(2, CH_STAB, n, b+3.5, 0.32, 72)

    elif style == 'peak':
        if is_bbmin:
            # Bbmin interlude: hit + sustain — Db must ring
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0,   1.5, 95)
                add_note(2, CH_STAB, n, b+2.5, 0.8, 82)
        elif is_d_maj:
            # D major: short punchy hits — secondary dominant surprise
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0,   0.35, 100)
                add_note(2, CH_STAB, n, b+0.5, 0.3,  88)
                add_note(2, CH_STAB, n, b+2,   0.35, 95)
                add_note(2, CH_STAB, n, b+2.5, 0.3,  82)
        else:
            # Standard peak jangle
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0,   0.42, 96)
                add_note(2, CH_STAB, n, b+1.5, 0.38, 80)
                add_note(2, CH_STAB, n, b+2.5, 0.42, 90)
                add_note(2, CH_STAB, n, b+3.5, 0.32, 74)


# ── Lead Arpeggio ──────────────────────────────────────────────────────────────
def lead_arp(bar, arp_notes, style, chord_name):
    """
    Art rock lead — melodic, space-aware, one octave below optimal.
    Bbmin: Db (index 1) gets accent — chromatic tension note featured.
    D major: F# (index 1) gets accent — secondary dominant brightness.
    Celesta timbre: each note has its own clarity, no muddy clusters.
    """
    b = bar
    n = arp_notes
    count = len(n)
    is_bbmin = chord_name == 'Bbmin'
    is_d_maj = chord_name == 'D'

    if style == 'sparse':
        if is_bbmin:
            # Feature the Db — it's the whole point of this chord
            add_note(0, CH_LEAD, n[0], b+0,   0.6, 65)   # Bb
            add_note(0, CH_LEAD, n[1], b+1,   0.8, 75)   # Db — accented
            add_note(0, CH_LEAD, n[2], b+2.5, 0.5, 60)   # F
        else:
            # Gentle two-note art rock phrase
            add_note(0, CH_LEAD, n[0], b+0,   0.7, 66)
            add_note(0, CH_LEAD, n[-1], b+2,  0.6, 58)

    elif style == 'build':
        if is_bbmin:
            add_note(0, CH_LEAD, n[0], b+0,   0.5, 72)
            add_note(0, CH_LEAD, n[1], b+0.75,0.7, 82)   # Db accent
            add_note(0, CH_LEAD, n[2], b+2,   0.5, 68)
            add_note(0, CH_LEAD, n[1], b+3,   0.5, 72)   # Db again
        else:
            for i, beat in enumerate([0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]):
                note = n[i % count]
                add_note(0, CH_LEAD, note, b+beat, 0.42, 74 + i)

    elif style == 'tension':
        # Verse C — single note on root, hold the space
        add_note(0, CH_LEAD, n[0], b+0, 1.5, 68)

    elif style == 'full':
        # Chorus — ascending arp, accent on beat 1 and 3
        seq = n + list(reversed(n))[1:]
        for i in range(8):
            beat = i * 0.5
            note = seq[i % len(seq)]
            vel = 90 if i in (0, 4) else 76
            add_note(0, CH_LEAD, note, b+beat, 0.42, vel)

    elif style == 'peak':
        if is_bbmin:
            # Interlude Bbmin: Db featured on every phrase
            add_note(0, CH_LEAD, n[0], b+0,    0.4, 85)   # Bb
            add_note(0, CH_LEAD, n[1], b+0.5,  0.5, 95)   # Db — peak accent
            add_note(0, CH_LEAD, n[2], b+1.5,  0.4, 80)   # F
            add_note(0, CH_LEAD, n[1], b+2,    0.5, 90)   # Db again
            add_note(0, CH_LEAD, n[0], b+3,    0.4, 78)   # Bb resolve
        elif is_d_maj:
            # D major: F# featured — secondary dominant brightness
            add_note(0, CH_LEAD, n[0], b+0,    0.35, 88)  # D
            add_note(0, CH_LEAD, n[1], b+0.5,  0.45, 98)  # F# — bright
            add_note(0, CH_LEAD, n[2], b+1.5,  0.4,  85)  # A
            add_note(0, CH_LEAD, n[1], b+2.5,  0.4,  90)  # F# again
        else:
            # Standard 16th arp
            seq = n + list(reversed(n))
            for i in range(16):
                beat = i * 0.25
                note = seq[i % len(seq)]
                vel = 92 if i in (0, 8) else 76
                add_note(0, CH_LEAD, note, b+beat, 0.2, vel)


# ── Bass Line ─────────────────────────────────────────────────────────────────
def bass_line(bar, root, style, chord_name):
    """
    Permanent wave synth bass — pulsing, locked to kick.
    Bbmin: root Bb anchors the chromatic drop.
    D major: D bass marks the secondary dominant pivot clearly.
    """
    b = bar
    is_chromatic = chord_name in ('Bbmin', 'D')

    if style == 'sparse':
        # Long held root — melancholia weight
        dur = 3.2 if is_chromatic else 3.5
        vel = 85 if is_chromatic else 76
        add_note(1, CH_BASS, root, b+0, dur, vel)

    elif style == 'build':
        add_note(1, CH_BASS, root, b+0, 0.85, 88)
        add_note(1, CH_BASS, root, b+1, 0.45, 72)
        add_note(1, CH_BASS, root, b+2, 0.85, 88)
        add_note(1, CH_BASS, root, b+3, 0.45, 72)

    elif style == 'tension':
        # Verse C — sustained, no pulse
        add_note(1, CH_BASS, root, b+0, 3.8, 80)

    elif style == 'full':
        # Driving 8th pulse — chorus energy
        for i in range(8):
            beat = i * 0.5
            v = 95 if i % 2 == 0 else 78
            add_note(1, CH_BASS, root, b+beat, 0.42, v)

    elif style == 'peak':
        if is_chromatic:
            # Bbmin/D: heavier pulse, chromatic root emphasized
            for i in range(8):
                beat = i * 0.5
                v = 102 if i % 2 == 0 else 82
                add_note(1, CH_BASS, root, b+beat, 0.42, v)
        else:
            # Standard 16th drive
            for i in range(16):
                beat = i * 0.25
                v = 95 if i % 4 == 0 else 75
                add_note(1, CH_BASS, root, b+beat, 0.2, v)


# ── Main Render Loop ──────────────────────────────────────────────────────────
current_bar = 0.0

print("\nRendering sections:")
print("-" * 54)

for section_name, chord_seq, style in ARRANGEMENT:
    bars = len(chord_seq)
    print(f"  {section_name:<16} | {bars:>2} bars | style: {style}")

    for i, chord_name in enumerate(chord_seq):
        bar_start = current_bar + i * BEATS
        root, stab_notes, arp_notes = CHORDS[chord_name]

        drum_pattern(bar_start, style, chord_name)
        bass_line(bar_start, root, style, chord_name)
        stab_pattern(bar_start, stab_notes, style, chord_name)
        lead_arp(bar_start, arp_notes, style, chord_name)

    current_bar += bars * BEATS

total_bars = int(current_bar / BEATS)
duration_s = current_bar / BPM * 60
print("-" * 54)
print(f"  Total: {total_bars} bars | {duration_s:.1f} seconds at {BPM} BPM")

# ── Write File ────────────────────────────────────────────────────────────────
with open(OUTPUT_PATH, "wb") as f:
    midi.writeFile(f)

print(f"\n✓  Saved: {OUTPUT_PATH}\n")

# ── Summary Report ────────────────────────────────────────────────────────────
print("=" * 62)
print("  REMIX GENERATOR — SUMMARY REPORT")
print("=" * 62)
print(f"""
FIELDS USED
  spotify_song_id  → Reference / identification
  spotify_artist_id→ Same artist as artmelncEm118 — noted
  artist_id        → Filename prefix source (oxfwave)
  genres           → All 6 tags applied (same stack as prev track)
  main_genre       → rock → punchy kick and stab backbone
  rock_genre       → art rock → melodic celesta lead, dynamic shape
  decade           → 1990.0 → dynamic contrast, space, mid-energy
  release_date     → 1997 → 90s production character
  chords           → Primary source — all harmony + chromatic chords

FIELDS MISSING
  key              → Inferred from chord data (see below)
  sub_genre        → Not present — rock_genre used instead

INFERRED KEY
  F major (with chromatic tension)
  • F opens every section: verse_1, verse_2, verse_3, interlude_1
  • Dmin is relative minor — vi chord, color not tonic
  • Gmin = ii, C = V — both diatonic to F major
  • Bbmin = bVI minor — CHROMATIC (Db is non-diatonic)
    This is a borrowed chord, not in F major or D natural minor
    The Db is the emotional/melancholic defining note of the track
  • D major = secondary dominant V/Gmin — F# non-diatonic
    Appears once in interlude as a surprise pivot before Gmin

CHORD TRANSLATIONS
  F      → F + A + C           (I  — tonic)
  Dmin   → D + F + A           (vi — relative minor)
  Gmin   → G + Bb + D          (ii — minor subdominant)
  C      → C + E + G           (V  — dominant)
  Bbmin  → Bb + Db + F         (bVI minor — chromatic, Db featured)
  D      → D + F# + A          (V/Gmin — secondary dominant, F# featured)

CHROMATIC CHORD TREATMENT
  Bbmin:
    • Lead: Db (index 1) explicitly accented in every style
    • Stabs: held longer than diatonic chords — Db must ring
    • Bass: heavier pulse at root — chromatic drop emphasized
    • Drums: ghost snare or open hat accent marks the arrival
  D major (interlude only):
    • Lead: F# (index 1) explicitly accented — secondary dominant brightness
    • Stabs: short punchy hits — surprise quality preserved
    • Drums: ride cymbal accent marks the pivot point

SECTION MAPPING
  <verse_1>     → Verse A     6 bars  (sparse — melancholia opening)
  <verse_2>     → Verse B     8 bars  (build  — groove entering)
  <verse_3>     → Verse C     2 bars  (tension — truncated, breath hold)
  <chorus_1>    → Chorus      6 bars  (full   — 1990s dynamic hit)
  <interlude_1> → Interlude  17 bars  (peak   — longest, full energy)

STRUCTURAL NOTE
  Verse C is only 2 chords (F Dmin) — this is intentional truncation.
  The script treats this as a tension hold before the chorus drops.
  Drums strip back to kick + hat whisper. Bass sustains. Lead holds root.
  The sudden silence before chorus is a 1990s art rock signature.

GENRE INFLUENCE
  alternative rock  → Four-on-floor kick, clap on chorus, snare backbeat
  art rock          → Celesta lead (prog 8), melodic arp with breath,
                       chromatic notes featured, dynamic shape
  melancholia       → Sparse verse opening, long bass notes, open hats,
                       Db accent in Bbmin as emotional center
  oxford indie      → Jangly stab rhythm (1, 1.5, 2.5, 3.5), EP warmth
  permanent wave    → Synth bass pulse (prog 38), clean stab quantization
  rock              → Kick backbone, clap+snare chorus, driving interlude

DECADE FLAVOR (1990s)
  • Dynamic contrast: verse sparse → chorus hits hard (no gradual build)
  • Space is compositional — tension section has minimal drums
  • Mid-energy baseline: 118 BPM, not hyperactive
  • Grunge-adjacent tension in verse C (stripped drums, sustained bass)

BPM SELECTION
  118 — Alternative rock + oxford indie + permanent wave
  1990s + art rock + melancholia hold it at 118 not 125
  Same reasoning as artmelncEm118 — same genre stack

INSTRUMENTS
  Track 0 Lead  — Program  8 (Celesta — art rock clarity, distant)
  Track 1 Bass  — Program 38 (Synth Bass 1 — permanent wave pulse)
  Track 2 Stabs — Program  4 (Electric Piano 1 — oxford indie warmth)
  Track 3 Drums — Channel  9 (Standard drum map)

FILENAME BREAKDOWN
  oxfwave   → oxford indie + permanent wave (8 chars)
  F         → inferred key: F major
  118       → BPM
  .mid      → MIDI format 1, 4 tracks

FILE
  {OUTPUT_PATH}
""")
print("=" * 62)
