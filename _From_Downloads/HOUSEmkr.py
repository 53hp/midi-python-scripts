from midiutil import MIDIFile
import random
import math
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

# ─────────────────────────────────────────────
#  SCALES  (kept for filename suffix)
# ─────────────────────────────────────────────
SCALES = {
    "Minor (Aeolian)": [0, 2, 3, 5, 7, 8, 10],
    "Major":           [0, 2, 4, 5, 7, 9, 11],
    "Dorian":          [0, 2, 3, 5, 7, 9, 10],
    "Mixolydian":      [0, 2, 4, 5, 7, 9, 10],
    "Phrygian":        [0, 1, 3, 5, 7, 8, 10],
}

KEY_ROOTS = {
    "C": 48, "C#": 49, "D": 50, "D#": 51, "E": 52,
    "F": 53, "F#": 54, "G": 55, "G#": 56, "A": 57,
    "A#": 58, "B": 59,
}

# ─────────────────────────────────────────────
#  AUTO FILE NAMING — consonant-vowel-consonant-vowel-consonant
#  e.g. BOKUZ128Am.mid  (name + BPM + key)
# ─────────────────────────────────────────────
CONSONANTS = "BCDFGHJKLMNPRSTVWZ"
VOWELS     = "AEIOU"

def make_cvc_name():
    return (random.choice(CONSONANTS)
            + random.choice(VOWELS)
            + random.choice(CONSONANTS)
            + random.choice(VOWELS)
            + random.choice(CONSONANTS))

# ─────────────────────────────────────────────
#  LEAD PATTERNS — 90s house through the DFA lens
#  CHORD leads: arrays of 1 (chord hit) / -999 (rest); the harmony
#  comes from the 4-bar progression below, built from the GUI scale.
#  SINGLE leads: interval arrays like the DFA generator.
# ─────────────────────────────────────────────
LEAD_VARIATIONS = {
    # Crystal Waters — offbeat piano stabs, the "Gypsy Woman" pulse
    "Piano Stabs":  [-999,-999, 1,-999, -999,-999, 1,-999,
                     -999,-999, 1,-999,  1,-999,   1,-999],
    # Black Box — driving rhythmic organ riff
    "Organ Riff":   [ 1,-999, 1, 1,  -999, 1,-999, 1,
                      1,-999, 1, 1,  -999, 1,-999,-999],
    # CeCe Peniston — anthemic M1-piano hits, big and open
    "M1 Anthem":    [ 1,-999,-999, 1,  -999,-999, 1,-999,
                      1,-999,-999, 1,  -999,-999, 1,-999],
    # Single-note house arpeggio (DFA hypnotic side)
    "House Arp":    [ 0, 3, 7,12,  7, 3, 0, 3,
                      7,12, 7, 3,  0, 3, 7,10],
    # Vocal-hook style melodic line (diva riff territory)
    "Diva Hook":    [12,-999,10,-999,  7,-999,-999, 7,
                     -999,10,-999,12, -999,-999, 7,-999],
}

CHORD_LEADS = {"Piano Stabs", "Organ Riff", "M1 Anthem"}

# GM instruments per lead — piano/organ for the 90s chord styles,
# synths for the single-note DFA styles. Shadow copies the lead's
# instrument so octave-downs read as the same player's left hand.
LEAD_INSTRUMENTS = {
    "Piano Stabs": 1,    # Bright Acoustic Piano
    "Organ Riff":  17,   # Percussive Organ
    "M1 Anthem":   2,    # Electric Grand (closest to the M1 house piano)
    "House Arp":   81,   # Sawtooth
    "Diva Hook":   80,   # Square
}

# ─────────────────────────────────────────────
#  BASS PATTERNS — 90s house basses (intervals from chord root)
# ─────────────────────────────────────────────
BASS_VARIATIONS = {
    # THE house bass — root on the beat, octave-up answering
    "Octave Bounce":  [ 0,-999,12,-999,  0,-999,12,-999,
                        0,-999,12,-999,  0,  12,-999, 12],
    # Robin S-style rolling melodic organ bass
    "Organ Roll":     [ 0,-999, 0, 0,  -2,-999,-2, 0,
                        3,-999, 3, 0,  -2,  0,-999,-2],
    # Black Box driving Italo 8ths
    "Italo Drive":    [ 0, 0, 0, 0,   0, 0,-2,-2,
                        0, 0, 0, 0,  -4,-4,-2,-2],
    # Deep house — sparse subby anchors
    "Deep Sub":       [ 0,-999,-999,-999, -999,-999, 0,-999,
                       -999, 0,-999,-999, -999,-999,-2,-999],
    # The DFA carryover — punk-funk disco engine
    "Punk Disco":     [ 0, 0,-5, 0,   0, 0,-7,-5,
                        2, 2,-3, 2,   0,-5,-7, 0],
}

# ─────────────────────────────────────────────
#  TRACK 2 — LEAD SHADOW OCTAVE VARIATIONS
#  Track 2 mirrors the lead pattern exactly, note for note,
#  with octave displacement decided by a RUNNING NOTE COUNTER
#  that starts at the first note of the song and never resets
#  at the bar line — so the octave pattern drifts and evolves.
# ─────────────────────────────────────────────
# Each mode is a repeating group pattern of octave offsets. The cycle
# lengths (5, 7, 9, 12, 10) deliberately do NOT divide into the 16-slot
# bar, so every pattern phases against the bar line and keeps evolving:
#   5-count realigns every 5 bars, 7-count every 7 bars,
#   9-count every 9 bars, 12-count every 3 bars, 10-count every 5 bars.
SHADOW_VARIATIONS = {
    "Three-Two":           [0,0,0,-12,-12],                       # 3 norm, 2 down
    "Four-Three":          [0,0,0,0,-12,-12,-12],                 # 4 norm, 3 down
    "Five-Four":           [0,0,0,0,0,-12,-12,-12,-12],           # 5 norm, 4 down
    "Two-Three-Two-Five":  [0,0,-12,-12,-12,0,0,
                            -12,-12,-12,-12,-12],                 # 2n,3d,2n,5d
    "Three-Two Lift":      [0,0,0,-12,-12,0,0,0,12,12],           # 3n,2d,3n,2 UP
}

def shadow_offset(pattern, counter):
    """Octave offset from the group pattern at this counter position."""
    return pattern[counter % len(pattern)]

# ─────────────────────────────────────────────
#  DRUM STYLES — 90s house kits with DFA contrary-accent DNA
# ─────────────────────────────────────────────
DRUM_VARIATIONS = {
    # Crystal Waters — classic 909: offbeat OPEN hats, claps on 2/4
    "Gypsy House":   "gypsy",
    # CeCe Peniston — swung hats (0.06 late odd 16ths), clap+snare
    "Finally Swing": "swing",
    # Black Box — driving Italo: open hats + straight 16ths + tamb
    "Ride On Time":  "italo",
    # Deep house — rimshot, sparse open hats, pocket groove
    "Deep Pocket":   "deep",
    # Sister Drive DNA at house tempo — dual contrary hats, late flam
    "Punk House":    "punk",
}

# ─────────────────────────────────────────────
#  SONG STRUCTURES
# ─────────────────────────────────────────────
STRUCTURE_STYLES = {
    "Gradual Build":   [(0.0,0.15,"intro"),(0.15,0.35,"verse"),
                        (0.35,0.55,"build"),(0.55,0.75,"peak"),(0.75,1.0,"outro")],
    "Peak Early":      [(0.0,0.10,"intro"),(0.10,0.35,"peak"),
                        (0.35,0.55,"verse"),(0.55,0.75,"build"),(0.75,1.0,"outro")],
    "Breakdown Heavy": [(0.0,0.15,"intro"),(0.15,0.35,"peak"),
                        (0.35,0.55,"breakdown"),(0.55,0.80,"build"),(0.80,1.0,"peak")],
}

# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────
def get_vol(pos, start=0, end=127):
    return max(0, min(127, int(start + pos * (end - start))))

def safe_note(n):
    return max(0, min(127, int(n)))

def safe_vol(v):
    return max(0, min(127, int(v)))

def get_section(position, structure):
    for (start, end, name) in structure:
        if start <= position < end:
            return name
    return "outro"

def scale_degree(scale, i):
    """Scale note at degree i, wrapping up an octave past 7."""
    return scale[i % 7] + 12 * (i // 7)

def build_chord(scale, degree):
    """Diatonic triad + 7th on a scale degree (semitones from key root).
    Stacking scale thirds means each chord gets its correct quality —
    the minor chords come out minor, the majors major, like real 90s
    piano house voicings."""
    return [scale_degree(scale, degree + n) for n in (0, 2, 4, 6)]

def chord_progression_for(scale):
    """Classic 90s 4-bar progression in scale degrees, one per bar.
    Minor-type scales get i-VI-III-VII (the Gypsy Woman / Show Me
    Love axis); major-type get I-vi-IV-V (the Black Box doo-wop)."""
    minor_type = 3 in scale  # has a minor third
    return [0, 5, 2, 6] if minor_type else [0, 5, 3, 4]

# ─────────────────────────────────────────────
#  MIDI GENERATION
# ─────────────────────────────────────────────
def generate_midi(config):
    key_name       = config["key"]
    bpm            = config["bpm"]
    scale_name     = config["scale"]
    lead_var       = config["lead"]
    bass_var       = config["bass"]
    shadow_var     = config["shadow"]
    drum_var       = config["drum"]
    structure_name = config["structure"]
    length_min     = config["length"]
    output_dir     = config["output_dir"]

    root_note    = KEY_ROOTS[key_name]
    scale        = SCALES[scale_name]
    lead_pattern = LEAD_VARIATIONS[lead_var]
    bass_pattern = BASS_VARIATIONS[bass_var]
    shadow_mode  = SHADOW_VARIATIONS[shadow_var]
    drum_style   = DRUM_VARIATIONS[drum_var]
    structure    = STRUCTURE_STYLES[structure_name]

    is_chord_lead = lead_var in CHORD_LEADS
    progression   = chord_progression_for(scale)

    beats_per_bar = 4
    steps_per_bar = 16
    total_beats   = int(length_min * 60 / (60 / bpm))
    total_bars    = total_beats // beats_per_bar
    step_dur      = beats_per_bar / steps_per_bar

    midi = MIDIFile(4, file_format=1)
    for t in range(4):
        midi.addTempo(t, 0, bpm)

    # Instruments — lead picks its own; shadow copies the lead so the
    # octave-down notes read as the same player's left hand
    lead_prog = LEAD_INSTRUMENTS[lead_var]
    midi.addProgramChange(0, 0, 0, lead_prog)     # Track 0 Lead
    midi.addProgramChange(1, 1, 0, 38)            # Track 1 Bass: Synth Bass 1
    midi.addProgramChange(2, 2, 0, lead_prog)     # Track 2 Shadow: same as lead
    # Track 3: drums ch 9 = device ch 10

    sec_vols = {
        "intro": 60, "verse": 80, "build": 95,
        "peak": 110, "breakdown": 50, "outro": 95
    }

    song_end = total_bars * beats_per_bar  # loop boundary — clip durations here

    # RUNNING STEP COUNTER for the shadow track — never resets.
    # Advances on EVERY 16th-note slot from the start of the song,
    # including rests, so the octave group patterns phase against
    # the bar line and keep evolving.
    step_counter = 0

    for bar in range(total_bars):
        position  = bar / total_bars
        section   = get_section(position, structure)
        base_vol  = sec_vols.get(section, 80)

        # Which chord this bar? (4-bar loop). Chord leads move through
        # the progression; single-note leads stay hypnotically on the
        # root, DFA style, and the bass stays home with them.
        if is_chord_lead:
            degree = progression[bar % 4]
            chord  = build_chord(scale, degree)          # [root,3rd,5th,7th]
            # Closed voicing: chords whose root sits high get played
            # below the key root instead — the classic Am-F-C-G house
            # hand position, instead of climbing two octaves up.
            if chord[0] > 6:
                chord = [n - 12 for n in chord]
            chord_root = chord[0]                        # semitones from key
        else:
            chord_root = 0

        # DFA-style fill bars: the last bar of every section, and the
        # final bar of the song (which fills back into the loop start
        # so the track feels continuous when looped).
        if bar + 1 >= total_bars:
            is_fill_bar = True
        else:
            next_section = get_section((bar + 1) / total_bars, structure)
            is_fill_bar  = next_section != section

        for step in range(steps_per_bar):
            beat_time = bar * beats_per_bar + step * step_dur
            step_pos  = step % steps_per_bar

            # ── LEAD gating ───────────────────────────────────────
            if section == "breakdown":
                lead_on = step % 8 == 0
            else:
                lead_on = position > 0.10

            # ── LEAD + SHADOW (Tracks 0 and 2) ────────────────────
            pv = lead_pattern[step_pos]
            if pv != -999:
                lead_vol = safe_vol(base_vol - 10)
                if section == "intro":
                    lead_vol = safe_vol(lead_vol * 0.6)

                if is_chord_lead:
                    # Chord stab register: one octave above key root —
                    # classic bright house piano zone (C4-C5)
                    base = root_note + 12
                    dur  = 0.5 if lead_var == "M1 Anthem" else 0.2
                    dur  = min(dur, song_end - beat_time)
                    if lead_on:
                        for iv in chord:
                            midi.addNote(0, 0, safe_note(base + iv),
                                         beat_time, dur, lead_vol)
                    shadow_base = safe_note(base + chord_root)
                else:
                    # Single-note lead at root register, like DFAmkrm
                    lead_note = safe_note(root_note + pv)
                    dur = min(0.2, song_end - beat_time)
                    if lead_on:
                        midi.addNote(0, 0, lead_note, beat_time, dur, lead_vol)
                        # Peak octave doubling (single-note leads only)
                        if section == "peak" and step % 4 == 0:
                            midi.addNote(0, 0, safe_note(lead_note + 12),
                                         beat_time, 0.18,
                                         safe_vol(lead_vol - 20))
                    shadow_base = lead_note

                # ── SHADOW: the house-piano left hand ─────────────
                # Mirrors the lead rhythm; chord leads mirror the
                # chord ROOT. Octave offset from the group pattern at
                # the global step counter (counts rests too).
                if position > 0.25 and lead_on:
                    offset      = shadow_offset(shadow_mode, step_counter)
                    shadow_note = safe_note(shadow_base + offset)
                    shadow_vol  = safe_vol(lead_vol - 15)
                    midi.addNote(2, 2, shadow_note, beat_time,
                                 min(0.2, song_end - beat_time), shadow_vol)

            # Advance the shadow counter on EVERY slot — including
            # rests — so the octave pattern marches uniformly.
            step_counter += 1

            # ── BASS (Track 1 / Device Ch 2) ──────────────────────
            # Follows the chord root when chords move; an octave
            # below key root — the D2 pocket.
            bass_on = position > 0.02 if bass_var == "Deep Sub" else position > 0.05
            if bass_var == "Octave Bounce":
                bass_on = True   # the engine — runs from bar 0

            if bass_on:
                interval = bass_pattern[step_pos]
                if interval != -999:
                    bass_note = safe_note(root_note + chord_root
                                          + interval - 12)
                    bass_vol  = safe_vol(base_vol + 5)
                    if section == "intro":
                        bass_vol = safe_vol(bass_vol * 0.7)
                    elif section == "breakdown":
                        bass_vol = safe_vol(bass_vol * 0.75)
                    dur = min(0.3, song_end - beat_time)
                    midi.addNote(1, 1, bass_note, beat_time, dur, bass_vol)

            # ── DRUMS (Track 3 / Device Ch 10 = MIDI ch 9) ────────
            kick_vol  = safe_vol(base_vol + 5)
            snare_vol = safe_vol(base_vol - 5)
            hat_vol   = safe_vol(base_vol - 20)

            if section == "intro":
                kick_vol  = safe_vol(kick_vol  * 0.55)
                snare_vol = safe_vol(snare_vol * 0.50)
                hat_vol   = safe_vol(hat_vol   * 0.60)
            elif section == "breakdown":
                kick_vol  = safe_vol(kick_vol  * 0.50)
                snare_vol = safe_vol(snare_vol * 0.40)
                hat_vol   = safe_vol(hat_vol   * 0.45)

            # -- DFA FILL: on-grid snare+clap roll into the downbeat --
            if is_fill_bar and step in (12, 13, 14, 15):
                fill_vel = safe_vol(78 + (step - 12) * 13)  # 78->117 rise
                midi.addNote(3, 9, 38, beat_time, 0.12, fill_vel)
                if step in (13, 15):  # clap layers on the offbeats
                    midi.addNote(3, 9, 39, beat_time, 0.12,
                                 safe_vol(fill_vel - 15))

            # All five kits share the 909 four-on-the-floor kick
            if step % 4 == 0:
                midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)

            offbeat_8th = step % 4 == 2   # the "and" of each beat

            if drum_style == "gypsy":
                # THE 90s signature: OPEN hat on every offbeat 8th
                if offbeat_8th:
                    midi.addNote(3, 9, 46, beat_time, 0.22,
                                 safe_vol(hat_vol + 15))
                else:
                    # Closed hats fill around it, ducking under
                    hat_v = hat_vol if step % 2 == 0 else safe_vol(hat_vol - 15)
                    midi.addNote(3, 9, 42, beat_time, 0.1, hat_v)
                # Claps on 2 and 4 (fill takes over on fill bars)
                if step in (4, 12) and not (is_fill_bar and step == 12):
                    midi.addNote(3, 9, 39, beat_time, 0.2, snare_vol)

            elif drum_style == "swing":
                # Swung 16ths: odd slots 0.06 late on purpose — the
                # "Finally" shuffle. Kick and claps stay dead straight.
                swing = 0.06 if step % 2 == 1 else 0.0
                hat_v = hat_vol if step % 2 == 0 else safe_vol(hat_vol - 10)
                midi.addNote(3, 9, 42, beat_time + swing, 0.1, hat_v)
                if step in (2, 10):
                    midi.addNote(3, 9, 46, beat_time, 0.22,
                                 safe_vol(hat_vol + 10))
                if step in (4, 12) and not (is_fill_bar and step == 12):
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)
                    midi.addNote(3, 9, 39, beat_time, 0.2,
                                 safe_vol(snare_vol - 12))

            elif drum_style == "italo":
                # Driving: straight closed 16ths + offbeat open hats
                if offbeat_8th:
                    midi.addNote(3, 9, 46, beat_time, 0.2,
                                 safe_vol(hat_vol + 12))
                midi.addNote(3, 9, 42, beat_time, 0.1,
                             hat_vol if step % 2 == 0 else safe_vol(hat_vol - 12))
                if step in (4, 12) and not (is_fill_bar and step == 12):
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)
                # Tambourine on the odd 16ths late in the song
                if step % 2 == 1 and position > 0.6:
                    midi.addNote(3, 9, 54, beat_time, 0.1,
                                 safe_vol(hat_vol - 10))
                # Extra kick push into the next bar during peak
                if step == 14 and section == "peak":
                    midi.addNote(3, 9, 36, beat_time, 0.1,
                                 safe_vol(kick_vol - 20))

            elif drum_style == "deep":
                # Pocket groove: rimshot backbeat, hats breathe
                if step % 2 == 0:
                    hat_v = safe_vol(hat_vol + 8) if step % 8 == 6 else \
                            safe_vol(hat_vol - 8)
                    midi.addNote(3, 9, 42, beat_time, 0.1, hat_v)
                if step in (6, 14):
                    midi.addNote(3, 9, 46, beat_time, 0.18,
                                 safe_vol(hat_vol - 5))
                if step in (4, 12) and not (is_fill_bar and step == 12):
                    midi.addNote(3, 9, 37, beat_time, 0.15,
                                 safe_vol(snare_vol - 8))

            elif drum_style == "punk":
                # Sister Drive DNA at house tempo: main hat accents
                # the offbeats, pedal hat pulls the downbeats 0.02
                # late (the DFA flam), clap fades in like the snare did
                hat_v = safe_vol(70 + (step % 2) * 20)
                if section == "breakdown":
                    hat_v = safe_vol(hat_v * 0.5)
                midi.addNote(3, 9, 42, beat_time, 0.2, hat_v)
                pedal = [0.9,0,0.7,0,0.9,0,0.7,0,0.9,0,0.7,0,0.9,0,0.7,0]
                if pedal[step_pos] > 0:
                    # 0.02 late on purpose — the lazy-left-hand DFA flam
                    midi.addNote(3, 9, 44, beat_time + 0.02, 0.2,
                                 safe_vol(pedal[step_pos] * 85))
                if step in (4, 12) and position > 0.10 \
                        and not (is_fill_bar and step == 12):
                    midi.addNote(3, 9, 39, beat_time, 0.2,
                                 get_vol(position, 70, 90))
                if step == 9 and section in ("peak", "build"):
                    midi.addNote(3, 9, 46, beat_time, 0.25,
                                 safe_vol(hat_vol - 5))

    # ── Filename — auto CVC + BPM + key, e.g. KUZ128Am.mid ────────
    scale_suffix = {
        "Minor (Aeolian)": "m", "Major": "",
        "Dorian": "dor", "Mixolydian": "mix", "Phrygian": "phr"
    }
    suffix   = scale_suffix.get(scale_name, "")
    out_name = f"{make_cvc_name()}{bpm}{key_name}{suffix}.mid"
    out_path = os.path.join(output_dir, out_name)
    os.makedirs(output_dir, exist_ok=True)
    with open(out_path, "wb") as f:
        midi.writeFile(f)
    return out_path


# ─────────────────────────────────────────────
#  GUI — matching uploaded reference layout
# ─────────────────────────────────────────────
class DFAGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("90s House Generator")
        self.root.configure(bg="#0a0a0a")
        self.root.resizable(False, False)

        BG       = "#0a0a0a"
        PANEL    = "#111111"
        ACCENT   = "#e8ff00"
        TEXT     = "#f0f0f0"
        MUTED    = "#555555"
        ENTRY_BG = "#1a1a1a"
        BORDER   = "#2a2a2a"

        title_font = ("Courier New", 22, "bold")
        label_font = ("Courier New", 9,  "bold")
        drop_font  = ("Courier New", 10)
        small_font = ("Courier New", 8)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox",
            fieldbackground=ENTRY_BG, background=ENTRY_BG,
            foreground=TEXT, selectbackground=ACCENT,
            selectforeground="#000000", bordercolor=BORDER,
            arrowcolor=ACCENT, font=drop_font)
        style.map("TCombobox", fieldbackground=[("readonly", ENTRY_BG)])

        outer = tk.Frame(root, bg=BG, padx=24, pady=20)
        outer.pack()

        tk.Label(outer, text="90s HOUSE GENERATOR",
                 font=title_font, bg=BG, fg=ACCENT
                 ).grid(row=0, column=0, columnspan=4,
                        pady=(0,4), sticky="w")
        tk.Label(outer,
                 text="90s piano house / italo / deep — through the DFA lens",
                 font=small_font, bg=BG, fg=MUTED
                 ).grid(row=1, column=0, columnspan=4,
                        sticky="w", pady=(0,16))

        def section_label(text, row, col, colspan=1):
            tk.Label(outer, text=text, font=label_font, bg=BG, fg=MUTED
                     ).grid(row=row, column=col, columnspan=colspan,
                            sticky="w", pady=(8,2))

        # ── File / Key / BPM / Length ──────────────────────────────
        section_label("FILE NAME (auto)", 2, 0)
        section_label("KEY",                 2, 1)
        section_label("BPM",                 2, 2)
        section_label("LENGTH",              2, 3)

        self.filename_var = tk.StringVar(value="CVC+BPM+KEY")
        tk.Entry(outer, textvariable=self.filename_var,
                 width=12, bg=ENTRY_BG, fg=ACCENT,
                 insertbackground=ACCENT,
                 font=("Courier New", 12, "bold"), bd=0,
                 state="readonly", readonlybackground=ENTRY_BG,
                 highlightthickness=1, highlightbackground=BORDER
                 ).grid(row=3, column=0, padx=4, pady=2,
                        sticky="ew", ipady=8)

        self.key_var = tk.StringVar(value="A")
        ttk.Combobox(outer, textvariable=self.key_var,
                     values=list(KEY_ROOTS.keys()),
                     state="readonly", width=6
                     ).grid(row=3, column=1, padx=4, pady=2,
                            sticky="ew", ipady=6)

        self.bpm_var = tk.IntVar(value=128)
        ttk.Combobox(outer, textvariable=self.bpm_var,
                     values=[118, 128, 138, 148],
                     state="readonly", width=6
                     ).grid(row=3, column=2, padx=4, pady=2,
                            sticky="ew", ipady=6)

        self.length_var = tk.IntVar(value=4)
        ttk.Combobox(outer, textvariable=self.length_var,
                     values=[3, 4, 5],
                     state="readonly", width=6
                     ).grid(row=3, column=3, padx=4, pady=2,
                            sticky="ew", ipady=6)

        # ── Scale + Structure row ──────────────────────────────────
        section_label("CHORD PROGRESSION", 4, 0, 2)
        section_label("SONG STRUCTURE",    4, 2, 2)

        self.scale_var = tk.StringVar(value="Minor (Aeolian)")
        ttk.Combobox(outer, textvariable=self.scale_var,
                     values=list(SCALES.keys()),
                     state="readonly", width=22
                     ).grid(row=5, column=0, columnspan=2,
                            padx=4, pady=2, sticky="ew", ipady=6)

        self.structure_var = tk.StringVar(value="Gradual Build")
        ttk.Combobox(outer, textvariable=self.structure_var,
                     values=list(STRUCTURE_STYLES.keys()),
                     state="readonly", width=20
                     ).grid(row=5, column=2, columnspan=2,
                            padx=4, pady=2, sticky="ew", ipady=6)

        # ── Divider ────────────────────────────────────────────────
        tk.Frame(outer, bg=BORDER, height=1).grid(
            row=6, column=0, columnspan=4, sticky="ew", pady=14)

        # ── Track dropdowns ────────────────────────────────────────
        track_configs = [
            ("TRACK 0 — LEAD / STABS",   LEAD_VARIATIONS,   "lead_var",   "Piano Stabs"),
            ("TRACK 1 — BASS",            BASS_VARIATIONS,   "bass_var",   "Octave Bounce"),
            ("TRACK 2 — LEAD SHADOW",     SHADOW_VARIATIONS, "shadow_var", "Three-Two"),
            ("TRACK 3 — DRUMS",           DRUM_VARIATIONS,   "drum_var",   "Gypsy House"),
        ]
        track_colors = ["#e8ff00", "#ff6b35", "#00d4ff", "#ff3366"]

        for i, (label, options, varname, default) in enumerate(track_configs):
            col = (i % 2) * 2
            row = 7 + (i // 2) * 3
            tk.Label(outer, text=label, font=label_font,
                     bg=BG, fg=track_colors[i]
                     ).grid(row=row, column=col, columnspan=2,
                            sticky="w", pady=(8,2), padx=4)
            var = tk.StringVar(value=default)
            setattr(self, varname, var)
            ttk.Combobox(outer, textvariable=var,
                         values=list(options.keys()),
                         state="readonly", width=26
                         ).grid(row=row+1, column=col, columnspan=2,
                                padx=4, pady=2, sticky="ew", ipady=6)

        # ── Output dir ─────────────────────────────────────────────
        tk.Frame(outer, bg=BORDER, height=1).grid(
            row=13, column=0, columnspan=4, sticky="ew", pady=14)

        self.output_dir = tk.StringVar(
            value=os.path.expanduser("~/Desktop/DFA_Output"))
        tk.Label(outer, text="OUTPUT FOLDER", font=label_font,
                 bg=BG, fg=MUTED
                 ).grid(row=14, column=0, columnspan=3,
                        sticky="w", padx=4)

        dir_frame = tk.Frame(outer, bg=BG)
        dir_frame.grid(row=15, column=0, columnspan=4,
                       sticky="ew", padx=4, pady=2)

        tk.Entry(dir_frame, textvariable=self.output_dir,
                 bg=ENTRY_BG, fg=TEXT, insertbackground=TEXT,
                 font=("Courier New", 9), bd=0,
                 highlightthickness=1, highlightbackground=BORDER,
                 width=38
                 ).pack(side="left", ipady=6, padx=(0,6))

        tk.Button(dir_frame, text="BROWSE", font=label_font,
                  bg=BORDER, fg=TEXT, activebackground=MUTED,
                  activeforeground=TEXT, bd=0, padx=10, pady=6,
                  cursor="hand2", command=self._browse_dir
                  ).pack(side="left")

        # ── Buttons ────────────────────────────────────────────────
        btn_frame = tk.Frame(outer, bg=BG)
        btn_frame.grid(row=16, column=0, columnspan=4, pady=(18,4))

        tk.Button(btn_frame, text="⚡  GENERATE",
                  font=("Courier New", 13, "bold"),
                  bg=ACCENT, fg="#000000",
                  activebackground="#ffffff", activeforeground="#000000",
                  bd=0, padx=28, pady=12, cursor="hand2",
                  command=self._generate
                  ).pack(side="left", padx=(0,10))

        tk.Button(btn_frame, text="🎲  RANDOMIZE",
                  font=("Courier New", 11, "bold"),
                  bg=PANEL, fg=ACCENT,
                  activebackground=BORDER, activeforeground=ACCENT,
                  bd=0, padx=20, pady=12, cursor="hand2",
                  highlightthickness=1, highlightbackground=BORDER,
                  command=self._randomize
                  ).pack(side="left")

        self.status_var = tk.StringVar(value="ready.")
        tk.Label(outer, textvariable=self.status_var,
                 font=small_font, bg=BG, fg=MUTED, anchor="w"
                 ).grid(row=17, column=0, columnspan=4,
                        sticky="w", padx=4, pady=(8,0))

    def _browse_dir(self):
        d = filedialog.askdirectory()
        if d:
            self.output_dir.set(d)

    def _randomize(self):
        self.key_var.set(random.choice(list(KEY_ROOTS.keys())))
        self.bpm_var.set(random.choice([118, 128, 138, 148]))
        self.scale_var.set(random.choice(list(SCALES.keys())))
        self.structure_var.set(random.choice(list(STRUCTURE_STYLES.keys())))
        self.lead_var.set(random.choice(list(LEAD_VARIATIONS.keys())))
        self.bass_var.set(random.choice(list(BASS_VARIATIONS.keys())))
        self.shadow_var.set(random.choice(list(SHADOW_VARIATIONS.keys())))
        self.drum_var.set(random.choice(list(DRUM_VARIATIONS.keys())))
        self.length_var.set(random.choice([3, 4, 5]))
        self.status_var.set("randomized — hit generate when ready.")

    def _generate(self):
        config = {
            "key":        self.key_var.get(),
            "bpm":        int(self.bpm_var.get()),
            "scale":      self.scale_var.get(),
            "lead":       self.lead_var.get(),
            "bass":       self.bass_var.get(),
            "shadow":     self.shadow_var.get(),
            "drum":       self.drum_var.get(),
            "structure":  self.structure_var.get(),
            "length":     int(self.length_var.get()),
            "output_dir": self.output_dir.get(),
        }

        self.status_var.set("generating...")
        self.root.update()

        try:
            out_path = generate_midi(config)
            self.filename_var.set(os.path.basename(out_path))
            self.status_var.set(f"✓  saved → {out_path}")
        except Exception as e:
            self.status_var.set(f"error: {e}")
            messagebox.showerror("Generation Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = DFAGeneratorApp(root)
    root.mainloop()
