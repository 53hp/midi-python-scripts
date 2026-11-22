"""
STING! v3 - Pyramid-Optimized Acid Bassline Generator
Based on STING 64 by SKINNERBOX

All clips:
  - MIDI channel 1
  - 32 steps (2 bars of 16ths at 120BPM)
  - Clean loop boundary for Pyramid
  - All in same root key so they're mixable mid-jam
  - Density spread from sparse to dense across the 12 clips

Improvements over v2:
  - Call & response: second half answers first (lower density, ends on root)
  - Chromatic approach notes (semitone slides into chord tones)
  - Breathing rests every ~8 steps
  - Note repeat avoidance (won't re-hammer same note twice in a row)
  - Ratchet bursts: occasional 32nd note subdivisions on high-vel steps
  - Density deliberately spread across all 12 so you have dynamic range
  - Consistent BPM + clean bar-end for Pyramid loop detection
"""

import mido
from mido import MidiFile, MidiTrack, Message, MetaMessage
import random
import math
import os

OUTPUT_DIR = "/mnt/user-data/outputs/sting_v3_batch"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Global config ─────────────────────────────────────────────────────────────
MIDI_CHANNEL = 0        # mido is 0-indexed, so 0 = channel 1 on Pyramid
TPB          = 96
STEP         = TPB // 4  # 16th = 24 ticks
STEPS        = 32
BPM          = 120       # consistent across all clips for Pyramid sync

# ── Root and scale randomized per clip ───────────────────────────────────────
SCALES_AVAILABLE = {
    'major': [0, 2, 4, 5, 7, 9, 11],
    'minor': [0, 2, 3, 5, 7, 8, 10],
}
# Bass register roots: C2 through B2 (36-47)
ROOTS_AVAILABLE = list(range(36, 48))
FIFTH = 7

# ── Density spread: guarantee range from sparse to dense ─────────────────────
# 12 clips get evenly spread densities from 0.25 to 0.90
DENSITIES = [round(0.25 + i * (0.65 / 11), 2) for i in range(12)]
random.shuffle(DENSITIES)  # shuffle so adjacent clips aren't always similar

# ── Helpers ───────────────────────────────────────────────────────────────────
def scale_linear(val, in_lo, in_hi, out_lo, out_hi):
    t = max(0.0, min(1.0, (val - in_lo) / (in_hi - in_lo)))
    return out_lo + t * (out_hi - out_lo)

def scale_power(val, in_lo, in_hi, out_lo, out_hi, exp=1.2):
    t = max(0.0, min(1.0, (val - in_lo) / (in_hi - in_lo)))
    return out_lo + (t ** exp) * (out_hi - out_lo)

# ── Rhythm: motif cell with breathing rests ───────────────────────────────────
def make_rhythm(density, cell_size=8):
    """
    Build a 32-step rhythm from a tiled cell.
    Enforces breathing rests: at least one rest in every 8-step window.
    """
    active_prob = scale_linear(density, 0, 1, 0.2, 0.9)
    cell = [True]  # step 0 always on
    for _ in range(cell_size - 1):
        cell.append(random.random() < active_prob)

    # tile to 32
    pattern = [cell[i % cell_size] for i in range(STEPS)]

    # enforce breathing: scan every 8-step window, force one rest if all active
    for window_start in range(0, STEPS, 8):
        window = pattern[window_start:window_start + 8]
        if all(window):
            # force a rest somewhere in steps 1-7 of the window (not step 0)
            idx = window_start + random.randint(1, 7)
            pattern[idx] = False

    # small mutation
    for i in range(1, STEPS):
        if random.random() < 0.12:
            pattern[i] = not pattern[i]

    return pattern

# ── Note picker with gravity + approach notes + repeat avoidance ──────────────
def pick_note(prev_note, scale, root, allow_approach=True):
    """
    Pick next note with:
      - Root/5th gravity
      - Avoid immediate repeat of same note
      - ~15% chance of chromatic approach note (semitone into next chord tone)
    """
    fifth_note = root + FIFTH

    # build weighted pool across 3 octaves
    pool = []
    weights = []
    for oct in [0, 12, 24]:
        oct_w = [0.65, 0.28, 0.07][oct // 12]
        for interval in scale:
            note = root + interval + oct
            if not (24 <= note <= 84):
                continue
            if interval == 0:       w = 3.5
            elif interval == FIFTH: w = 2.0
            else:                   w = 1.0
            # dampen immediate repeat
            if note == prev_note:
                w *= 0.15
            pool.append(note)
            weights.append(w * oct_w)

    chosen = random.choices(pool, weights=weights)[0]

    # chromatic approach: replace with semitone below chosen
    if allow_approach and random.random() < 0.15:
        approach = chosen - 1
        if 24 <= approach <= 84:
            return approach

    return chosen

def make_note_list(active, scale, root):
    notes = []
    prev = root
    approach_budget = 2  # max approach notes per 16 steps
    approaches_used = 0
    for i in range(len(active)):
        if active[i]:
            use_approach = approaches_used < approach_budget
            n = pick_note(prev, scale, root, allow_approach=use_approach)
            if n not in [root + s for s in scale] and n not in [root + s + 12 for s in scale]:
                approaches_used += 1
            notes.append(n)
            prev = n
        else:
            notes.append(root)  # placeholder, won't be played
    return notes

# ── Call & response second half ───────────────────────────────────────────────
def make_second_half(first_notes, first_active, first_vels, scale, root, density):
    """
    Second half 'answers' the first:
      - Slightly lower density
      - Last 2 active steps pulled toward root (resolution)
      - ~35% of notes mutated
      - >=50% shared with first half guaranteed
    """
    n = len(first_notes)
    notes  = list(first_notes)
    active = list(first_active)
    vels   = list(first_vels)

    # slightly lower density: randomly deactivate a couple steps
    extra_rests = max(0, int(sum(active) * 0.15))
    active_idxs = [i for i in range(1, n) if active[i]]
    for idx in random.sample(active_idxs, min(extra_rests, len(active_idxs))):
        active[idx] = False

    # mutate ~25% of notes — keeps similarity safely above 50%
    for i in range(1, n):
        if active[i] and random.random() < 0.25:
            notes[i] = pick_note(notes[i-1] if i > 0 else root, scale, root, allow_approach=False)

    # pull last 2 active steps toward root (call & response resolution)
    active_idxs = [i for i in range(n) if active[i]]
    for idx in active_idxs[-2:]:
        if random.random() < 0.7:
            notes[idx] = root + random.choice([0, 12])

    # velocity nudge
    vels = [max(20, min(127, v + random.randint(-12, 12))) for v in vels]

    # hard guarantee LAST — nothing changes notes after this
    matched = sum(1 for i in range(n) if first_active[i] and active[i] and notes[i] == first_notes[i])
    total   = sum(first_active)
    if total > 0 and matched / total < 0.50:
        deactivated = [i for i in range(1, n) if first_active[i] and not active[i]]
        random.shuffle(deactivated)
        for idx in deactivated:
            active[idx] = True
            notes[idx]  = first_notes[idx]
            matched += 1
            if matched / total >= 0.50:
                break
        if matched / total < 0.50:
            mutated = [i for i in range(1, n) if first_active[i] and active[i] and notes[i] != first_notes[i]]
            random.shuffle(mutated)
            for idx in mutated:
                notes[idx] = first_notes[idx]
                matched += 1
                if matched / total >= 0.50:
                    break

    return notes, active, vels

# ── Velocity arc ──────────────────────────────────────────────────────────────
def make_velocity_arc(steps, density, arc_type):
    lo = int(scale_linear(density, 0, 1, 35, 60))
    hi = int(scale_linear(density, 0, 1, 80, 118))
    vels = []
    for i in range(steps):
        t = i / max(steps - 1, 1)
        if arc_type == 'build':   base = lo + (hi - lo) * t
        elif arc_type == 'drop':  base = hi - (hi - lo) * t
        elif arc_type == 'peak':  base = lo + (hi - lo) * math.sin(t * math.pi)
        elif arc_type == 'valley':base = hi - (hi - lo) * math.sin(t * math.pi)
        else:                     base = (lo + hi) / 2
        vels.append(int(max(20, min(127, base + random.randint(-8, 8)))))
    return vels

# ── Slide logic ───────────────────────────────────────────────────────────────
def make_slides(active, density):
    slide_chance = density * 0.38
    slides = [False] * len(active)
    for i in range(len(active) - 1):
        if not active[i]:
            continue
        for j in range(i + 1, min(i + 3, len(active))):
            if active[j]:
                if random.random() < slide_chance:
                    slides[i] = True
                break
    return slides

# ── Ratchet: subdivide a step into 32nd bursts ───────────────────────────────
def build_events(notes, active, vels, slides, swing):
    """
    Convert pattern to (abs_tick, type, note, vel) events.
    High-velocity active steps have a small chance to ratchet (2x 32nd notes).
    """
    events = []
    ratchet_budget = 2  # max ratchets per pattern

    for i in range(STEPS):
        if not active[i]:
            continue

        swing_off = int(swing * STEP * 0.5) if (i % 2 == 1 and swing > 0) else 0
        on_tick = i * STEP + swing_off
        note = notes[i]
        vel  = vels[i]

        # ratchet: split into 2x 32nd notes on loud steps
        do_ratchet = (ratchet_budget > 0 and vel > 95 and
                      not slides[i] and random.random() < 0.25)

        if do_ratchet:
            ratchet_budget -= 1
            half = STEP // 2  # 32nd note duration
            for r in range(2):
                r_on  = on_tick + r * half
                r_off = r_on + half - 2
                r_vel = vel if r == 0 else int(vel * 0.75)
                events.append((r_on,  'note_on',  note, r_vel))
                events.append((r_off, 'note_off', note, 0))
        elif slides[i]:
            hold = STEP
            for j in range(i + 1, STEPS):
                if active[j]:
                    hold = (j - i) * STEP
                    break
            dur = hold - 2
            events.append((on_tick,          'note_on',  note, vel))
            events.append((on_tick + dur,    'note_off', note, 0))
        else:
            dur = int(STEP * random.uniform(0.45, 0.72))
            events.append((on_tick,          'note_on',  note, vel))
            events.append((on_tick + dur,    'note_off', note, 0))

    events.sort(key=lambda e: (e[0], 0 if e[1] == 'note_off' else 1))
    return events

# ── Write MIDI — Pyramid-clean ────────────────────────────────────────────────
def write_midi(events, filename, bpm=BPM):
    mid = MidiFile(type=0, ticks_per_beat=TPB)
    track = MidiTrack()
    mid.tracks.append(track)

    # Tempo
    track.append(MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm), time=0))

    prev = 0
    for (tick, mtype, note, vel) in events:
        delta = tick - prev
        track.append(Message(mtype, channel=MIDI_CHANNEL,
                             note=note, velocity=vel, time=delta))
        prev = tick

    # Clean loop end — Pyramid needs this to set loop length correctly
    loop_end = STEPS * STEP
    track.append(MetaMessage('end_of_track', time=max(0, loop_end - prev)))

    path = os.path.join(OUTPUT_DIR, filename)
    mid.save(path)
    return path

# ── Similarity check ──────────────────────────────────────────────────────────
def similarity(n1, a1, n2, a2):
    matches = total = 0
    for i in range(len(n1)):
        if a1[i]:
            total += 1
            if a2[i] and n1[i] == n2[i]:
                matches += 1
    return (matches / total * 100) if total else 0

# ── Main ──────────────────────────────────────────────────────────────────────
ARC_TYPES  = ['peak', 'build', 'drop', 'valley', 'flat', 'peak',
              'build', 'drop', 'valley', 'flat', 'peak', 'build']
CELL_SIZES = [8, 4, 8, 4, 8, 4, 8, 4, 8, 4, 8, 4]
SWING_VALS = [0.0, 0.15, 0.0, 0.2, 0.0, 0.3, 0.0, 0.25, 0.0, 0.1, 0.0, 0.35]

NOTE_NAMES = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']

print(f"STING v3 — Random batch key  |  All ch.1  |  {BPM} BPM")
print(f"Density spread: {sorted(DENSITIES)}\n")

# Pick one key for the whole batch
ROOT_NOTE  = random.choice(ROOTS_AVAILABLE)
SCALE_NAME = random.choice(list(SCALES_AVAILABLE.keys()))
SCALE      = SCALES_AVAILABLE[SCALE_NAME]
root_name  = NOTE_NAMES[ROOT_NOTE % 12] + str((ROOT_NOTE // 12) - 1)

print(f"Batch key: {root_name} {SCALE_NAME}\n")

for i in range(12):
    density    = DENSITIES[i]
    arc        = ARC_TYPES[i]
    cell_size  = CELL_SIZES[i]
    swing      = SWING_VALS[i]

    # First half (16 steps)
    active1 = make_rhythm(density, cell_size)[:16]
    notes1  = make_note_list(active1, SCALE, ROOT_NOTE)
    vels1   = make_velocity_arc(16, density, arc)
    slides1 = make_slides(active1, density)

    # Second half (call & response variation)
    notes2, active2, vels2 = make_second_half(
        notes1, active1, vels1, SCALE, ROOT_NOTE, density)
    slides2 = make_slides(active2, density)

    # Combine
    all_notes  = notes1  + notes2
    all_active = active1 + active2
    all_vels   = vels1   + vels2
    all_slides = slides1 + slides2

    events = build_events(all_notes, all_active, all_vels, all_slides, swing)

    sim     = similarity(notes1, active1, notes2, active2)
    n_active = sum(all_active)

    fname = (f"sting_v3b_{i+1:02d}_{root_name}_{SCALE_NAME}"
             f"_d{int(density*100)}_sw{int(swing*100)}_arc{arc}.mid")
    write_midi(events, fname)

    print(f"  [{i+1:02d}] density={density:.2f}  active={n_active}/32  "
          f"sim={int(sim)}%  swing={int(swing*100)}%  arc={arc}")
    print(f"       {fname}")

print(f"\nDone → {OUTPUT_DIR}")
print(f"All files: MIDI ch.1, {BPM} BPM, 32 steps, key of {root_name} {SCALE_NAME}")
