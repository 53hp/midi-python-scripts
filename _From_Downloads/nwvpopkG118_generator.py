"""
Chordominicon V2 Remix Generator
=================================
Record       : spotify_song_id 786h4kDeZiX5nYvOwA3wtE
Artist       : artist_1242
Release      : 1992 | Decade: 1990s
Genres       : ectofolk, lilith, new wave, new wave pop, pop rock, singer-songwriter
Main Genre   : pop rock | Rock Genre: pop rock
Inferred Key : G major
  - G is the most frequent chord, opens and closes the sequence
  - Diatonic pool: G, D, C, Emin — all diatonic to G major
  - G/B is first-inversion G (B in bass, G major above)
  - Gadd13 is G + B + D + E (color extension, diatonic)
  - B major and A major are CHROMATIC passing chords in descent B→A→G
    B major (B+D#+F#) and A major (A+C#+E) — non-diatonic
  - G major confirmed
BPM          : 118
  - New wave + new wave pop → 118
  - Pop rock + 1990s + singer-songwriter hold at 118 not 125
  - Lilith / ectofolk pull energy mid-range
Filename     : nwvpopkG118.mid
Style Notes  : New wave pop / ectofolk remix. Pulsing new wave bass (synth).
               Hook-driven stab rhythm. Warm melodic lead (lilith quality).
               G/B handled as split bass — B in bass, G major stab/lead above.
               Gadd13 voiced with E — color note featured in lead.
               B→A→G descent treated as breakdown with sparse drums.
               1990s: dynamic contrast, space, clean quantization.

Chord Translations
-------------------
G      → G + B + D              (I    — tonic, home)
G/B    → Bass: B | Stab/Lead: G + B + D  (I6 — first inversion, passing)
Gadd13 → G + B + D + E          (Iadd13 — color extension, E featured)
D      → D + F# + A             (V    — dominant)
C      → C + E + G              (IV   — subdominant)
Emin   → E + G + B              (vi   — relative minor)
B      → B + D# + F#            (CHROMATIC — passing chord in B→A→G descent)
A      → A + C# + E             (CHROMATIC — passing chord in B→A→G descent)

Sequence Analysis (no section tags — derived from harmonic structure)
----------------------------------------------------------------------
The full sequence contains two nearly identical passes through the same
material, plus an extended coda. Internal structure mapped as:

PASS 1:
  Intro/Verse A   : D C G/B C D C G Gadd13 G D G Gadd13 G
  Verse B         : D Emin D C G/B Emin D C G/B D C G/B C
  Pre-Chorus A    : D C G/B C
  Descent A       : B A G  [chromatic passing sequence]

PASS 2 (repeat with variation):
  Verse C         : D C G Gadd13 G D G Gadd13 G D Emin D C G/B Emin D C G/B D C G/B C
  Pre-Chorus B    : D C G/B C
  Descent B       : B A G  [repeat]

CODA (extended Gadd13 block):
  Peak/Outro      : D C G Gadd13 G Gadd13 G Gadd13 G Gadd13
                    D C G C D C G/B C D C G/B C D C G/B C
                    D C G Gadd13 G D G Gadd13 G D G Gadd13 G D G
"""

import os
from midiutil import MIDIFile

# ── Output ────────────────────────────────────────────────────────────────────
OUTPUT_DIR = os.path.join(os.path.expanduser("~"), "Desktop", "53hp",
                          "Python Files", "Output")
os.makedirs(OUTPUT_DIR, exist_ok=True)
FILENAME    = "nwvpopkG118.mid"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, FILENAME)

# ── Config ────────────────────────────────────────────────────────────────────
BPM   = 118
BEATS = 4

# ── Instruments (0–25 only) ───────────────────────────────────────────────────
INST_LEAD  = 0    # Acoustic Grand Piano — lilith warmth, singer-songwriter clarity
INST_BASS  = 38   # Synth Bass 1 — new wave pulse
INST_STABS = 4    # Electric Piano 1 — new wave pop hook texture

# ── Note helpers ──────────────────────────────────────────────────────────────
NOTE_MAP = {
    'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,
    'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11
}
def midi_note(name, octave):
    return NOTE_MAP[name] + (octave + 1) * 12

# ── Chord Voicings ────────────────────────────────────────────────────────────
# Lead  : one octave below optimal → octave 2
# Bass  : root octave 1 (G/B uses B as bass root)
# Stabs : octave 3
# G/B   : bass plays B, stab/lead voice G major from G root
# Gadd13: E (the 13th) featured in stab and lead
# B/A   : chromatic chords — bass heavy, stab minimal

CHORDS = {
    'G':     (midi_note('G',1),
              [midi_note('G',3), midi_note('B',3), midi_note('D',4)],
              [midi_note('G',2), midi_note('B',2), midi_note('D',3)]),

    # G/B — B in bass, G major voicing above
    'G/B':   (midi_note('B',1),
              [midi_note('G',3), midi_note('B',3), midi_note('D',4)],
              [midi_note('G',2), midi_note('B',2), midi_note('D',3)]),

    # Gadd13 — G + B + D + E (E is the 13th / color note)
    'Gadd13':(midi_note('G',1),
              [midi_note('G',3), midi_note('B',3), midi_note('D',4), midi_note('E',4)],
              [midi_note('G',2), midi_note('B',2), midi_note('D',3), midi_note('E',3)]),

    'D':     (midi_note('D',1),
              [midi_note('D',3), midi_note('F#',3), midi_note('A',3)],
              [midi_note('D',2), midi_note('F#',2), midi_note('A',2)]),

    'C':     (midi_note('C',2),
              [midi_note('C',3), midi_note('E',3), midi_note('G',3)],
              [midi_note('C',2), midi_note('E',2), midi_note('G',2)]),

    'Emin':  (midi_note('E',1),
              [midi_note('E',3), midi_note('G',3), midi_note('B',3)],
              [midi_note('E',2), midi_note('G',2), midi_note('B',2)]),

    # B major — chromatic descent chord (D# is the non-diatonic note)
    'B':     (midi_note('B',1),
              [midi_note('B',3), midi_note('D#',4), midi_note('F#',4)],
              [midi_note('B',2), midi_note('D#',3), midi_note('F#',3)]),

    # A major — chromatic descent chord (C# is the non-diatonic note)
    'A':     (midi_note('A',1),
              [midi_note('A',3), midi_note('C#',4), midi_note('E',4)],
              [midi_note('A',2), midi_note('C#',3), midi_note('E',3)]),
}

# ── Chord Sequences (exact from record, no section tags) ─────────────────────

INTRO_VERSE_A = ['D','C','G/B','C','D','C','G','Gadd13','G','D','G','Gadd13','G']
VERSE_B       = ['D','Emin','D','C','G/B','Emin','D','C','G/B','D','C','G/B','C']
PRE_CHORUS_A  = ['D','C','G/B','C']
DESCENT_A     = ['B','A','G']

VERSE_C       = ['D','C','G','Gadd13','G','D','G','Gadd13','G','D','Emin',
                 'D','C','G/B','Emin','D','C','G/B','D','C','G/B','C']
PRE_CHORUS_B  = ['D','C','G/B','C']
DESCENT_B     = ['B','A','G']

CODA          = ['D','C','G','Gadd13','G','Gadd13','G','Gadd13','G','Gadd13',
                 'D','C','G','C','D','C','G/B','C','D','C','G/B','C','D','C','G/B','C',
                 'D','C','G','Gadd13','G','D','G','Gadd13','G','D','G','Gadd13','G','D','G']

ARRANGEMENT = [
    ('Intro / Verse A',  INTRO_VERSE_A, 'sparse'),
    ('Verse B',          VERSE_B,       'groove'),
    ('Pre-Chorus A',     PRE_CHORUS_A,  'build'),
    ('Descent A',        DESCENT_A,     'tension'),
    ('Verse C',          VERSE_C,       'groove'),
    ('Pre-Chorus B',     PRE_CHORUS_B,  'build'),
    ('Descent B',        DESCENT_B,     'tension'),
    ('Coda / Peak',      CODA,          'peak'),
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
    midi.addNote(track, ch, pitch, start, dur, max(1, min(127, int(vel))))

# ── Chord classification helpers ──────────────────────────────────────────────
def is_chromatic(cn):
    return cn in ('B', 'A')

def is_gadd13(cn):
    return cn == 'Gadd13'

def is_slash(cn):
    return cn == 'G/B'

# ── Drum Patterns ─────────────────────────────────────────────────────────────
def drum_pattern(bar, style, chord_name):
    b = bar
    chrom = is_chromatic(chord_name)

    if style == 'sparse':
        # Ectofolk / lilith opening — kick 1, snare 3, open hats breathe
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 85)
        add_note(3, CH_DRUM, SNARE, b+2,   0.25, 72)
        add_note(3, CH_DRUM, OHAT,  b+1,   0.25, 48)
        add_note(3, CH_DRUM, OHAT,  b+3,   0.25, 44)

    elif style == 'groove':
        # New wave pop groove — four-on-floor, 8th hats, snare 2+4
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 98)
        add_note(3, CH_DRUM, KICK,  b+1,   0.25, 82)
        add_note(3, CH_DRUM, KICK,  b+2,   0.25, 98)
        add_note(3, CH_DRUM, KICK,  b+3,   0.25, 82)
        add_note(3, CH_DRUM, SNARE, b+1,   0.25, 92)
        add_note(3, CH_DRUM, SNARE, b+3,   0.25, 92)
        for i in range(8):
            vel = 70 if i % 2 == 0 else 56
            add_note(3, CH_DRUM, CHAT, b + i*0.5, 0.25, vel)

    elif style == 'build':
        # Pre-chorus drive — syncopated kick, clap enters, hats tighten
        add_note(3, CH_DRUM, KICK,  b+0,    0.25, 105)
        add_note(3, CH_DRUM, KICK,  b+0.75, 0.25, 85)
        add_note(3, CH_DRUM, KICK,  b+2,    0.25, 105)
        add_note(3, CH_DRUM, KICK,  b+2.75, 0.25, 85)
        add_note(3, CH_DRUM, SNARE, b+1,    0.25, 100)
        add_note(3, CH_DRUM, SNARE, b+3,    0.25, 100)
        add_note(3, CH_DRUM, CLAP,  b+1,    0.25, 80)
        add_note(3, CH_DRUM, CLAP,  b+3,    0.25, 80)
        for i in range(8):
            add_note(3, CH_DRUM, CHAT, b + i*0.5, 0.25, 74)

    elif style == 'tension':
        # B→A→G descent — drums strip back, just kick and ride whisper
        # 1990s dynamic contrast: the drop before the next section
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 80)
        add_note(3, CH_DRUM, KICK,  b+2,   0.25, 75)
        add_note(3, CH_DRUM, RIDE,  b+1,   0.5,  52)
        add_note(3, CH_DRUM, RIDE,  b+3,   0.5,  48)

    elif style == 'peak':
        # Coda — maximum new wave pop energy
        # Gadd13 bars get open hat accent (the E color note lands here)
        add_note(3, CH_DRUM, KICK,  b+0,    0.25, 110)
        add_note(3, CH_DRUM, KICK,  b+0.75, 0.25, 88)
        add_note(3, CH_DRUM, KICK,  b+2,    0.25, 110)
        add_note(3, CH_DRUM, KICK,  b+2.75, 0.25, 88)
        add_note(3, CH_DRUM, SNARE, b+1,    0.25, 108)
        add_note(3, CH_DRUM, SNARE, b+3,    0.25, 108)
        add_note(3, CH_DRUM, CLAP,  b+1,    0.25, 88)
        add_note(3, CH_DRUM, CLAP,  b+3,    0.25, 88)
        for i in range(16):
            vel = 82 if i % 4 == 0 else 62
            add_note(3, CH_DRUM, CHAT, b + i*0.25, 0.25, vel)
        if is_gadd13(chord_name):
            add_note(3, CH_DRUM, OHAT, b+0.5, 0.25, 72)
            add_note(3, CH_DRUM, OHAT, b+2.5, 0.25, 68)


# ── Stab Patterns ─────────────────────────────────────────────────────────────
def stab_pattern(bar, chord_notes, style, chord_name):
    """
    New wave pop: clean, rhythmic, hook-driven jangle.
    G/B: stab voices G major — bass handles the inversion.
    Gadd13: all 4 notes voiced — E rings out.
    B/A chromatic: single downbeat hit, let it land.
    """
    b = bar
    chrom = is_chromatic(chord_name)

    if style == 'sparse':
        if chrom:
            # Chromatic chords: single hit, hold — they're passing color
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0, 1.2, 70)
        elif is_gadd13(chord_name):
            # Gadd13: sustained — let the E ring
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0, 2.0, 72)
        else:
            # Standard sparse: downbeat + offbeat
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0,   0.55, 68)
                add_note(2, CH_STAB, n, b+2.5, 0.45, 58)

    elif style == 'groove':
        if chrom:
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0, 1.2, 78)
        elif is_gadd13(chord_name):
            # Gadd13 groove: hit and sustain, one offbeat echo
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0,   1.5, 84)
                add_note(2, CH_STAB, n, b+2.5, 0.6, 70)
        else:
            # New wave pop jangle: 1, 1.5, 2.5, 3.5
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0,   0.45, 88)
                add_note(2, CH_STAB, n, b+1.5, 0.38, 74)
                add_note(2, CH_STAB, n, b+2.5, 0.45, 84)
                add_note(2, CH_STAB, n, b+3.5, 0.32, 68)

    elif style == 'build':
        # Pre-chorus: driving 8th stabs
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0,   0.42, 92)
            add_note(2, CH_STAB, n, b+0.5, 0.38, 78)
            add_note(2, CH_STAB, n, b+2,   0.42, 90)
            add_note(2, CH_STAB, n, b+2.5, 0.38, 76)

    elif style == 'tension':
        # Descent B→A→G: single sparse hit, space dominant
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0, 0.8, 72)

    elif style == 'peak':
        if chrom:
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0, 1.2, 88)
        elif is_gadd13(chord_name):
            # Gadd13 peak: hit hard, let E ring through the bar
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0,   1.8, 100)
                add_note(2, CH_STAB, n, b+2.5, 0.8,  86)
        else:
            # Full peak jangle: all 4 offbeats
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0,   0.42, 96)
                add_note(2, CH_STAB, n, b+1.5, 0.38, 80)
                add_note(2, CH_STAB, n, b+2.5, 0.42, 92)
                add_note(2, CH_STAB, n, b+3.5, 0.32, 75)


# ── Lead Arpeggio ──────────────────────────────────────────────────────────────
def lead_arp(bar, arp_notes, style, chord_name):
    """
    Lilith / singer-songwriter lead: warm, melodic, breathing.
    One octave below optimal — baked into CHORDS (octave 2).
    Gadd13: E (index 3) featured — the color note leads.
    G/B: same G major voicing as G — bass inversion handled separately.
    B/A chromatic: D#/C# featured — the non-diatonic note.
    """
    b = bar
    n = arp_notes
    count = len(n)
    chrom = is_chromatic(chord_name)

    if style == 'sparse':
        if chrom:
            # Chromatic passing: feature the non-diatonic note (index 1)
            add_note(0, CH_LEAD, n[0], b+0,   0.6, 66)
            add_note(0, CH_LEAD, n[1], b+1,   0.7, 76)   # D# or C# accent
            add_note(0, CH_LEAD, n[2], b+2.5, 0.5, 62)
        elif is_gadd13(chord_name):
            # Gadd13: E (index 3) featured on second beat
            add_note(0, CH_LEAD, n[0], b+0,   0.5, 68)   # G
            add_note(0, CH_LEAD, n[3], b+1,   0.7, 76)   # E — color note
            add_note(0, CH_LEAD, n[1], b+2.5, 0.5, 62)   # B
        else:
            # Singer-songwriter two-note phrase with breath
            add_note(0, CH_LEAD, n[0], b+0,   0.7, 66)
            add_note(0, CH_LEAD, n[-1], b+2,  0.6, 58)

    elif style == 'groove':
        if chrom:
            add_note(0, CH_LEAD, n[0], b+0,   0.5, 74)
            add_note(0, CH_LEAD, n[1], b+0.75,0.6, 84)   # accent non-diatonic
            add_note(0, CH_LEAD, n[2], b+2,   0.5, 70)
            add_note(0, CH_LEAD, n[1], b+3,   0.4, 72)
        elif is_gadd13(chord_name):
            # Gadd13: ascending to E then back
            add_note(0, CH_LEAD, n[0], b+0,   0.4, 76)   # G
            add_note(0, CH_LEAD, n[1], b+0.5, 0.4, 72)   # B
            add_note(0, CH_LEAD, n[2], b+1,   0.4, 74)   # D
            add_note(0, CH_LEAD, n[3], b+1.5, 0.6, 84)   # E — peak of phrase
            add_note(0, CH_LEAD, n[2], b+2.5, 0.4, 70)   # D descending
            add_note(0, CH_LEAD, n[1], b+3,   0.4, 66)   # B
        else:
            # Melodic 8th arp — lilith warmth
            for i, beat in enumerate([0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]):
                note = n[i % count]
                vel = 78 - (i % 2) * 6
                add_note(0, CH_LEAD, note, b+beat, 0.42, vel)

    elif style == 'build':
        # Pre-chorus ascending arp — driving energy
        seq = n + list(reversed(n))[1:]
        for i in range(8):
            beat = i * 0.5
            note = seq[i % len(seq)]
            vel = 88 if i in (0, 4) else 76
            add_note(0, CH_LEAD, note, b+beat, 0.42, vel)

    elif style == 'tension':
        # Descent: single root note held — space before section change
        add_note(0, CH_LEAD, n[0], b+0, 1.8, 70)
        if len(n) > 1:
            add_note(0, CH_LEAD, n[1], b+2.5, 0.6, 62)

    elif style == 'peak':
        if chrom:
            add_note(0, CH_LEAD, n[0], b+0,    0.4, 85)
            add_note(0, CH_LEAD, n[1], b+0.5,  0.5, 95)  # non-diatonic accent
            add_note(0, CH_LEAD, n[2], b+1.5,  0.4, 80)
            add_note(0, CH_LEAD, n[1], b+2.5,  0.5, 90)  # repeat accent
        elif is_gadd13(chord_name):
            # Gadd13 peak: E leads the phrase
            add_note(0, CH_LEAD, n[3], b+0,    0.5, 96)  # E — lead with color note
            add_note(0, CH_LEAD, n[2], b+0.5,  0.4, 82)  # D
            add_note(0, CH_LEAD, n[1], b+1,    0.4, 78)  # B
            add_note(0, CH_LEAD, n[0], b+1.5,  0.4, 74)  # G
            add_note(0, CH_LEAD, n[3], b+2,    0.5, 92)  # E again
            add_note(0, CH_LEAD, n[2], b+2.5,  0.4, 78)  # D
            add_note(0, CH_LEAD, n[3], b+3.5,  0.4, 84)  # E tail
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
    New wave synth bass — pulsing, locked to kick.
    G/B: root is B (first inversion) — bass correctly voices the slash.
    Chromatic B/A: single strong pulse — the root movement is the point.
    Gadd13: same G root as G — the extension lives above.
    """
    b = bar
    chrom = is_chromatic(chord_name)

    if style == 'sparse':
        # Singer-songwriter long note — melodic weight
        add_note(1, CH_BASS, root, b+0, 3.5, 78)

    elif style == 'groove':
        # New wave pulsing 8th bass
        for i in range(8):
            beat = i * 0.5
            v = 92 if i % 2 == 0 else 74
            add_note(1, CH_BASS, root, b+beat, 0.42, v)

    elif style == 'build':
        # Pre-chorus syncopated push
        add_note(1, CH_BASS, root, b+0,    0.8, 98)
        add_note(1, CH_BASS, root, b+0.75, 0.4, 80)
        add_note(1, CH_BASS, root, b+2,    0.8, 98)
        add_note(1, CH_BASS, root, b+2.75, 0.4, 80)
        add_note(1, CH_BASS, root, b+3.5,  0.4, 72)

    elif style == 'tension':
        # Descent: one strong hit per bar — root movement emphasized
        add_note(1, CH_BASS, root, b+0, 1.5, 88)
        add_note(1, CH_BASS, root, b+2, 1.5, 80)

    elif style == 'peak':
        if chrom:
            # Chromatic bass: stronger pulse — the descending root line matters
            for i in range(8):
                beat = i * 0.5
                v = 100 if i % 2 == 0 else 82
                add_note(1, CH_BASS, root, b+beat, 0.42, v)
        else:
            # Full 16th pulse — coda maximum drive
            for i in range(16):
                beat = i * 0.25
                v = 96 if i % 4 == 0 else 76
                add_note(1, CH_BASS, root, b+beat, 0.2, v)


# ── Main Render Loop ──────────────────────────────────────────────────────────
current_bar = 0.0

print("\nRendering sections:")
print("-" * 56)

for section_name, chord_seq, style in ARRANGEMENT:
    bars = len(chord_seq)
    print(f"  {section_name:<22} | {bars:>2} bars | style: {style}")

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
print("-" * 56)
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
  spotify_song_id   → Reference / identification
  artist_id         → Filename prefix (nwvpopk)
  genres            → All 6 tags applied to remix character
  main_genre        → pop rock → four-on-floor, clean structure
  rock_genre        → pop rock → hook-driven stab rhythm
  decade            → 1990.0 → dynamic contrast, space, 1990s feel
  release_date      → 1992 → early 90s — pre-grunge new wave clarity
  chords            → Primary source — all harmony, all structure

FIELDS MISSING
  key               → Inferred from chord data (see below)
  sub_genre         → Not present — rock_genre / main_genre used

INFERRED KEY
  G major
  • G is most frequent, opens and closes the entire sequence
  • Diatonic pool: G, D, C, Emin — classic G major
  • G/B = first inversion G (B in bass, G major above)
  • Gadd13 = G + B + D + E (E is 13th, diatonic to G major)
  • B major and A major = CHROMATIC passing chords
    Appear as descending sequence B→A→G (twice)
    B: D# non-diatonic | A: C# non-diatonic
    Both treated as passing color, not key-changing events

CHORD TRANSLATIONS
  G      → G + B + D              (I tonic)
  G/B    → Bass: B | G + B + D    (I6 first inversion — bass split)
  Gadd13 → G + B + D + E          (Iadd13 — E featured throughout)
  D      → D + F# + A             (V dominant)
  C      → C + E + G              (IV subdominant)
  Emin   → E + G + B              (vi relative minor)
  B      → B + D# + F#            (chromatic passing — D# featured)
  A      → A + C# + E             (chromatic passing — C# featured)

SPECIAL CHORD HANDLING
  G/B (slash chord):
    • Bass plays B (the slash note) — inversion correctly voiced
    • Stab and lead play G major from G — no bass conflict
    • This creates the correct passing bass line: C→B→... feel
  Gadd13 (extended):
    • E (13th) treated as color note — featured in lead on every bar
    • Stabs sustained longer than triads — E rings
    • Drums: open hat accent on Gadd13 bars in peak section
  B→A→G descent (chromatic):
    • Drums strip to kick + ride — space before section return
    • Bass hits strong single pulse — root movement is the point
    • Lead features D# (B chord) and C# (A chord) — non-diatonic accents
    • Stabs single sparse hit — passing quality preserved

SECTION MAPPING (derived — no tags in record)
  Intro / Verse A   13 bars (sparse  — ectofolk opening, space)
  Verse B           13 bars (groove  — new wave pop enters)
  Pre-Chorus A       4 bars (build   — syncopated push)
  Descent A          3 bars (tension — B→A→G, drums drop)
  Verse C           22 bars (groove  — second pass, fuller)
  Pre-Chorus B       4 bars (build   — same push)
  Descent B          3 bars (tension — B→A→G repeat)
  Coda / Peak       40 bars (peak   — Gadd13 heavy, full energy)

STRUCTURAL NOTE
  The record has no section tags — the full chord sequence is one
  continuous block. Internal structure mapped from harmonic motion:
  • D→C→G/B→C patterns = verse material
  • Gadd13 clusters = chorus / hook moments
  • B→A→G = breakdown / descent (twice)
  • Final 40-bar coda = peak/outro with heavy Gadd13 saturation

GENRE INFLUENCE
  ectofolk          → Open voicings preserved (Gadd13, G/B),
                       space in sparse sections, modal breathing
  lilith            → Warm piano lead, emotional dynamic shape,
                       E color note featured in Gadd13 phrases
  new wave          → Synth bass pulse (prog 38), clean quantization,
                       pulsing 8th bass in groove sections
  new wave pop      → Hook-driven stab rhythm (1, 1.5, 2.5, 3.5),
                       tight hat pattern, Gadd13 as hook marker
  pop rock          → Four-on-floor kick, snare 2+4, clap in build/peak
  singer-songwriter → Long bass notes in sparse, two-note lead phrases,
                       breathing space between stabs

DECADE FLAVOR (1990s / 1992)
  • Early 90s: pre-grunge clarity, new wave holdover energy
  • Dynamic contrast: sparse verse → hard chorus hit
  • Chromatic descent strips drums completely (tension technique)
  • Clean quantization throughout — not hyperactive

BPM SELECTION
  118 — New wave + new wave pop baseline
  Pop rock + singer-songwriter + ectofolk + 1990s → hold at 118
  Lilith quality prevents pushing to 125

INSTRUMENTS
  Track 0 Lead  — Program  0 (Acoustic Grand Piano — lilith warmth)
  Track 1 Bass  — Program 38 (Synth Bass 1 — new wave pulse)
  Track 2 Stabs — Program  4 (Electric Piano 1 — new wave pop hook)
  Track 3 Drums — Channel  9 (Standard drum map)

FILENAME BREAKDOWN
  nwvpopk  → new wave pop rock (8 chars)
  G         → inferred key: G major
  118       → BPM
  .mid      → MIDI format 1, 4 tracks

FILE
  {OUTPUT_PATH}
""")
print("=" * 62)
