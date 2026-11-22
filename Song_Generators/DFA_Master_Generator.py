#!/usr/bin/env python3
"""
MIDI Master Generator GUI
────────────────────────────────────────────────────────
One script to create all your MIDI tracks.

  1. Pick a Quick Preset   -or-   dial in your own settings
  2. Hit  ▶ GENERATE MIDI
  3. Load the .mid file into your DAW / Eurorack

Spec always enforced:
  • Instruments 0-25 only
  • 6-drum kit  (kick 36 / snare 38 / clap 39 / hihat-c 42 / hihat-o 46 / ride 51)
  • CC1 filter automation  +  CC2 bass-ducking  (resolution: 16/4/1-step or Off)
  • Lead synth one octave down
  • Bass or drums start from bar 1
  • Filename format:  [8chars][key][bpm].mid
────────────────────────────────────────────────────────
"""

from midiutil import MIDIFile
import random
import os
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox

# ─────────────────────────────────────────────────────────────────────────────
#  PRESET LIBRARY
# ─────────────────────────────────────────────────────────────────────────────

# 16-step bassline patterns  (-999 = rest)
# Each step is a 16th note; semitone offset from root
BASS_PRESETS = {
    "Blue Monday":      [ 0,-999,  0,  3,  5,  7,  5,  3,  0,-999,  0,  3,  5,  7,  5,  3],
    "Dark UK Garage":   [ 0,-999,  0,  0, -5,-999, -5,  0, -2,-999, -2, -2, -7,-999, -7, -2],
    "Driving Disco":    [ 0,  0,-999,  7,  5,-999,  5,  3,  0,  0,-999,  7,  5,-999,  5,  0],
    "Minimal Pulse":    [ 0,-999,-999,-999,  0,-999,-999,-999,  0,-999,-999,-999,  7,-999,-999,-999],
    "Funky":            [ 0,-999,  3,-999,  5,  3,-999,  0, -2,-999,  0,-999,  3,  5,  3,-999],
    "Simple Root":      [ 0,-999,-999,-999,  7,-999,-999,-999,  5,-999,-999,-999,  3,-999,-999,-999],
    "Offbeat":          [-999,  0,-999,  0,-999,  7,-999,  5,-999,  0,-999,  0,-999,  5,-999,  3],
    "Hypnotic Repeat":  [ 0,  0,-999,  0,  3,  0,-999,  0,  0,  0,-999,  0,  5,  0,-999,  0],
}

# 16-step arp / lead patterns (semitone offset from root, one octave down applied in engine)
ARP_PRESETS = {
    "Blue Monday":      [ 0,  7, 12,  7,  3,  7, 12,  7,  0,  7, 12,  7,  3,  7, 12,  7],
    "Dark Garage":      [ 0,  3,  7,  3,  2,  5,  7,  5,  0,  3,  7,  3,  2,  5,  7,  2],
    "Cosmic Disco":     [ 0,  4,  7, 12,  7,  4,  0,  4,  7, 12, 14, 12,  7,  4,  7,  0],
    "Ascending Run":    [ 0,  2,  3,  5,  7,  8, 10, 12, 10,  8,  7,  5,  3,  2,  0, -1],
    "Hypnotic":         [ 0,  3,  0,  7,  0,  3,  0,  5,  0,  3,  0,  7,  0,  5,  0,  3],
    "Weird Fishes":     [ 0,  5,  7, 12,  7,  5,  3,  0,  2,  5,  7, 10,  7,  5,  2,  0],
    "Simple Octave":    [ 0,  0, 12, 12,  7,  7, 12, 12,  0,  0, 12, 12,  5,  5,  7,  7],
    "Drone Stab":       [ 0,-999,-999,-999,  0,-999,  7,-999,  0,-999,-999,-999,  5,-999,  7,-999],
}

# Chord progressions – list of 4 chord shapes, each a list of semitone intervals
# Each shape is held for 2 bars; full cycle = 8 bars
CHORD_PRESETS = {
    "Blue Monday (Dm-G)":    [[0,3,7,10],[0,3,7,10],[5,9,12,16],[5,9,12,16]],
    "Minor Loop (Cm7)":      [[0,3,7,10],[0,3,7,10],[0,3,7,10],[0,3,7,10]],
    "i – bVII – bVI – bVII": [[0,3,7],  [-2,1,5],  [-5,-2,2],  [-2,1,5]],
    "Dorian (i – IV)":       [[0,3,7,10],[0,3,7,10],[5,9,14,17],[5,9,14,17]],
    "Phrygian (i – bII)":    [[0,3,7],  [1,5,8],   [0,3,7],    [1,5,8]],
    "Just Root (Minimal)":   [[0],      [0],        [0],        [0]],
    "Power Chords":          [[0,7],    [0,7],      [5,12],     [7,14]],
    "Two Chord Throb":       [[0,3,7],  [0,3,7],   [-5,-2,2],  [-5,-2,2]],
}

# Root note options  (label, MIDI note number)
ROOT_NOTES = [
    ("C2  (36)", 36), ("C#2 (37)", 37), ("D2  (38)", 38), ("D#2 (39)", 39),
    ("E2  (40)", 40), ("F2  (41)", 41), ("F#2 (42)", 42), ("G2  (43)", 43),
    ("G#2 (44)", 44), ("A2  (45)", 45), ("A#2 (46)", 46), ("B2  (47)", 47),
    ("C3  (48)", 48), ("C#3 (49)", 49), ("D3  (50)", 50), ("D#3 (51)", 51),
    ("E3  (52)", 52), ("F3  (53)", 53), ("F#3 (54)", 54), ("G3  (55)", 55),
    ("G#3 (56)", 56), ("A3  (57)", 57), ("A#3 (58)", 58), ("B3  (59)", 59),
    ("C4  (60)", 60), ("D4  (62)", 62),
]

# Instruments 0-25 only (DFA requirement)
INSTRUMENTS = [
    ("0  – Piano",           0), ("1  – Bright Piano",    1), ("2  – Electric Grand",  2),
    ("3  – Honky Tonk",      3), ("4  – Electric Piano 1",4), ("5  – Electric Piano 2",5),
    ("6  – Harpsichord",     6), ("7  – Clavinet",         7), ("8  – Celesta",          8),
    ("9  – Glockenspiel",    9), ("10 – Music Box",       10), ("11 – Vibraphone",      11),
    ("12 – Marimba",        12), ("13 – Xylophone",       13), ("14 – Tubular Bell",    14),
    ("15 – Dulcimer",       15), ("16 – Drawbar Organ",   16), ("17 – Perc Organ",      17),
    ("18 – Rock Organ",     18), ("19 – Church Organ",    19), ("20 – Reed Organ",      20),
    ("21 – Accordion",      21), ("22 – Harmonica",       22), ("23 – Tango Accordion", 23),
    ("24 – Nylon Guitar",   24), ("25 – Steel Guitar",    25),
]

# Quick presets – each fully populates all controls
#   root_idx  = index into ROOT_NOTES list
#   lead/bass/pad_inst = index into INSTRUMENTS list
QUICK_PRESETS = {
    "Blue Monday": {
        "track_name": "bluemon", "bpm": "118", "root_idx": 14,   # D3 (50)
        "key_name": "Dm",        "length": "5.5",
        "bass": "Blue Monday",   "arp": "Blue Monday",  "chord": "Blue Monday (Dm-G)",
        "density": "Busy",       "lead_inst": 19, "bass_inst": 3, "pad_inst": 20,
    },
    "Dark Garage": {
        "track_name": "darkgarage", "bpm": "128", "root_idx": 12,  # C3 (48)
        "key_name": "Cm",           "length": "8.0",
        "bass": "Dark UK Garage",   "arp": "Dark Garage", "chord": "i – bVII – bVI – bVII",
        "density": "Busy",          "lead_inst": 19, "bass_inst": 4, "pad_inst": 16,
    },
    "Cosmic Disco": {
        "track_name": "cosmic",  "bpm": "118", "root_idx": 16,   # E3 (52)
        "key_name": "Em",        "length": "8.0",
        "bass": "Driving Disco", "arp": "Cosmic Disco", "chord": "Dorian (i – IV)",
        "density": "Busy",       "lead_inst": 11, "bass_inst": 0, "pad_inst": 20,
    },
    "Weird Fishes": {
        "track_name": "wrdfish",  "bpm": "108", "root_idx": 15,   # D#3 (51)
        "key_name": "Ebm",        "length": "7.0",
        "bass": "Funky",          "arp": "Weird Fishes", "chord": "Phrygian (i – bII)",
        "density": "Busy",        "lead_inst": 11, "bass_inst": 1, "pad_inst": 8,
    },
    "Minimal": {
        "track_name": "minimal",  "bpm": "118", "root_idx": 12,    # C3 (48)
        "key_name": "Cm",         "length": "8.0",
        "bass": "Minimal Pulse",  "arp": "Drone Stab", "chord": "Just Root (Minimal)",
        "density": "Sparse",      "lead_inst": 7, "bass_inst": 3, "pad_inst": 17,
    },
    "Hypnotic House": {
        "track_name": "hypnotic", "bpm": "128", "root_idx": 12,    # C3 (48)
        "key_name": "Cm",         "length": "8.0",
        "bass": "Hypnotic Repeat","arp": "Hypnotic", "chord": "Minor Loop (Cm7)",
        "density": "Medium",      "lead_inst": 16, "bass_inst": 3, "pad_inst": 18,
    },
}

# ─────────────────────────────────────────────────────────────────────────────
#  MIDI ENGINE
# ─────────────────────────────────────────────────────────────────────────────

def generate_midi(config, log_cb):
    """
    Core generation engine.

    config keys:
        bpm, root_note, length (float, minutes), density ("Busy"/"Medium"/"Sparse"),
        bass_pattern, arp_pattern, chord_progression,
        lead_inst, bass_inst, pad_inst, output_path
    log_cb: callable(str) for progress messages
    """
    bpm              = int(config["bpm"])
    root_note        = int(config["root_note"])
    length_minutes   = float(config["length"])
    density          = config["density"]
    cc_res           = config.get("cc_res", "4-step")  # "16-step" / "4-step" / "1-step" / "Off"
    bass_pattern     = config["bass_pattern"]   # list[int], 16 steps
    arp_pattern      = config["arp_pattern"]    # list[int], 16 steps
    chord_prog       = config["chord_progression"]  # list[list[int]]
    lead_inst        = int(config["lead_inst"])
    bass_inst        = int(config["bass_inst"])
    pad_inst         = int(config["pad_inst"])
    output_path      = config["output_path"]

    beats_per_bar    = 4
    total_bars       = int(length_minutes * bpm / beats_per_bar)

    log_cb(f"  {total_bars} bars  ·  {bpm} BPM  ·  root MIDI {root_note}  ·  {density} density")

    # ── Create MIDI (4 tracks, Format 1) ─────────────────────────────────────
    midi = MIDIFile(4, file_format=1)
    for t in range(4):
        midi.addTempo(t, 0, bpm)

    midi.addProgramChange(0, 0, 0, lead_inst)   # Lead synth
    midi.addProgramChange(1, 1, 0, bass_inst)   # Bass
    midi.addProgramChange(2, 2, 0, pad_inst)    # Pads

    # ── Helpers ───────────────────────────────────────────────────────────────
    def clamp(v, lo=0, hi=127):
        return max(lo, min(hi, int(v)))

    def valid(note):
        return 0 <= note <= 127

    active = {0: {}, 1: {}, 2: {}, 3: {}}   # track → {note: end_time}

    def note(track, ch, pitch, start, dur, vel):
        """Add a note, preventing overlaps on same track+pitch."""
        if not valid(pitch):
            return
        vel = clamp(vel)
        n = active[track]
        if pitch in n and n[pitch] > start + 0.01:
            return
        midi.addNote(track, ch, pitch, start, dur, vel)
        n[pitch] = start + dur

    # ── Song structure ────────────────────────────────────────────────────────
    # Each tuple: (name, start_fraction, end_fraction, energy 0-1)
    STRUCTURE = [
        ("intro",     0.00, 0.15, 0.30),
        ("buildup",   0.15, 0.25, 0.75),
        ("drop",      0.25, 0.50, 1.00),
        ("breakdown", 0.50, 0.65, 0.40),
        ("buildup2",  0.65, 0.75, 0.80),
        ("drop2",     0.75, 0.90, 1.00),
        ("outro",     0.90, 1.00, 0.20),
    ]

    def get_section_energy(pos):
        for name, s, e, en in STRUCTURE:
            if s <= pos < e:
                return name, en
        return "outro", 0.20

    # ── CC Automation (filter + ducking, resolution-controlled) ──────────────
    def cc_automation(bar, section, energy):
        if cc_res == "Off":
            return

        pos = bar / total_bars

        # Which 16th-note steps we actually emit CC on
        if cc_res == "16-step":
            steps = list(range(16))          # every 16th note
        elif cc_res == "4-step":
            steps = [0, 4, 8, 12]            # one per beat — sweet spot for Eurorack
        else:                                # "1-step"
            steps = [0]                      # one value per bar

        # ── CC1 – Filter sweep (Track 0, Ch 0) ───────────────────────────────
        # Build a full 16-value table, then sample only the steps we need
        if section == "intro":
            c1_full = [clamp(int(40 * energy * i / 15)) for i in range(16)]
        elif section in ("buildup", "buildup2"):
            c1_full = [clamp(20 + int(70 * energy * i / 15)) for i in range(16)]
        elif section in ("drop", "drop2"):
            c1_full = [20,50,30,60, 35,65,40,70, 50,55,35,45, 30,60,40,35]
        elif section == "breakdown":
            c1_full = [5,15,25,35, 45,55,65,75, 80,70,60,50, 40,30,20,10]
        else:   # outro
            fade = max(0.0, 1.0 - (pos - 0.90) / 0.10)
            c1_full = [clamp(int(30 * fade))] * 16

        for step in steps:
            midi.addControllerEvent(0, 0, bar * 4 + step * 0.25, 1, clamp(c1_full[step]))

        # ── CC2 – Bass Ducking (Track 1, Ch 1) ───────────────────────────────
        duck_floor = {
            "intro": 90, "buildup": 65, "drop": 20,
            "breakdown": 100, "buildup2": 55, "drop2": 15, "outro": 80
        }.get(section, 80)

        if density == "Busy":
            kick_steps = [0, 3, 6, 8, 12, 15]
        elif density == "Medium":
            kick_steps = [0, 3, 8, 12]
        else:
            kick_steps = [0, 8]

        c2_full = [127] * 16
        for k in kick_steps:
            c2_full[k] = duck_floor
            if k + 1 < 16:
                c2_full[k + 1] = clamp(duck_floor + int((127 - duck_floor) * 0.6))
            if k + 2 < 16:
                c2_full[k + 2] = clamp(duck_floor + int((127 - duck_floor) * 0.85))

        for step in steps:
            midi.addControllerEvent(1, 1, bar * 4 + step * 0.25, 2, c2_full[step])

    # ── Main loop ─────────────────────────────────────────────────────────────
    for bar in range(total_bars):
        t_bar  = bar * 4.0
        pos    = bar / total_bars
        section, energy = get_section_energy(pos)

        if bar % 16 == 0:
            log_cb(f"  Bar {bar:>4}/{total_bars}  [{section}]")

        cc_automation(bar, section, energy)

        # Chord shape for this bar (cycle every 2 bars)
        chord_idx = (bar // 2) % len(chord_prog)
        chord     = chord_prog[chord_idx]

        # ──────────────────────────────────────────────────────────────────────
        #  TRACK 3  —  DRUMS  (Channel 9, DFA 6-drum kit)
        # ──────────────────────────────────────────────────────────────────────
        # Kick (36)
        in_early_intro = (section == "intro" and bar < int(total_bars * 0.05))
        if not in_early_intro:
            if section in ("drop", "drop2"):
                if density == "Busy":
                    kick_steps = [0, 3, 6, 8, 12, 15]
                elif density == "Medium":
                    kick_steps = [0, 3, 8, 12]
                else:
                    kick_steps = [0, 8]
            elif section == "breakdown":
                kick_steps = [0] if bar % 2 == 0 else []
            elif section in ("buildup", "buildup2"):
                # Kick density grows through the buildup
                if density != "Sparse":
                    kick_steps = [0, 8, 12] if bar % 2 == 1 else [0, 8]
                else:
                    kick_steps = [0, 8]
            else:
                kick_steps = [0, 8]

            for k in kick_steps:
                kv = clamp(int(110 * energy) + random.randint(-5, 5))
                note(3, 9, 36, t_bar + k * 0.25, 0.20, kv)

        # Snare (38) – beats 2 & 4  =  steps 4 & 12
        snare_active = not (section == "intro" and bar < int(total_bars * 0.10))
        if snare_active:
            for k in [4, 12]:
                if section == "breakdown" and bar % 4 < 2:
                    continue
                sv = clamp(int(100 * energy) + random.randint(-5, 5))
                note(3, 9, 38, t_bar + k * 0.25, 0.20, sv)
                # Clap layer on drops (39)
                if section in ("drop", "drop2") and density in ("Busy", "Medium"):
                    note(3, 9, 39, t_bar + k * 0.25 + 0.01, 0.15, clamp(sv - 20))

        # Hi-hats
        hat_active = not (section == "intro" and bar < int(total_bars * 0.08))
        if hat_active:
            if density == "Busy":
                # 16th-note grid with varying velocity; open hat every 3 steps in drops
                pattern = [1.0,0.55,0.80,0.50, 1.0,0.65,0.80,0.55,
                           1.0,0.55,0.80,0.50, 1.0,0.65,0.80,0.45]
                for k, vol in enumerate(pattern):
                    if vol <= 0:
                        continue
                    hv = clamp(int(vol * 92 * energy))
                    if section in ("drop", "drop2") and k % 3 == 0:
                        note(3, 9, 46, t_bar + k * 0.25, 0.15, hv)  # open hat
                    else:
                        note(3, 9, 42, t_bar + k * 0.25, 0.10, hv)  # closed hat
            elif density == "Medium":
                for k in range(0, 16, 2):   # 8th notes
                    hv = clamp(int(78 * energy) + random.randint(-5, 5))
                    note(3, 9, 42, t_bar + k * 0.25, 0.10, hv)
            else:                           # Sparse – quarter notes
                for k in range(0, 16, 4):
                    hv = clamp(int(65 * energy))
                    note(3, 9, 42, t_bar + k * 0.25, 0.10, hv)

        # Ride accent (51) – every 4 bars in drops, Busy only
        if density == "Busy" and section in ("drop", "drop2") and bar % 4 == 3:
            note(3, 9, 51, t_bar + 10 * 0.25, 0.10, 82)

        # ──────────────────────────────────────────────────────────────────────
        #  TRACK 1  —  BASS  (Channel 1)  — starts from bar 0 per DFA spec
        # ──────────────────────────────────────────────────────────────────────
        for step, semi in enumerate(bass_pattern):
            if semi == -999:
                continue
            bt = t_bar + step * 0.25
            bn = root_note + semi - 12   # one octave below root

            if section in ("drop", "drop2"):
                bv = clamp(int(118 * energy) + random.randint(-4, 4))
            elif section == "breakdown":
                bv = clamp(int(82 * energy) + random.randint(-4, 4))
            else:
                bv = clamp(int(105 * energy) + random.randint(-4, 4))

            dur = 0.20 if step % 2 == 0 else 0.14
            note(1, 1, bn, bt, dur, bv)

        # ──────────────────────────────────────────────────────────────────────
        #  TRACK 0  —  LEAD ARP  (Channel 0)
        #  Enters after first ~8% of song.  One octave down per DFA spec.
        # ──────────────────────────────────────────────────────────────────────
        if pos >= 0.08:
            for step, semi in enumerate(arp_pattern):
                bt = t_bar + step * 0.25
                ln = root_note + semi - 12   # DFA: one octave down

                lv = clamp(int(88 * energy) + random.randint(-8, 8))
                note(0, 0, ln, bt, 0.18, lv)

                # In Busy drops, add a second layer at original octave (softer)
                if density == "Busy" and section in ("drop", "drop2") and pos > 0.40:
                    ln2 = root_note + semi
                    if valid(ln2):
                        note(0, 0, ln2, bt, 0.12, clamp(lv - 28))

        # ──────────────────────────────────────────────────────────────────────
        #  TRACK 2  —  PAD / CHORD STABS  (Channel 2)
        #  Every 2 bars once past 20% of the track
        # ──────────────────────────────────────────────────────────────────────
        if pos >= 0.20 and bar % 2 == 0:
            pv = clamp(int(72 * energy))
            dur_pad = 3.6 if section == "breakdown" else 1.75
            for i, interval in enumerate(chord):
                pn = root_note + interval + 12   # one octave above root
                if valid(pn):
                    note(2, 2, pn, t_bar, dur_pad, clamp(pv - i * 8))

        # Atmospheric high notes in breakdown
        if section == "breakdown" and bar % 4 == 0:
            for interval in chord[:2]:
                an = root_note + interval + 24
                if valid(an):
                    note(2, 2, an, t_bar, 3.8, clamp(int(58 * energy)))

    # ── Write file ────────────────────────────────────────────────────────────
    out_dir = os.path.dirname(output_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    log_cb(f"  Writing → {output_path}")
    with open(output_path, "wb") as fh:
        midi.writeFile(fh)

    log_cb("  Done!")
    return True


# ─────────────────────────────────────────────────────────────────────────────
#  GUI
# ─────────────────────────────────────────────────────────────────────────────

class DFAMasterGUI:

    BG       = "#1e1e2e"
    BG2      = "#181825"
    SURFACE  = "#313244"
    TEXT     = "#cdd6f4"
    SUBTEXT  = "#6c7086"
    BLUE     = "#89b4fa"
    GREEN    = "#a6e3a1"
    TEAL     = "#94e2d5"
    LAVENDER = "#cba6f7"
    CYAN     = "#89dceb"

    def __init__(self, root):
        self.root = root
        self.root.title("MIDI Master Generator")
        self.root.configure(bg=self.BG)
        self.root.minsize(780, 680)
        self._apply_styles()
        self._build_ui()
        self._load_preset("Blue Monday")

    # ── Theming ──────────────────────────────────────────────────────────────
    def _apply_styles(self):
        s = ttk.Style()
        s.theme_use("clam")
        bg, bg2, surf, text, blue = self.BG, self.BG2, self.SURFACE, self.TEXT, self.BLUE

        s.configure(".",          background=bg, foreground=text,  font=("Helvetica", 10))
        s.configure("TFrame",     background=bg)
        s.configure("TLabel",     background=bg, foreground=text)
        s.configure("TLabelframe",           background=bg,  foreground=blue)
        s.configure("TLabelframe.Label",     background=bg,  foreground=blue,
                    font=("Helvetica", 10, "bold"))
        s.configure("TCombobox",  fieldbackground=surf, background=surf,
                    foreground=text, selectbackground=surf, selectforeground=text)
        s.configure("TEntry",     fieldbackground=surf, foreground=text,
                    insertcolor=text)
        s.configure("TButton",    background=surf, foreground=text, padding=4)
        s.map("TButton",          background=[("active", "#45475a")])

        s.configure("Gen.TButton",  background=self.GREEN,   foreground=bg2,
                    font=("Helvetica", 13, "bold"), padding=8)
        s.map("Gen.TButton",        background=[("active", self.TEAL),
                                                ("disabled", "#45475a")])

        s.configure("Preset.TButton", background=surf, foreground=self.CYAN,
                    font=("Helvetica", 9), padding=4)
        s.map("Preset.TButton",       background=[("active", "#45475a")])

        s.configure("Rand.TButton",   background=surf, foreground=self.LAVENDER,
                    font=("Helvetica", 9), padding=4)
        s.map("Rand.TButton",         background=[("active", "#45475a")])

    # ── UI Construction ───────────────────────────────────────────────────────
    def _build_ui(self):
        P = dict(padx=8, pady=4)

        # Title
        hdr = tk.Frame(self.root, bg=self.BG2, pady=10)
        hdr.pack(fill="x")
        tk.Label(hdr, text="MIDI MASTER GENERATOR",
                 bg=self.BG2, fg=self.LAVENDER,
                 font=("Helvetica", 17, "bold")).pack()
        tk.Label(hdr, text="pick a preset  →  tweak  →  generate",
                 bg=self.BG2, fg=self.SUBTEXT, font=("Helvetica", 9)).pack()

        # Main content
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill="both", expand=True)
        main.columnconfigure(0, weight=1)
        main.columnconfigure(1, weight=1)

        left  = ttk.Frame(main); left.grid( row=0, column=0, sticky="nsew", padx=(0,5))
        right = ttk.Frame(main); right.grid(row=0, column=1, sticky="nsew", padx=(5,0))

        # ── LEFT: Track Info ─────────────────────────────────────────────────
        info = ttk.LabelFrame(left, text="TRACK INFO", padding=8)
        info.pack(fill="x", **P)
        info.columnconfigure(1, weight=1)

        self._row(info, 0, "Track Name:",
                  "track_name_entry", entry_default="mytrack", width=18)
        self._row(info, 1, "BPM:",
                  "bpm_var", combo=True, values=["108","118","128"],
                  default="118", width=8)
        self._row(info, 2, "Root Note:",
                  "root_combo_var", combo=True,
                  values=[lbl for lbl, _ in ROOT_NOTES], width=16, state="readonly")
        self.root_combo_var.set(ROOT_NOTES[12][0])   # default C3

        self._row(info, 3, "Key (for filename):",
                  "key_name_entry", entry_default="Cm", width=8)
        self._row(info, 4, "Length (minutes):",
                  "length_var", combo=True,
                  values=["4.0","5.0","5.5","6.0","7.0","8.0","9.0"],
                  default="8.0", width=8)

        # ── LEFT: Instruments ────────────────────────────────────────────────
        inst = ttk.LabelFrame(left, text="INSTRUMENTS  (0–25)", padding=8)
        inst.pack(fill="x", **P)
        inst.columnconfigure(1, weight=1)

        inst_labels = [lbl for lbl, _ in INSTRUMENTS]
        self._row(inst, 0, "Lead Synth:", "lead_inst_var",
                  combo=True, values=inst_labels, width=22, state="readonly")
        self._row(inst, 1, "Bass:",       "bass_inst_var",
                  combo=True, values=inst_labels, width=22, state="readonly")
        self._row(inst, 2, "Pads:",       "pad_inst_var",
                  combo=True, values=inst_labels, width=22, state="readonly")

        # ── RIGHT: Patterns ──────────────────────────────────────────────────
        pat = ttk.LabelFrame(right, text="PATTERNS", padding=8)
        pat.pack(fill="x", **P)
        pat.columnconfigure(1, weight=1)

        self._row(pat, 0, "Bass Line:",
                  "bass_pat_var", combo=True,
                  values=list(BASS_PRESETS.keys()), width=22, state="readonly")
        self._row(pat, 1, "Lead / Arp:",
                  "arp_pat_var", combo=True,
                  values=list(ARP_PRESETS.keys()), width=22, state="readonly")
        self._row(pat, 2, "Chord Prog:",
                  "chord_var", combo=True,
                  values=list(CHORD_PRESETS.keys()), width=24, state="readonly")

        ttk.Label(pat, text="Density:",
                  foreground=self.SUBTEXT).grid(row=3, column=0, sticky="w", pady=3)
        self.density_var = tk.StringVar(value="Busy")
        density_frame = ttk.Frame(pat)
        density_frame.grid(row=3, column=1, sticky="w")
        for val in ("Busy", "Medium", "Sparse"):
            tk.Radiobutton(density_frame, text=val,
                           variable=self.density_var, value=val,
                           bg=self.BG, fg=self.TEXT, selectcolor=self.SURFACE,
                           activebackground=self.BG, activeforeground=self.CYAN,
                           font=("Helvetica", 10)).pack(side="left", padx=6)

        ttk.Label(pat, text="CC (filter/duck):",
                  foreground=self.SUBTEXT).grid(row=4, column=0, sticky="w", pady=3)
        self.cc_res_var = tk.StringVar(value="4-step")
        cc_frame = ttk.Frame(pat)
        cc_frame.grid(row=4, column=1, sticky="w")
        for val, tip in (("16-step","most data"), ("4-step","sweet spot"),
                         ("1-step","minimal"), ("Off","none")):
            tk.Radiobutton(cc_frame, text=val,
                           variable=self.cc_res_var, value=val,
                           bg=self.BG, fg=self.TEXT, selectcolor=self.SURFACE,
                           activebackground=self.BG, activeforeground=self.CYAN,
                           font=("Helvetica", 10)).pack(side="left", padx=6)

        # ── RIGHT: Quick Presets ─────────────────────────────────────────────
        pf = ttk.LabelFrame(right, text="QUICK PRESETS", padding=8)
        pf.pack(fill="x", **P)

        names = list(QUICK_PRESETS.keys())
        for i, name in enumerate(names):
            ttk.Button(pf, text=name, style="Preset.TButton",
                       command=lambda n=name: self._load_preset(n)
                       ).grid(row=i//3, column=i%3, padx=3, pady=3, sticky="ew")
        for c in range(3):
            pf.columnconfigure(c, weight=1)

        # Randomise button
        ttk.Button(pf, text="🎲  Randomise Patterns", style="Rand.TButton",
                   command=self._randomise).grid(row=2, column=0, columnspan=3,
                   padx=3, pady=6, sticky="ew")

        # ── Output + Generate ────────────────────────────────────────────────
        outf = ttk.LabelFrame(main, text="OUTPUT", padding=8)
        outf.grid(row=1, column=0, columnspan=2, sticky="ew", padx=8, pady=4)
        outf.columnconfigure(1, weight=1)

        default_out = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "output")
        self.output_dir = tk.StringVar(value=default_out)
        ttk.Label(outf, text="Folder:").grid(row=0, column=0, sticky="w")
        ttk.Entry(outf, textvariable=self.output_dir).grid(
            row=0, column=1, sticky="ew", padx=6)
        ttk.Button(outf, text="Browse…",
                   command=self._browse).grid(row=0, column=2)

        gen_frame = ttk.Frame(main)
        gen_frame.grid(row=2, column=0, columnspan=2, pady=8)

        self.gen_btn = ttk.Button(gen_frame, text="▶   GENERATE MIDI",
                                   style="Gen.TButton",
                                   command=self._start_generation)
        self.gen_btn.pack(ipadx=24, ipady=6)

        self.fname_label = tk.Label(gen_frame, text="",
                                     bg=self.BG, fg=self.GREEN,
                                     font=("Courier", 10))
        self.fname_label.pack(pady=3)

        # ── Log ──────────────────────────────────────────────────────────────
        logf = ttk.LabelFrame(main, text="LOG", padding=6)
        logf.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=8, pady=4)
        main.rowconfigure(3, weight=1)

        self.log = scrolledtext.ScrolledText(
            logf, height=9, bg=self.BG2, fg=self.GREEN,
            font=("Courier", 9), state="disabled",
            insertbackground=self.TEXT, relief="flat")
        self.log.pack(fill="both", expand=True)

    # ── Helper to create a labelled row (entry or combobox) ──────────────────
    def _row(self, parent, row, label_text, attr, entry_default="",
             combo=False, values=None, default=None, width=20, state="normal"):
        ttk.Label(parent, text=label_text,
                  foreground=self.SUBTEXT).grid(row=row, column=0, sticky="w", pady=3)
        if combo:
            var = tk.StringVar(value=default or (values[0] if values else ""))
            w   = ttk.Combobox(parent, textvariable=var, values=values or [],
                               width=width, state=state)
            w.grid(row=row, column=1, sticky="ew", padx=4, pady=2)
            setattr(self, attr, var)
            setattr(self, attr + "_widget", w)
        else:
            w = ttk.Entry(parent, width=width)
            w.insert(0, entry_default)
            w.grid(row=row, column=1, sticky="ew", padx=4, pady=2)
            setattr(self, attr, w)      # the widget itself

    # ── Logging (thread-safe) ─────────────────────────────────────────────────
    def _log(self, msg):
        def _inner():
            self.log.configure(state="normal")
            self.log.insert("end", msg + "\n")
            self.log.see("end")
            self.log.configure(state="disabled")
        self.root.after(0, _inner)

    # ── Browse for output folder ──────────────────────────────────────────────
    def _browse(self):
        d = filedialog.askdirectory(initialdir=self.output_dir.get())
        if d:
            self.output_dir.set(d)

    # ── Load a Quick Preset ───────────────────────────────────────────────────
    def _load_preset(self, name):
        p = QUICK_PRESETS[name]

        # Track info
        self.track_name_entry.delete(0, "end")
        self.track_name_entry.insert(0, p["track_name"])
        self.bpm_var.set(p["bpm"])
        self.root_combo_var_widget.current(p["root_idx"])   # index-based, avoids string mismatch
        self.key_name_entry.delete(0, "end")
        self.key_name_entry.insert(0, p["key_name"])
        self.length_var.set(p["length"])

        # Patterns — use index so special characters never cause a mismatch
        bass_keys  = list(BASS_PRESETS.keys())
        arp_keys   = list(ARP_PRESETS.keys())
        chord_keys = list(CHORD_PRESETS.keys())
        self.bass_pat_var_widget.current(bass_keys.index(p["bass"]))
        self.arp_pat_var_widget.current(arp_keys.index(p["arp"]))
        self.chord_var_widget.current(chord_keys.index(p["chord"]))
        self.density_var.set(p["density"])

        # Instruments — index directly into list
        self.lead_inst_var_widget.current(p["lead_inst"])
        self.bass_inst_var_widget.current(p["bass_inst"])
        self.pad_inst_var_widget.current(p["pad_inst"])

        self._log(f"Loaded preset: {name}")

    # ── Randomise patterns only ───────────────────────────────────────────────
    def _randomise(self):
        bass_keys  = list(BASS_PRESETS.keys())
        arp_keys   = list(ARP_PRESETS.keys())
        chord_keys = list(CHORD_PRESETS.keys())
        self.bass_pat_var_widget.current(random.randint(0, len(bass_keys)  - 1))
        self.arp_pat_var_widget.current( random.randint(0, len(arp_keys)   - 1))
        self.chord_var_widget.current(   random.randint(0, len(chord_keys) - 1))
        self.density_var.set(random.choice(["Busy", "Medium", "Sparse"]))
        self._log("Patterns randomised — hit Generate when ready.")

    # ── Build DFA filename ────────────────────────────────────────────────────
    def _filename(self):
        raw  = self.track_name_entry.get()
        name = ''.join(c for c in raw.lower() if c.isalnum())[:8].ljust(8,"x")
        key  = (self.key_name_entry.get().strip() or "Cm")
        bpm  = self.bpm_var.get()
        return f"{name}{key}{bpm}.mid"

    # ── Gather config and fire off background thread ──────────────────────────
    def _start_generation(self):
        self._log("─" * 52)

        # ── Validate / collect (all index-based — no string matching) ────────
        try:
            bpm      = int(self.bpm_var.get())
            root_note = ROOT_NOTES[self.root_combo_var_widget.current()][1]
            length   = float(self.length_var.get())
            bass_keys  = list(BASS_PRESETS.keys())
            arp_keys   = list(ARP_PRESETS.keys())
            chord_keys = list(CHORD_PRESETS.keys())
            bass_nm  = bass_keys[ self.bass_pat_var_widget.current()]
            arp_nm   = arp_keys[  self.arp_pat_var_widget.current()]
            chord_nm = chord_keys[self.chord_var_widget.current()]
            density  = self.density_var.get()
            lead_inst = INSTRUMENTS[self.lead_inst_var_widget.current()][1]
            bass_inst = INSTRUMENTS[self.bass_inst_var_widget.current()][1]
            pad_inst  = INSTRUMENTS[self.pad_inst_var_widget.current()][1]
        except Exception as exc:
            messagebox.showerror("Input Error", str(exc))
            return

        if not bass_nm or not arp_nm or not chord_nm:
            messagebox.showerror("Missing Pattern",
                "Please select a Bass, Arp, and Chord preset.")
            return

        fname       = self._filename()
        output_path = os.path.join(self.output_dir.get(), fname)
        self.fname_label.config(text=f"→  {fname}")
        self._log(f"File    : {fname}")
        self._log(f"Folder  : {self.output_dir.get()}")

        config = {
            "bpm"             : bpm,
            "root_note"       : root_note,
            "length"          : length,
            "bass_pattern"    : BASS_PRESETS[bass_nm],
            "arp_pattern"     : ARP_PRESETS[arp_nm],
            "chord_progression": CHORD_PRESETS[chord_nm],
            "density"         : density,
            "cc_res"          : self.cc_res_var.get(),
            "lead_inst"       : lead_inst,
            "bass_inst"       : bass_inst,
            "pad_inst"        : pad_inst,
            "output_path"     : output_path,
        }

        self.gen_btn.config(state="disabled", text="Generating…")

        def run():
            try:
                generate_midi(config, self._log)
                def done():
                    self.gen_btn.config(state="normal", text="▶   GENERATE MIDI")
                    self._log(f"✓  {fname}  created successfully.")
                    messagebox.showinfo("Done!", f"MIDI file created:\n\n{fname}\n\n{output_path}")
                self.root.after(0, done)
            except Exception as exc:
                def err():
                    self.gen_btn.config(state="normal", text="▶   GENERATE MIDI")
                    self._log(f"✗  Error: {exc}")
                    messagebox.showerror("Generation Error", str(exc))
                self.root.after(0, err)

        threading.Thread(target=run, daemon=True).start()


# ─────────────────────────────────────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()
    DFAMasterGUI(root)
    root.mainloop()
