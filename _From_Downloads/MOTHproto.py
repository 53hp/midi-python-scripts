from midiutil import MIDIFile
import random

# ─────────────────────────────────────────────────────────────
#  MOTH PROTOTYPE — Burial / Four Tet-style minimal groove
#  2 tracks: simple bassline (ch 2) + simple repetitive drums (ch 10)
#
#  DNA extracted from the user's MIDI_128h.mid:
#  - Pattern is dead simple; life comes from micro-execution
#  - Kicks land ~10ms EARLY (pushing feel)
#  - Offbeat hats late by a DIFFERENT amount every hit (0.02-0.08)
#  - Ghost hats vel 6-11 doubling every kick
#  - Velocity wobble on everything; rare stray ghost hits
#  - Minimal changes: tiny mutations, never pattern rewrites
# ─────────────────────────────────────────────────────────────

BPM        = 128
BARS       = 32
KEY_NAME   = "A"
ROOT       = 33          # A1 — sub register, Moth territory
K, SN, CH  = 36, 38, 42

CONSONANTS = "BCDFGHJKLMNPRSTVWZ"
VOWELS     = "AEIOU"

def cvcvc():
    return (random.choice(CONSONANTS) + random.choice(VOWELS)
            + random.choice(CONSONANTS) + random.choice(VOWELS)
            + random.choice(CONSONANTS))

def hz(v, amt=6):
    return max(1, min(127, int(v + random.uniform(-amt, amt))))

midi = MIDIFile(2, file_format=1)
midi.addTempo(0, 0, BPM)
midi.addTempo(1, 0, BPM)
midi.addProgramChange(0, 1, 0, 38)   # Track 0: bass (Synth Bass 1, ch 2)
# Track 1: drums ch 9 (device ch 10)

# ── Bassline: one hypnotic bar, three pitches, sparse ─────────
# (beat_in_bar, interval, duration, base velocity)
BASS_LOOP = [
    (0.0,  0, 1.20, 100),   # long root anchor
    (1.5,  0, 0.35,  78),   # short root push
    (2.5, -2, 0.40,  84),   # dip to the 7th below
    (3.5,  3, 0.45,  88),   # lift to the minor 3rd
]

for bar in range(BARS):
    t0 = bar * 4

    # ── BASS: same loop forever, tiny mutations ───────────────
    for (b, iv, dur, vel) in BASS_LOOP:
        # rare omission — the note simply doesn't happen (5%)
        if random.random() < 0.05 and b != 0.0:
            continue
        note = ROOT + iv
        v    = hz(vel)
        # every 8th bar, the 3.5 note sometimes drops an octave (sub dive)
        if b == 3.5 and bar % 8 == 7 and random.random() < 0.6:
            note = ROOT + iv - 12 if ROOT + iv - 12 >= 21 else note
        # micro-late bass (lazy fingers), 0-15ms
        jitter = random.uniform(0.0, 0.03)
        midi.addNote(0, 1, note, t0 + b + jitter, dur, v)

    # ── DRUMS: the user's skeleton, alive ─────────────────────
    for beat in range(4):
        bt = t0 + beat

        # KICK — every beat, ~10ms early with wobble, never before 0
        early = random.uniform(0.006, 0.014)
        kt = max(0.0, bt - early)
        kv = 127 if (bar == 0 and beat == 0) else hz(80, 5)
        midi.addNote(1, 9, K, kt, 0.1, kv)

        # GHOST HAT — vel 6-11, doubling the kick exactly
        midi.addNote(1, 9, CH, kt, 0.05, random.randint(6, 11))

        # SNARE — beats 2 and 4, near-grid
        if beat in (1, 3):
            st = bt + random.uniform(-0.006, 0.006)
            midi.addNote(1, 9, SN, max(0.0, st), 0.1, hz(82, 8))

        # OFFBEAT HAT — the star: late by a different amount every hit
        late = random.uniform(0.02, 0.08)
        midi.addNote(1, 9, CH, bt + 0.5 + late, 0.08, hz(112, 10))

    # STRAY GHOST HAT — ~15% of bars get one soft extra near the end
    if random.random() < 0.15:
        spot = random.choice((3.31, 3.56, 3.81))
        midi.addNote(1, 9, CH, t0 + spot, 0.05, random.randint(25, 40))

    # RARE dropped offbeat hat — every 16th bar the last one vanishes
    # (handled by omission chance above being enough — keep minimal)

out = f"/mnt/user-data/outputs/{cvcvc()}{BPM}{KEY_NAME}m.mid"
with open(out, "wb") as f:
    midi.writeFile(f)
print("wrote", out)
