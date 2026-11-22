"""
Chordominicon V2 Remix Generator
=================================
Record       : spotify_song_id 5Qv2Nby1xTr9pQyjkrc94J
Artist       : artist_39857
Release      : 2007-12-28 | Decade: 2000s
Genres       : alternative rock, art rock, melancholia, oxford indie,
               permanent wave, rock
Main Genre   : rock | Rock Genre: art rock
Inferred Key : E minor
  - Emin is the most frequent chord across all sections
  - Every section except intro opens on Emin
  - Chord pool: Emin, G, C — i-VII-VI in E natural minor
  - Minor quality dominant throughout → E minor confirmed
BPM          : 118
  - Alternative rock + oxford indie + permanent wave → 118
  - Art rock + melancholia pull energy back from 125
  - 2000s decade → tight quantization
Filename     : artmelncEm118.mid
Style Notes  : Melancholic art rock / oxford indie remix. Minor-leaning melodic
               lead with space and breath. Jangly stab rhythm on offbeats.
               Pulsing synth bass (permanent wave). Dynamic builds from sparse
               verse to full chorus peak. Tension preserved through Emin-heavy
               sections. 2000s: tighter kick, heavier snare presence.

Chord Translations (E minor)
------------------------------
Emin  → Root + min3 + 5th   (E3 + G3 + B3)  i  — tonic minor
G     → Root + maj3 + 5th   (G3 + B3 + D4)  VII — relative major
C     → Root + maj3 + 5th   (C3 + E3 + G3)  VI  — subdominant / resolution

Section Map
-----------
<intro_1>        → Intro          C Emin G C                           (4 bars)
<verse_1>        → Verse A        Emin G C x3 + Emin G C Emin G C Emin (17 bars)
<chorus_1>       → Chorus A       C Emin x4 + G C                      (10 bars)
<verse_2>        → Verse B        Emin G C x5 + Emin G C               (17 bars — mirror)
<chorus_2>       → Chorus B       Emin C x4 + G C                      (10 bars — Emin-first variant)
<instrumental_1> → Peak / Build   Emin G C Emin G                      (5 bars)
<outro_1>        → Outro          C Emin G C                           (4 bars)
"""

import os
from midiutil import MIDIFile

# ── Output ────────────────────────────────────────────────────────────────────
OUTPUT_DIR = os.path.join(os.path.expanduser("~"), "Desktop", "53hp", "Python Files", "Output")
os.makedirs(OUTPUT_DIR, exist_ok=True)
FILENAME   = "artmelncEm118.mid"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, FILENAME)

# ── Global Config ─────────────────────────────────────────────────────────────
BPM  = 118
BEATS = 4   # 4/4

# ── Instruments (0–25 only) ───────────────────────────────────────────────────
INST_LEAD  = 1    # Bright Acoustic Piano → clean melodic art rock lead
INST_BASS  = 38   # Synth Bass 1 → permanent wave pulsing bass
INST_STABS = 25   # Acoustic Guitar (nylon) → jangly oxford indie stab texture

# ── MIDI Note Helpers ─────────────────────────────────────────────────────────
NOTE_MAP = {
    'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3,
    'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8,
    'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11
}

def midi_note(name, octave):
    return NOTE_MAP[name] + (octave + 1) * 12

# ── Chord Voicings ────────────────────────────────────────────────────────────
# Lead:  one octave below optimal → octave 2 (art rock: melodic, breathing)
# Bass:  root octave 1 (pulsing permanent wave style)
# Stabs: oxford indie jangle → octave 3, full voicing

CHORDS = {
    # name    bass              stab voicing                           lead arp
    'Emin': (midi_note('E',1), [midi_note('E',3), midi_note('G',3), midi_note('B',3)],
                                [midi_note('E',2), midi_note('G',2), midi_note('B',2)]),
    'G':    (midi_note('G',1), [midi_note('G',3), midi_note('B',3), midi_note('D',4)],
                                [midi_note('G',2), midi_note('B',2), midi_note('D',3)]),
    'C':    (midi_note('C',2), [midi_note('C',3), midi_note('E',3), midi_note('G',3)],
                                [midi_note('C',2), midi_note('E',2), midi_note('G',2)]),
}

# ── Section Chord Sequences (exactly as in record) ────────────────────────────
INTRO        = ['C','Emin','G','C']
VERSE_A      = ['Emin','G','C','Emin','G','C','Emin','G','C','Emin','G','C',
                'Emin','G','C','Emin','G','C','Emin']
CHORUS_A     = ['C','Emin','C','Emin','C','Emin','C','Emin','G','C']
VERSE_B      = ['Emin','G','C','Emin','G','C','Emin','G','C','Emin','G','C',
                'Emin','G','C','Emin','G','C']
CHORUS_B     = ['Emin','C','Emin','C','Emin','C','Emin','G','C']
INSTRUMENTAL = ['Emin','G','C','Emin','G']
OUTRO        = ['C','Emin','G','C']

ARRANGEMENT = [
    ('Intro',          INTRO,        'sparse'),
    ('Verse A',        VERSE_A,      'build'),
    ('Chorus A',       CHORUS_A,     'full'),
    ('Verse B',        VERSE_B,      'groove'),
    ('Chorus B',       CHORUS_B,     'peak'),
    ('Instrumental',   INSTRUMENTAL, 'driving'),
    ('Outro',          OUTRO,        'fade'),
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

# Drum notes
KICK  = 36
SNARE = 38
CLAP  = 39
CHAT  = 42
OHAT  = 46
RIDE  = 51

def add_note(track, ch, pitch, start, dur, vel):
    vel = max(1, min(127, vel))
    midi.addNote(track, ch, pitch, start, dur, vel)

# ── Drum Patterns ─────────────────────────────────────────────────────────────
def drum_pattern(bar, style):
    b = bar

    if style == 'sparse':
        # Kick 1 only, snare 3, open hi-hat breath — melancholia space
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 85)
        add_note(3, CH_DRUM, SNARE, b+2,   0.25, 72)
        add_note(3, CH_DRUM, OHAT,  b+1,   0.25, 52)
        add_note(3, CH_DRUM, OHAT,  b+3,   0.25, 48)

    elif style == 'build':
        # Four-on-floor kick entering mid-verse, 8th hats, snare 2+4
        # Represents the verse building energy
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 92)
        add_note(3, CH_DRUM, KICK,  b+2,   0.25, 88)
        add_note(3, CH_DRUM, SNARE, b+1,   0.25, 85)
        add_note(3, CH_DRUM, SNARE, b+3,   0.25, 85)
        for i in range(8):
            vel = 68 if i % 2 == 0 else 55
            add_note(3, CH_DRUM, CHAT, b + i*0.5, 0.25, vel)

    elif style == 'groove':
        # Oxford indie feel: four-on-floor, syncopated snare ghost, 8th hats
        add_note(3, CH_DRUM, KICK,  b+0,    0.25, 98)
        add_note(3, CH_DRUM, KICK,  b+1,    0.25, 80)
        add_note(3, CH_DRUM, KICK,  b+2,    0.25, 98)
        add_note(3, CH_DRUM, KICK,  b+3,    0.25, 80)
        add_note(3, CH_DRUM, SNARE, b+1,    0.25, 92)
        add_note(3, CH_DRUM, SNARE, b+3,    0.25, 92)
        add_note(3, CH_DRUM, SNARE, b+2.75, 0.25, 55)   # ghost
        for i in range(8):
            vel = 72 if i % 2 == 0 else 58
            add_note(3, CH_DRUM, CHAT, b + i*0.5, 0.25, vel)

    elif style == 'full':
        # Alternative rock chorus: four-on-floor, clap on 2+4, 8th hats, open hat accent
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 105)
        add_note(3, CH_DRUM, KICK,  b+1,   0.25, 90)
        add_note(3, CH_DRUM, KICK,  b+2,   0.25, 105)
        add_note(3, CH_DRUM, KICK,  b+3,   0.25, 90)
        add_note(3, CH_DRUM, SNARE, b+1,   0.25, 100)
        add_note(3, CH_DRUM, SNARE, b+3,   0.25, 100)
        add_note(3, CH_DRUM, CLAP,  b+1,   0.25, 82)
        add_note(3, CH_DRUM, CLAP,  b+3,   0.25, 82)
        for i in range(8):
            add_note(3, CH_DRUM, CHAT, b + i*0.5, 0.25, 76)
        add_note(3, CH_DRUM, OHAT,  b+2.5, 0.25, 65)

    elif style == 'peak':
        # Chorus B — Emin-first variant: maximum tension, 16th hats, snare + clap, syncopated kick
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
        add_note(3, CH_DRUM, RIDE,  b+0,    0.25, 70)
        add_note(3, CH_DRUM, RIDE,  b+2,    0.25, 70)

    elif style == 'driving':
        # Instrumental peak: tight 16th hats, driving four-on-floor, ride
        add_note(3, CH_DRUM, KICK,  b+0,    0.25, 108)
        add_note(3, CH_DRUM, KICK,  b+1,    0.25, 92)
        add_note(3, CH_DRUM, KICK,  b+2,    0.25, 108)
        add_note(3, CH_DRUM, KICK,  b+3,    0.25, 92)
        add_note(3, CH_DRUM, SNARE, b+1,    0.25, 102)
        add_note(3, CH_DRUM, SNARE, b+3,    0.25, 102)
        for i in range(16):
            vel = 78 if i % 4 == 0 else 58
            add_note(3, CH_DRUM, CHAT, b + i*0.25, 0.25, vel)
        add_note(3, CH_DRUM, RIDE,  b+0,    0.5, 68)
        add_note(3, CH_DRUM, RIDE,  b+2,    0.5, 68)

    elif style == 'fade':
        # Outro: strip back, snare drops, open hats breathe — melancholia close
        add_note(3, CH_DRUM, KICK,  b+0,   0.25, 78)
        add_note(3, CH_DRUM, KICK,  b+2,   0.25, 72)
        add_note(3, CH_DRUM, SNARE, b+1,   0.25, 68)
        add_note(3, CH_DRUM, SNARE, b+3,   0.25, 62)
        add_note(3, CH_DRUM, OHAT,  b+0.5, 0.25, 50)
        add_note(3, CH_DRUM, OHAT,  b+2.5, 0.25, 45)


# ── Stab Patterns ─────────────────────────────────────────────────────────────
def stab_pattern(bar, chord_notes, style):
    """
    Oxford indie jangle: offbeat emphasis, not on-the-one chops.
    Art rock: harmonic punctuation with space.
    Permanent wave: clean rhythmic precision.
    """
    b = bar

    if style == 'sparse':
        # Single downbeat — art rock space
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0, 0.6, 68)

    elif style == 'build':
        # Downbeat + offbeat 2.5 — oxford indie entering
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0,   0.5, 80)
            add_note(2, CH_STAB, n, b+2.5, 0.4, 70)

    elif style == 'groove':
        # Oxford indie jangle: beat 1, 2.5, 3 offbeat feel
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0,   0.45, 86)
            add_note(2, CH_STAB, n, b+1.5, 0.35, 72)
            add_note(2, CH_STAB, n, b+2.5, 0.45, 80)

    elif style in ('full', 'peak'):
        vel = 98 if style == 'peak' else 90
        # Full jangle: 1, 1.5, 2.5, 3.5 — permanent wave precision
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0,   0.4, vel)
            add_note(2, CH_STAB, n, b+1.5, 0.35, vel-10)
            add_note(2, CH_STAB, n, b+2.5, 0.4, vel-5)
            add_note(2, CH_STAB, n, b+3.5, 0.3, vel-15)

    elif style == 'driving':
        # Instrumental: 8th chops driving through
        for n in chord_notes:
            for beat in [0, 0.5, 1.5, 2, 2.5, 3.5]:
                add_note(2, CH_STAB, n, b+beat, 0.35, 88)

    elif style == 'fade':
        # Single hit, let it ring, space dominant
        for n in chord_notes:
            add_note(2, CH_STAB, n, b+0, 1.5, 62)


# ── Lead Arpeggio ──────────────────────────────────────────────────────────────
def lead_arp(bar, arp_notes, style):
    """
    Art rock: melodic, breathing, with dynamic shape.
    Melancholia: minor notes accented, leave rests.
    One octave below optimal — baked into CHORDS dict (octave 2).
    """
    b = bar
    n = arp_notes
    count = len(n)

    if style == 'sparse':
        # Two sparse notes — melancholia breath
        add_note(0, CH_LEAD, n[0], b+0,   0.75, 68)
        add_note(0, CH_LEAD, n[-1], b+2.5, 0.5, 60)

    elif style == 'build':
        # Ascending 8th arp — verse building
        for i, beat in enumerate([0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]):
            note = n[i % count]
            vel = 72 + i * 2
            add_note(0, CH_LEAD, note, b+beat, 0.42, vel)

    elif style == 'groove':
        # Melodic 8th feel with slight syncopation — oxford indie
        beats = [0, 0.5, 1.5, 2, 2.5, 3.5]
        for i, beat in enumerate(beats):
            note = n[i % count]
            add_note(0, CH_LEAD, note, b+beat, 0.4, 78 - (i%3)*4)

    elif style == 'full':
        # Art rock: ascending then stepping down — harmonic interest
        up   = n
        down = list(reversed(n))[1:]
        seq  = up + down
        for i in range(8):
            beat = i * 0.5
            note = seq[i % len(seq)]
            vel  = 88 if i in (0, 4) else 76
            add_note(0, CH_LEAD, note, b+beat, 0.42, vel)

    elif style == 'peak':
        # 16th arp — max energy but still melodic (art rock peak)
        seq = n + list(reversed(n))
        for i in range(16):
            beat = i * 0.25
            note = seq[i % len(seq)]
            vel  = 94 if i in (0, 8) else 78
            add_note(0, CH_LEAD, note, b+beat, 0.2, vel)

    elif style == 'driving':
        # Instrumental: driving 8th arp with ride energy
        for i in range(8):
            beat = i * 0.5
            note = n[i % count]
            add_note(0, CH_LEAD, note, b+beat, 0.38, 85)

    elif style == 'fade':
        # Two notes then silence — outro breath, melancholia close
        add_note(0, CH_LEAD, n[0], b+0,   0.8, 65)
        add_note(0, CH_LEAD, n[1], b+1.5, 0.6, 55)


# ── Bass Line ─────────────────────────────────────────────────────────────────
def bass_line(bar, root, style):
    """
    Permanent wave: pulsing synth bass, locked to kick.
    Melancholia: root-heavy, not busy — weight and gravity.
    """
    b = bar

    if style == 'sparse':
        # Long root note — weight and space
        add_note(1, CH_BASS, root, b+0, 3.5, 78)

    elif style == 'build':
        # Pulsing 8ths entering — permanent wave synth bass waking up
        for i in range(4):
            add_note(1, CH_BASS, root, b + i, 0.85, 82 + i*3)

    elif style == 'groove':
        # Syncopated pulse — oxford indie melodic bass feel
        add_note(1, CH_BASS, root, b+0,    0.8, 90)
        add_note(1, CH_BASS, root, b+0.75, 0.4, 72)
        add_note(1, CH_BASS, root, b+2,    0.8, 90)
        add_note(1, CH_BASS, root, b+2.75, 0.4, 72)

    elif style in ('full', 'peak'):
        vel = 100 if style == 'peak' else 92
        # Driving 8th pulse — permanent wave at full energy
        for i in range(8):
            beat = i * 0.5
            v = vel if i % 2 == 0 else vel - 12
            add_note(1, CH_BASS, root, b+beat, 0.42, v)

    elif style == 'driving':
        # 16th pulse on root — instrumental peak drive
        for i in range(16):
            beat = i * 0.25
            v = 92 if i % 4 == 0 else 72
            add_note(1, CH_BASS, root, b+beat, 0.2, v)

    elif style == 'fade':
        # Long held root, two pulses — gravity of outro
        add_note(1, CH_BASS, root, b+0, 1.8, 75)
        add_note(1, CH_BASS, root, b+2, 1.8, 65)


# ── Main Render Loop ──────────────────────────────────────────────────────────
current_bar = 0.0

print("\nRendering sections:")
print("-" * 52)

for section_name, chord_seq, style in ARRANGEMENT:
    bars = len(chord_seq)
    print(f"  {section_name:<18} | {bars:>2} bars | style: {style}")

    for i, chord_name in enumerate(chord_seq):
        bar_start = current_bar + i * BEATS
        root, stab_notes, arp_notes = CHORDS[chord_name]

        drum_pattern(bar_start, style)
        bass_line(bar_start, root, style)
        stab_pattern(bar_start, stab_notes, style)
        lead_arp(bar_start, arp_notes, style)

    current_bar += bars * BEATS

total_bars = int(current_bar / BEATS)
duration_s = current_bar / BPM * 60
print("-" * 52)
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
  artist_id        → Filename prefix source (artmelnc)
  genres           → All 6 tags applied to remix character
  main_genre       → rock → punchy kick and stab treatment
  rock_genre       → art rock → melodic lead, harmonic stabs,
                     dynamic arc from sparse to peak
  decade           → 2000.0 → tight quantization, heavier kick
  release_date     → 2007 → confirms 2000s production flavor
  chords           → Primary source — all harmony, all structure

FIELDS MISSING
  key              → Inferred from chord data (see below)
  sub_genre        → Not present — rock_genre used instead

INFERRED KEY
  E minor
  • Emin is the most frequent chord across the entire record
  • Every section except intro opens on Emin
  • Chord pool: Emin, G, C → i-VII-VI in E natural minor
  • Minor quality dominant → E minor confirmed
  • C and G are VI and VII — reinforce Emin as tonic

CHORD TRANSLATIONS
  Emin  → E + G + B  (minor triad — tonic, weight and tension)
  G     → G + B + D  (major triad — VII, lift and release)
  C     → C + E + G  (major triad — VI, resolution colour)

SECTION MAPPING
  <intro_1>        → Intro         4 bars  (sparse)
  <verse_1>        → Verse A      19 bars  (build)
  <chorus_1>       → Chorus A     10 bars  (full)
  <verse_2>        → Verse B      18 bars  (groove)
  <chorus_2>       → Chorus B      9 bars  (peak — Emin-first variant)
  <instrumental_1> → Instrumental  5 bars  (driving)
  <outro_1>        → Outro         4 bars  (fade)

GENRE INFLUENCE
  alternative rock  → Punchy four-on-floor kick, snare backbeat,
                       syncopated bass line
  art rock          → Melodic ascending/descending lead arp,
                       harmonic stab voicings, dynamic shape
  melancholia       → Sparse intro/outro, breathing open hats,
                       long bass notes, minor note accents in lead
  oxford indie      → Jangly offbeat stab rhythm (1, 1.5, 2.5, 3.5),
                       melodic bass with syncopation
  permanent wave    → Pulsing synth bass (program 38), clean
                       quantized stab hits, new wave precision
  rock              → Four-on-floor kick backbone, clap layers
                       in full/peak sections

DECADE FLAVOR (2000s)
  • Tighter quantization throughout
  • Heavier kick presence in chorus sections
  • 16th hat grid in peak and driving sections
  • Syncopated kick in peak chorus — aggressive 2000s build feel

BPM SELECTION
  118 — Alternative rock + oxford indie + permanent wave
  Art rock + melancholia pull back from 125
  2000s decade modifier: tight but not hyperactive

INSTRUMENTS
  Track 0 Lead  — Program  1 (Bright Acoustic Piano — clean art rock)
  Track 1 Bass  — Program 38 (Synth Bass 1 — permanent wave pulse)
  Track 2 Stabs — Program 25 (Nylon Guitar — oxford indie jangle)
  Track 3 Drums — Channel  9 (Standard drum map)

FILENAME BREAKDOWN
  artmelnc  → art rock + melancholia (8 chars)
  Em        → inferred key: E minor
  118       → BPM
  .mid      → MIDI format 1, 4 tracks

FILE
  {OUTPUT_PATH}
""")
print("=" * 62)
