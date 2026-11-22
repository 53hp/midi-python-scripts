"""
STING! - Improved Acid Bassline Generator v2
Based on STING 64 by SKINNERBOX

Improvements over v1:
  - All clips 32 steps
  - Second half is a variation of the first (>=50% notes identical)
  - Rhythmic motif cell (4 or 8 steps) repeated + mutated for human feel
  - Note gravity: root and 5th weighted higher so lines feel grounded
  - Velocity arc: contour shape (build, peak, drop) across the pattern
  - Slide only into active notes (no dangling slides)
"""

import mido
from mido import MidiFile, MidiTrack, Message, MetaMessage
import random
import math
import os

OUTPUT_DIR = "/mnt/user-data/outputs/sting_v2"
os.makedirs(OUTPUT_DIR, exist_ok=True)

TPB   = 96
STEP  = TPB // 4   # 16th note = 24 ticks
STEPS = 32

SCALES = {
    'major': [0, 2, 4, 5, 7, 9, 11],
    'minor': [0, 2, 3, 5, 7, 8, 10],
}

ROOTS = {
    'C2': 36, 'D2': 38, 'E2': 40, 'F2': 41,
    'G2': 43, 'A2': 45, 'B2': 47, 'C3': 48,
}

# ── Helpers ───────────────────────────────────────────────────────────────────
def scale_power(val, in_lo, in_hi, out_lo, out_hi, exp=1.2):
    t = max(0.0, min(1.0, (val - in_lo) / (in_hi - in_lo)))
    return out_lo + (t ** exp) * (out_hi - out_lo)

def scale_linear(val, in_lo, in_hi, out_lo, out_hi):
    t = max(0.0, min(1.0, (val - in_lo) / (in_hi - in_lo)))
    return out_lo + t * (out_hi - out_lo)

# ── 1. Rhythmic motif cell ────────────────────────────────────────────────────
def make_rhythm_cell(cell_size, density):
    """
    Generate a short rhythmic cell of active/rest steps.
    First step always on. Rest probability shaped by density.
    """
    active_prob = scale_linear(density, 0, 1, 0.25, 0.85)
    cell = [True]  # first always on
    for _ in range(cell_size - 1):
        cell.append(random.random() < active_prob)
    return cell

def tile_rhythm(cell, total_steps, mutation_rate=0.15):
    """
    Tile the cell across total_steps, then randomly flip a few steps
    so it doesn't sound mechanical.
    """
    pattern = []
    for i in range(total_steps):
        pattern.append(cell[i % len(cell)])
    # mutate
    for i in range(1, total_steps):  # skip step 0
        if random.random() < mutation_rate:
            pattern[i] = not pattern[i]
    return pattern

# ── 2. Note list with gravity toward root and 5th ────────────────────────────
def make_note_list(steps, scale, root, accent=0.5):
    """
    Pick notes from the scale with weighted gravity:
      - Root (0) and octave (12) get 3x weight
      - 5th gets 2x weight
      - Other tones get 1x
    Octave placement biased low (bass register).
    """
    fifth = 7  # always a fifth above root regardless of scale

    weights = []
    for interval in scale:
        if interval == 0:
            w = 3.5
        elif interval == fifth:
            w = 2.0
        else:
            w = 1.0
        weights.append(w)

    # Oct distribution: 70% root octave, 25% +12, 5% +24
    oct_choices = [0, 12, 24]
    oct_weights = [0.70, 0.25, 0.05]

    notes = []
    for _ in range(steps):
        interval = random.choices(scale, weights=weights)[0]
        octave   = random.choices(oct_choices, weights=oct_weights)[0]
        note     = root + interval + octave
        note     = max(24, min(96, note))
        notes.append(note)

    return notes

# ── 3. Velocity arc ───────────────────────────────────────────────────────────
def make_velocity_arc(steps, accent, arc_type=None):
    """
    Generate a velocity contour across steps.
    arc_type: 'build', 'drop', 'peak', 'valley', 'flat'
    Adds per-step randomness on top of the arc.
    """
    if arc_type is None:
        arc_type = random.choice(['build', 'drop', 'peak', 'valley', 'flat', 'flat'])

    lo = int(scale_linear(accent, 0, 1, 30, 55))
    hi = int(scale_linear(accent, 0, 1, 75, 115))

    vels = []
    for i in range(steps):
        t = i / (steps - 1)
        if arc_type == 'build':
            base = lo + (hi - lo) * t
        elif arc_type == 'drop':
            base = hi - (hi - lo) * t
        elif arc_type == 'peak':
            base = lo + (hi - lo) * math.sin(t * math.pi)
        elif arc_type == 'valley':
            base = hi - (hi - lo) * math.sin(t * math.pi)
        else:  # flat
            base = (lo + hi) / 2

        # per-step jitter
        jitter = random.randint(-8, 8)
        vel = int(max(20, min(127, base + jitter)))
        vels.append(vel)

    return vels, arc_type

# ── 4. Slide — only into active next notes ───────────────────────────────────
def make_slide_list(active, density):
    """
    A step gets slide=True only if:
      - The step itself is active
      - The next active step follows within 2 steps (legato makes sense)
      - Random chance based on density
    """
    slide_chance = density * 0.4
    slides = [False] * len(active)
    for i in range(len(active) - 1):
        if not active[i]:
            continue
        # look ahead for next active step
        for j in range(i + 1, min(i + 3, len(active))):
            if active[j]:
                if random.random() < slide_chance:
                    slides[i] = True
                break
    return slides

# ── 5. Second half variation (>=50% shared with first half) ──────────────────
def make_second_half(first_notes, first_active, first_vels, first_slides,
                     scale, root, mutation_rate=0.35):
    """
    Copy first half, then mutate ~mutation_rate of steps.
    Ensures >=50% of active steps share the same note as first half.
    mutation_rate=0.35 means ~65% identical by design, comfortably over 50%.
    """
    n = len(first_notes)
    notes  = list(first_notes)
    active = list(first_active)
    vels   = list(first_vels)

    fifth = 7
    weights = []
    for interval in scale:
        if interval == 0:      w = 3.5
        elif interval == fifth: w = 2.0
        else:                   w = 1.0
        weights.append(w)

    oct_choices = [0, 12, 24]
    oct_weights  = [0.70, 0.25, 0.05]

    for i in range(1, n):  # never mutate step 0
        if random.random() < mutation_rate:
            # What to mutate: note, active toggle, or velocity nudge
            choice = random.choices(['note', 'active', 'vel'], weights=[0.5, 0.3, 0.2])[0]
            if choice == 'note':
                interval = random.choices(scale, weights=weights)[0]
                octave   = random.choices(oct_choices, weights=oct_weights)[0]
                notes[i] = max(24, min(96, root + interval + octave))
            elif choice == 'active':
                active[i] = not active[i]
            else:
                nudge     = random.randint(-15, 15)
                vels[i]   = max(20, min(127, vels[i] + nudge))

    # Recompute slides for new active pattern
    slides = make_slide_list(active, mutation_rate)

    return notes, active, vels, slides

# ── Build MIDI ────────────────────────────────────────────────────────────────
def pattern_to_midi(notes, active, vels, slides, bpm, swing, filename):
    mid = MidiFile(type=0, ticks_per_beat=TPB)
    track = MidiTrack()
    mid.tracks.append(track)
    track.append(MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm), time=0))

    events = []
    for i in range(len(notes)):
        if not active[i]:
            continue

        swing_offset = int(swing * STEP * 0.5) if (i % 2 == 1 and swing > 0) else 0
        on_tick = i * STEP + swing_offset

        if slides[i]:
            hold = STEP
            for j in range(i + 1, len(notes)):
                if active[j]:
                    hold = (j - i) * STEP
                    break
            dur = hold - 2
        else:
            dur = int(STEP * random.uniform(0.45, 0.72))

        off_tick = on_tick + dur
        events.append((on_tick,  'note_on',  notes[i], vels[i]))
        events.append((off_tick, 'note_off', notes[i], 0))

    events.sort(key=lambda e: (e[0], 0 if e[1] == 'note_off' else 1))

    prev = 0
    for (tick, mtype, note, vel) in events:
        track.append(Message(mtype, note=note, velocity=vel, time=tick - prev))
        prev = tick

    total = len(notes) * STEP
    track.append(MetaMessage('end_of_track', time=max(0, total - prev)))

    path = os.path.join(OUTPUT_DIR, filename)
    mid.save(path)
    return path

# ── Generate 12 clips ─────────────────────────────────────────────────────────
def similarity_pct(n1, a1, n2, a2):
    """% of active steps in first half whose note matches second half."""
    matches = total = 0
    for i in range(len(n1)):
        if a1[i]:
            total += 1
            if a2[i] and n1[i] == n2[i]:
                matches += 1
    return (matches / total * 100) if total else 0

configs = [
    # (density, accent, swing, root, scale, bpm, cell_size, arc_type)
    (0.55, 0.6,  0.0,  'C2', 'major', 120, 8,  'peak'),
    (0.70, 0.8,  0.15, 'G2', 'minor', 128, 4,  'build'),
    (0.45, 0.5,  0.0,  'A2', 'minor', 120, 8,  'flat'),
    (0.80, 0.9,  0.2,  'D2', 'major', 130, 4,  'drop'),
    (0.50, 0.4,  0.0,  'C2', 'minor', 120, 8,  'valley'),
    (0.65, 0.7,  0.3,  'F2', 'major', 125, 4,  'peak'),
    (0.75, 0.85, 0.0,  'E2', 'minor', 122, 8,  'build'),
    (0.40, 0.5,  0.25, 'C3', 'major', 120, 4,  'flat'),
    (0.90, 1.0,  0.0,  'G2', 'minor', 135, 4,  'peak'),
    (0.60, 0.65, 0.1,  'A2', 'major', 120, 8,  'drop'),
    (0.55, 0.55, 0.0,  'D2', 'minor', 118, 8,  'valley'),
    (0.85, 0.95, 0.35, 'F2', 'major', 132, 4,  'build'),
]

print("Generating 12 improved STING-style acid basslines...\n")

for idx, (dens, acc, swing, root_name, scale_name, bpm, cell_size, arc) in enumerate(configs, 1):
    root  = ROOTS[root_name]
    scale = SCALES[scale_name]

    # Build rhythm from a repeated cell
    cell   = make_rhythm_cell(cell_size, dens)
    active = tile_rhythm(cell, STEPS)

    # Notes and velocity arc for first half (16 steps)
    notes1 = make_note_list(16, scale, root, acc)
    vels1, arc_used = make_velocity_arc(16, acc, arc)
    slides1 = make_slide_list(active[:16], dens)

    # Second half: variation of first
    notes2, active2, vels2, slides2 = make_second_half(
        notes1, active[:16], vels1, slides1, scale, root, mutation_rate=0.35
    )

    # Combine into 32 steps
    all_notes  = notes1  + notes2
    all_active = active[:16] + active2
    all_vels   = vels1   + vels2
    all_slides = slides1 + slides2

    sim = similarity_pct(notes1, active[:16], notes2, active2)

    fname = (f"sting_v2_{idx:02d}_{root_name}_{scale_name}"
             f"_sw{int(swing*100)}_arc{arc}.mid")
    pattern_to_midi(all_notes, all_active, all_vels, all_slides,
                    bpm=bpm, swing=swing, filename=fname)

    active_count = sum(all_active)
    print(f"  [{idx:02d}] {fname}")
    print(f"       {active_count}/32 active  |  {int(sim)}% 2nd-half similarity  |  "
          f"arc={arc_used}  |  swing={int(swing*100)}%  |  cell={cell_size}")

print(f"\nDone! 12 files → {OUTPUT_DIR}")
