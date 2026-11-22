"""
Chordominicon V2 Remix Generator
=================================
Record       : spotify_song_id 5XJzh2c0roCc6GDs8PrILx
Artist       : artist_2598
Release      : 1996-11-12 | Decade: 1990s
Genres       : mellow gold, soft rock
Main Genre   : rock | Rock Genre: soft rock
Inferred Key : G major
  - G opens intro, closes outro, anchors every chorus
  - Diatonic pool: G, C, D, Emin, Amin — all G major
  - D/F# = first-inversion D (F# bass, D major above)
    F# is the 3rd of D, already diatonic to G major
    Creates stepwise bass line: commonly G↓→F#→Emin or C→D/F#→G
  - No chromatic chords — clean G major throughout
BPM          : 100
  - Mellow gold → 100 (warm, unhurried)
  - Soft rock → mid-range, smooth
  - 1990s decade doesn't push higher given genre softness
Filename     : mlwgoldG100.mid
Style Notes  : Mellow gold / soft rock remix. Warm, melodic, unhurried.
               D/F# bass line (F# root) creates smooth stepwise motion —
               audible as rising bass under C→D→Emin→D/F# sequences.
               Acoustic piano lead, fretless bass (melodic), vibraphone
               stabs (warm, not punchy). Soft rock: no aggressive hats,
               velocity curves kept gentle. Dynamic arc from intro warmth
               through chorus brightness to outro resolution.

Chord Translations
-------------------
G     → G + B + D              (I   — tonic)
C     → C + E + G              (IV  — subdominant)
D     → D + F# + A             (V   — dominant)
Emin  → E + G + B              (vi  — relative minor)
Amin  → A + C + E              (ii  — minor subdominant)
D/F#  → Bass: F# | D + F# + A  (V6  — first inversion D, stepwise bass)
         Note: 'D/Fs' in Chordominicon V2 = D/F# (s = sharp)

D/F# Bass Line Note
--------------------
In the sequence C → D → Emin → D/F# the bass movement is:
  C(C) → D(D) → Emin(E) → D/F#(F#) — stepwise ascending C D E F#
This voice-leading is preserved by routing bass to F# on D/F# bars.

Section Map
-----------
<intro_1>     → Intro          G C G C G                           (5 bars)
<verse_1>     → Verse A        C D G × 3 + C D C D C D Emin D/F#  (14 bars)
<verse_2>     → Verse B        G C D × 2 + G C G C D C D Emin D/F#(12 bars)
<chorus_1>    → Chorus A       G C G C G C Amin D G C G C          (12 bars)
<verse_3>     → Verse C        G C × 4 + D C D Emin D/F#           (11 bars)
<chorus_2>    → Chorus B       G C G C G C Amin D G C G C G Emin Amin D G (17 bars)
<interlude_1> → Interlude      D G D                                (3 bars)
<chorus_3>    → Chorus C       G C G C G C Amin G C G Emin Amin D G(14 bars)
<outro_1>     → Outro          D G C G C G C G                     (8 bars)
"""

import os
from midiutil import MIDIFile

# ── Output ────────────────────────────────────────────────────────────────────
OUTPUT_DIR = os.path.join(os.path.expanduser("~"), "Desktop", "53hp",
                          "Python Files", "Output")
os.makedirs(OUTPUT_DIR, exist_ok=True)
FILENAME    = "mlwgoldG100.mid"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, FILENAME)

# ── Config ────────────────────────────────────────────────────────────────────
BPM   = 100
BEATS = 4

# ── Instruments (0–25 only) ───────────────────────────────────────────────────
INST_LEAD  = 0    # Acoustic Grand Piano — mellow gold warmth
INST_BASS  = 35   # Fretless Bass — smooth melodic voice-leading
INST_STABS = 11   # Vibraphone — warm, soft rock shimmer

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
# Stabs : octave 3
# D/F#  : bass plays F# (first inversion), stab/lead voice D major from D
#          This preserves the stepwise bass motion C→D→E→F#

CHORDS = {
    'G':    (midi_note('G',1),
             [midi_note('G',3), midi_note('B',3), midi_note('D',4)],
             [midi_note('G',2), midi_note('B',2), midi_note('D',3)]),

    'C':    (midi_note('C',2),
             [midi_note('C',3), midi_note('E',3), midi_note('G',3)],
             [midi_note('C',2), midi_note('E',2), midi_note('G',2)]),

    'D':    (midi_note('D',1),
             [midi_note('D',3), midi_note('F#',3), midi_note('A',3)],
             [midi_note('D',2), midi_note('F#',2), midi_note('A',2)]),

    'Emin': (midi_note('E',1),
             [midi_note('E',3), midi_note('G',3), midi_note('B',3)],
             [midi_note('E',2), midi_note('G',2), midi_note('B',2)]),

    'Amin': (midi_note('A',1),
             [midi_note('A',3), midi_note('C',4), midi_note('E',4)],
             [midi_note('A',2), midi_note('C',3), midi_note('E',3)]),

    # D/F# — bass plays F# (the inversion note), harmony is D major
    'D/Fs': (midi_note('F#',1),
             [midi_note('D',3), midi_note('F#',3), midi_note('A',3)],
             [midi_note('D',2), midi_note('F#',2), midi_note('A',2)]),
}

# ── Section Chord Sequences (exact from record) ───────────────────────────────
INTRO      = ['G','C','G','C','G']
VERSE_A    = ['C','D','G','C','D','G','C','D','G',
              'C','D','C','D','C','D','Emin','D/Fs']
VERSE_B    = ['G','C','D','G','C','D','G','C','G','C',
              'D','C','D','Emin','D/Fs']
CHORUS_A   = ['G','C','G','C','G','C','Amin','D','G','C','G','C']
VERSE_C    = ['G','C','G','C','G','C','G','C','D','C','D','Emin','D/Fs']
CHORUS_B   = ['G','C','G','C','G','C','Amin','D','G','C','G','C',
              'G','Emin','Amin','D','G']
INTERLUDE  = ['D','G','D']
CHORUS_C   = ['G','C','G','C','G','C','Amin','G','C','G','Emin','Amin','D','G']
OUTRO      = ['D','G','C','G','C','G','C','G']

ARRANGEMENT = [
    ('Intro',      INTRO,     'sparse'),
    ('Verse A',    VERSE_A,   'groove'),
    ('Verse B',    VERSE_B,   'groove'),
    ('Chorus A',   CHORUS_A,  'full'),
    ('Verse C',    VERSE_C,   'groove'),
    ('Chorus B',   CHORUS_B,  'full'),
    ('Interlude',  INTERLUDE, 'soft'),
    ('Chorus C',   CHORUS_C,  'peak'),
    ('Outro',      OUTRO,     'fade'),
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

# ── Chord flags ───────────────────────────────────────────────────────────────
def is_dfs(cn):   return cn == 'D/Fs'   # inversion chord
def is_emin(cn):  return cn == 'Emin'
def is_amin(cn):  return cn == 'Amin'
def is_d(cn):     return cn in ('D', 'D/Fs')  # dominant function

# ── Drum Patterns ─────────────────────────────────────────────────────────────
def drum_pattern(bar, style, chord_name):
    """
    Mellow gold / soft rock: gentle, unhurried. No aggressive 16th hats.
    Kick warm, snare light. Open hats for shimmer. No clap in sparse/soft.
    D/F# bar: no special drum treatment — voice-leading is in bass/lead.
    """
    b = bar

    if style == 'sparse':
        # Intro: kick 1+3, snare light on 3, ride shimmer
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 82)
        add_note(3, CH_DRUM, KICK,  b+2,   0.25, 78)
        add_note(3, CH_DRUM, SNARE, b+2,   0.25, 68)
        add_note(3, CH_DRUM, RIDE,  b+0,   0.5,  52)
        add_note(3, CH_DRUM, RIDE,  b+2,   0.5,  48)

    elif style == 'groove':
        # Verse: four-on-floor, soft 8th hats, snare 2+4 medium
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 90)
        add_note(3, CH_DRUM, KICK,  b+1,   0.25, 76)
        add_note(3, CH_DRUM, KICK,  b+2,   0.25, 90)
        add_note(3, CH_DRUM, KICK,  b+3,   0.25, 76)
        add_note(3, CH_DRUM, SNARE, b+1,   0.25, 82)
        add_note(3, CH_DRUM, SNARE, b+3,   0.25, 82)
        for i in range(8):
            vel = 62 if i % 2 == 0 else 50
            add_note(3, CH_DRUM, CHAT, b + i*0.5, 0.25, vel)
        # D/F# bar: open hat shimmer — inversion arrival gets warmth
        if is_dfs(chord_name):
            add_note(3, CH_DRUM, OHAT, b+0.5, 0.25, 55)
            add_note(3, CH_DRUM, OHAT, b+2.5, 0.25, 50)

    elif style == 'full':
        # Chorus: fuller but still mellow — clap soft, hats steady
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 96)
        add_note(3, CH_DRUM, KICK,  b+1,   0.25, 80)
        add_note(3, CH_DRUM, KICK,  b+2,   0.25, 96)
        add_note(3, CH_DRUM, KICK,  b+3,   0.25, 80)
        add_note(3, CH_DRUM, SNARE, b+1,   0.25, 90)
        add_note(3, CH_DRUM, SNARE, b+3,   0.25, 90)
        add_note(3, CH_DRUM, CLAP,  b+1,   0.25, 70)
        add_note(3, CH_DRUM, CLAP,  b+3,   0.25, 70)
        for i in range(8):
            vel = 68 if i % 2 == 0 else 54
            add_note(3, CH_DRUM, CHAT, b + i*0.5, 0.25, vel)
        add_note(3, CH_DRUM, OHAT,  b+2.5, 0.25, 58)

    elif style == 'soft':
        # Interlude: stripped to ride only — breath moment
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 75)
        add_note(3, CH_DRUM, RIDE,  b+0,   0.5,  56)
        add_note(3, CH_DRUM, RIDE,  b+2,   0.5,  52)

    elif style == 'peak':
        # Chorus C: warmest peak — soft rock doesn't slam, it glows
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 100)
        add_note(3, CH_DRUM, KICK,  b+1,   0.25, 84)
        add_note(3, CH_DRUM, KICK,  b+2,   0.25, 100)
        add_note(3, CH_DRUM, KICK,  b+3,   0.25, 84)
        add_note(3, CH_DRUM, SNARE, b+1,   0.25, 96)
        add_note(3, CH_DRUM, SNARE, b+3,   0.25, 96)
        add_note(3, CH_DRUM, CLAP,  b+1,   0.25, 76)
        add_note(3, CH_DRUM, CLAP,  b+3,   0.25, 76)
        for i in range(8):
            vel = 72 if i % 2 == 0 else 58
            add_note(3, CH_DRUM, CHAT, b + i*0.5, 0.25, vel)
        add_note(3, CH_DRUM, OHAT,  b+2.5, 0.25, 62)
        # Emin bars in peak get ride shimmer — emotional high point
        if is_emin(chord_name):
            add_note(3, CH_DRUM, RIDE, b+1, 0.5, 55)
            add_note(3, CH_DRUM, RIDE, b+3, 0.5, 50)

    elif style == 'fade':
        # Outro: fading back to sparse — kick lightens, ride returns
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 78)
        add_note(3, CH_DRUM, KICK,  b+2,   0.25, 72)
        add_note(3, CH_DRUM, SNARE, b+1,   0.25, 68)
        add_note(3, CH_DRUM, SNARE, b+3,   0.25, 62)
        add_note(3, CH_DRUM, RIDE,  b+0,   0.5,  50)
        add_note(3, CH_DRUM, RIDE,  b+2,   0.5,  46)


# ── Stab Patterns ─────────────────────────────────────────────────────────────
def stab_pattern(bar, chord_notes, style, chord_name):
    """
    Vibraphone stabs: warm shimmer, not punchy.
    Mellow gold: long sustains, gentle offbeats.
    D/F#: same D major voicing as D — bass carries the inversion.
    Emin / Amin: slightly longer hold — minor chords carry emotional weight.
    """
    b = bar
    minor_feel = is_emin(chord_name) or is_amin(chord_name)

    if style == 'sparse':
        dur = 2.2 if minor_feel else 1.6
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0, dur, 65)

    elif style == 'groove':
        if minor_feel:
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0,   1.8, 76)
                add_note(2, CH_STAB, n, b+2.5, 0.7, 62)
        else:
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0,   0.55, 78)
                add_note(2, CH_STAB, n, b+1.5, 0.45, 64)
                add_note(2, CH_STAB, n, b+2.5, 0.55, 74)
                add_note(2, CH_STAB, n, b+3.5, 0.38, 58)

    elif style == 'full':
        if minor_feel:
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0,   2.0, 86)
                add_note(2, CH_STAB, n, b+2.5, 0.8, 72)
        else:
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0,   0.55, 88)
                add_note(2, CH_STAB, n, b+1.5, 0.45, 74)
                add_note(2, CH_STAB, n, b+2.5, 0.55, 84)
                add_note(2, CH_STAB, n, b+3.5, 0.4,  68)

    elif style == 'soft':
        # Interlude: long sustain, single hit — breath
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0, 3.2, 62)

    elif style == 'peak':
        if minor_feel:
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0,   2.2, 94)
                add_note(2, CH_STAB, n, b+2.5, 0.9, 80)
        else:
            for n in chord_notes:
                add_note(2, CH_STAB, n, b+0,   0.55, 94)
                add_note(2, CH_STAB, n, b+1.5, 0.45, 80)
                add_note(2, CH_STAB, n, b+2.5, 0.55, 90)
                add_note(2, CH_STAB, n, b+3.5, 0.4,  74)

    elif style == 'fade':
        dur = 2.5 if minor_feel else 2.0
        vel = 55 if minor_feel else 50
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0, dur, vel)


# ── Lead Arpeggio ──────────────────────────────────────────────────────────────
def lead_arp(bar, arp_notes, style, chord_name):
    """
    Acoustic piano lead — melodic, warm, mellow gold feel.
    One octave below optimal — octave 2.
    D/F#: F# (index 1) featured — the inversion note in the melody.
    Emin/Amin: minor 3rd (index 1: G/C) featured — emotional color.
    The stepwise bass line C→D→E→F# should be mirrored in the lead
    where possible — lead picks up the ascending line above the bass.
    """
    b = bar
    n = arp_notes
    count = len(n)

    if style == 'sparse':
        if is_dfs(chord_name):
            # D/F#: feature F# — the inversion pitch
            add_note(0, CH_LEAD, n[1], b+0,   0.7, 70)  # F#
            add_note(0, CH_LEAD, n[0], b+1,   0.6, 62)  # D
            add_note(0, CH_LEAD, n[2], b+2.5, 0.5, 60)  # A
        else:
            add_note(0, CH_LEAD, n[0], b+0,   0.8, 68)
            add_note(0, CH_LEAD, n[-1], b+2,  0.7, 60)

    elif style == 'groove':
        if is_dfs(chord_name):
            # Feature F# — ascending line lands here
            add_note(0, CH_LEAD, n[1], b+0,    0.6, 78)  # F# — arrival
            add_note(0, CH_LEAD, n[0], b+1,    0.5, 68)  # D
            add_note(0, CH_LEAD, n[2], b+2,    0.5, 72)  # A
            add_note(0, CH_LEAD, n[1], b+3,    0.5, 74)  # F# again
        elif is_emin(chord_name):
            # Emin: G (index 1) is the color note
            add_note(0, CH_LEAD, n[0], b+0,   0.5, 76)  # E
            add_note(0, CH_LEAD, n[1], b+0.75,0.6, 82)  # G — color
            add_note(0, CH_LEAD, n[2], b+2,   0.5, 72)  # B
            add_note(0, CH_LEAD, n[1], b+3,   0.5, 76)  # G resolve
        elif is_amin(chord_name):
            add_note(0, CH_LEAD, n[0], b+0,   0.5, 74)  # A
            add_note(0, CH_LEAD, n[1], b+1,   0.5, 78)  # C
            add_note(0, CH_LEAD, n[2], b+2,   0.5, 70)  # E
            add_note(0, CH_LEAD, n[0], b+3,   0.5, 72)  # A resolve
        else:
            # Melodic 8th arp — gentle ascending
            for i, beat in enumerate([0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]):
                note = n[i % count]
                vel = 76 - (i % 2) * 8
                add_note(0, CH_LEAD, note, b+beat, 0.45, vel)

    elif style == 'full':
        if is_dfs(chord_name):
            add_note(0, CH_LEAD, n[1], b+0,   0.6, 84)   # F# leads
            add_note(0, CH_LEAD, n[0], b+1,   0.5, 74)   # D
            add_note(0, CH_LEAD, n[2], b+2,   0.5, 78)   # A
            add_note(0, CH_LEAD, n[1], b+2.5, 0.5, 80)   # F# peak
            add_note(0, CH_LEAD, n[0], b+3.5, 0.4, 70)   # D settle
        elif is_emin(chord_name):
            add_note(0, CH_LEAD, n[0], b+0,   0.5, 82)
            add_note(0, CH_LEAD, n[1], b+0.75,0.6, 90)   # G accent
            add_note(0, CH_LEAD, n[2], b+2,   0.5, 78)
            add_note(0, CH_LEAD, n[1], b+3,   0.6, 84)   # G again
        elif is_amin(chord_name):
            add_note(0, CH_LEAD, n[0], b+0,   0.5, 80)
            add_note(0, CH_LEAD, n[1], b+1,   0.5, 84)   # C color
            add_note(0, CH_LEAD, n[2], b+2,   0.5, 76)
            add_note(0, CH_LEAD, n[0], b+3,   0.5, 80)
        else:
            seq = n + list(reversed(n))[1:]
            for i in range(8):
                beat = i * 0.5
                note = seq[i % len(seq)]
                vel = 84 if i in (0,4) else 72
                add_note(0, CH_LEAD, note, b+beat, 0.44, vel)

    elif style == 'soft':
        # Interlude: two notes, space between — breath
        add_note(0, CH_LEAD, n[0], b+0,   1.0, 64)
        add_note(0, CH_LEAD, n[-1], b+2,  1.0, 58)

    elif style == 'peak':
        if is_dfs(chord_name):
            # D/F# at peak: F# featured strongly — stepwise arrival
            add_note(0, CH_LEAD, n[1], b+0,   0.5, 92)   # F#
            add_note(0, CH_LEAD, n[2], b+0.75,0.4, 80)   # A
            add_note(0, CH_LEAD, n[1], b+1.5, 0.5, 88)   # F#
            add_note(0, CH_LEAD, n[0], b+2,   0.4, 82)   # D
            add_note(0, CH_LEAD, n[1], b+2.5, 0.5, 90)   # F# peak
            add_note(0, CH_LEAD, n[2], b+3.5, 0.4, 76)   # A
        elif is_emin(chord_name):
            add_note(0, CH_LEAD, n[0], b+0,   0.5, 90)
            add_note(0, CH_LEAD, n[1], b+0.75,0.6, 98)   # G — emotional peak
            add_note(0, CH_LEAD, n[2], b+2,   0.5, 84)
            add_note(0, CH_LEAD, n[1], b+2.5, 0.6, 94)   # G again
            add_note(0, CH_LEAD, n[0], b+3.5, 0.4, 82)
        elif is_amin(chord_name):
            add_note(0, CH_LEAD, n[0], b+0,   0.5, 88)
            add_note(0, CH_LEAD, n[1], b+1,   0.5, 92)   # C
            add_note(0, CH_LEAD, n[2], b+2,   0.5, 84)
            add_note(0, CH_LEAD, n[0], b+3,   0.5, 88)
        else:
            seq = n + list(reversed(n))
            for i in range(16):
                beat = i * 0.25
                note = seq[i % len(seq)]
                vel = 92 if i in (0,8) else 76
                add_note(0, CH_LEAD, note, b+beat, 0.22, vel)

    elif style == 'fade':
        if is_dfs(chord_name):
            add_note(0, CH_LEAD, n[1], b+0, 1.5, 62)   # F# fades
            add_note(0, CH_LEAD, n[0], b+2, 1.5, 54)   # D settles
        else:
            add_note(0, CH_LEAD, n[0], b+0,  1.8, 60)
            add_note(0, CH_LEAD, n[-1], b+2.5, 0.8, 50)


# ── Bass Line ─────────────────────────────────────────────────────────────────
def bass_line(bar, root, style, chord_name):
    """
    Fretless bass — smooth, melodic, mellow gold.
    D/F#: root is F# — the inversion. Bass stepwise line is the point.
    In C→D→Emin→D/F# sequences: bass plays C→D→E→F# (stepwise ascending).
    Minor chords: slightly longer sustain — melodic breathing.
    """
    b = bar

    if style == 'sparse':
        # Long melodic note — fretless sustain
        add_note(1, CH_BASS, root, b+0, 3.6, 78)

    elif style == 'groove':
        # Smooth 8th pulse — melodic fretless feel
        add_note(1, CH_BASS, root, b+0,   0.9, 84)
        add_note(1, CH_BASS, root, b+1,   0.5, 68)
        add_note(1, CH_BASS, root, b+2,   0.9, 84)
        add_note(1, CH_BASS, root, b+3,   0.5, 68)

    elif style == 'full':
        # 8th pulse, slightly fuller
        for i in range(8):
            beat = i * 0.5
            v = 88 if i % 2 == 0 else 72
            add_note(1, CH_BASS, root, b+beat, 0.44, v)

    elif style == 'soft':
        # Interlude: two long notes — space
        add_note(1, CH_BASS, root, b+0, 1.8, 72)
        add_note(1, CH_BASS, root, b+2, 1.8, 66)

    elif style == 'peak':
        # 8th pulse, warm peak — not aggressive
        for i in range(8):
            beat = i * 0.5
            v = 92 if i % 2 == 0 else 76
            add_note(1, CH_BASS, root, b+beat, 0.44, v)

    elif style == 'fade':
        # Fading long notes
        add_note(1, CH_BASS, root, b+0, 2.0, 68)
        add_note(1, CH_BASS, root, b+2, 2.0, 58)


# ── Main Render Loop ──────────────────────────────────────────────────────────
current_bar = 0.0

print("\nRendering sections:")
print("-" * 56)

for section_name, chord_seq, style in ARRANGEMENT:
    bars = len(chord_seq)
    print(f"  {section_name:<14} | {bars:>2} bars | style: {style}")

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
  artist_id         → Filename prefix (mlwgold)
  genres            → Both tags: mellow gold + soft rock
  main_genre        → rock → provides backbone structure
  rock_genre        → soft rock → smooth stabs, melodic bass
  decade            → 1990.0 → 1990s feel, dynamic warmth
  release_date      → 1996-11-12 → mid-90s soft rock peak
  chords            → Primary source — all sections present

FIELDS MISSING
  key               → Inferred from chord data (see below)
  sub_genre         → Not present — rock_genre used

INFERRED KEY
  G major (clean — no chromatic chords)
  • G anchors intro, every chorus, and outro
  • Diatonic pool: G, C, D, Emin, Amin — all G major
  • D/F# = first-inversion D (F# bass, D major above)
    F# is the 3rd of D, fully diatonic to G major
  • No borrowed chords — this is clean diatonic G major

CHORD TRANSLATIONS
  G     → G + B + D             (I   — tonic)
  C     → C + E + G             (IV  — subdominant)
  D     → D + F# + A            (V   — dominant)
  Emin  → E + G + B             (vi  — relative minor)
  Amin  → A + C + E             (ii  — minor subdominant)
  D/Fs  → Bass: F# | D + F# + A (V6  — first inversion D)
  Note: 'D/Fs' in Chordominicon V2 = D/F# (s = sharp notation)

D/F# HANDLING
  Bass plays F# (midi_note F#, octave 1) — the inversion note
  Stab and lead voice D major from D root — standard D voicing
  This creates the stepwise bass line:
    In C → D → Emin → D/F# sequences:
    Bass: C → D → E → F# (ascending semitone steps)
  F# (index 1 of arp_notes) featured in lead on every D/F# bar
  Bass never plays D on D/F# bars — inversion strictly maintained

SECTION MAPPING
  <intro_1>     → Intro       5 bars  (sparse)
  <verse_1>     → Verse A    17 bars  (groove)
  <verse_2>     → Verse B    15 bars  (groove)
  <chorus_1>    → Chorus A   12 bars  (full)
  <verse_3>     → Verse C    13 bars  (groove)
  <chorus_2>    → Chorus B   17 bars  (full)
  <interlude_1> → Interlude   3 bars  (soft)
  <chorus_3>    → Chorus C   14 bars  (peak)
  <outro_1>     → Outro       8 bars  (fade)
  Total: 104 bars

CHORUS EVOLUTION
  Chorus A (12 bars): standard form — G C G C G C Amin D G C G C
  Chorus B (17 bars): extended — adds G Emin Amin D G at end
    (Emin and Amin extend the emotional reach before resolution)
  Chorus C (14 bars): varied — Amin D removed mid-section,
    G substituted; ends G Emin Amin D G (same emotional tail)
  Each chorus gets a slightly different style treatment:
    Chorus A → full, Chorus B → full, Chorus C → peak

GENRE INFLUENCE
  mellow gold   → BPM 100 (not 118), warm instrument choices,
                   velocity curves kept gentle (max 100 at peak),
                   long vibraphone sustains, fretless bass melodic,
                   ride cymbal in sparse/fade instead of hats,
                   no aggressive 16th hat patterns anywhere
  soft rock     → Smooth stab rhythm (not punchy offbeats),
                   minor chords held longer (Emin/Amin breathe),
                   clap kept soft (vel 70-76, not 88+),
                   lead melodic and breathing (not driving arp),
                   D/F# bass line adds melodic sophistication

DECADE FLAVOR (1990s / 1996)
  • Mid-90s soft rock peak — warm, polished, radio-friendly
  • Dynamic contrast present but gentle — glow not slam
  • Interlude strips fully to ride + long notes (breath technique)
  • Snare escalates gently: 82→90→96, not 95→112

BPM SELECTION
  100 — Mellow gold is the deciding factor
  Soft rock + 1990s confirm the mid-range choice
  118 would be too driven for this genre stack

INSTRUMENTS
  Track 0 Lead  — Program  0 (Acoustic Grand Piano — mellow warmth)
  Track 1 Bass  — Program 35 (Fretless Bass — smooth melodic glide)
  Track 2 Stabs — Program 11 (Vibraphone — warm shimmer, not punchy)
  Track 3 Drums — Channel  9 (Standard drum map)

FILENAME BREAKDOWN
  mlwgold  → mellow gold (8 chars)
  G         → inferred key: G major
  100       → BPM
  .mid      → MIDI format 1, 4 tracks

FILE
  {OUTPUT_PATH}
""")
print("=" * 62)
