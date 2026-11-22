from midiutil import MIDIFile
import random
import math
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

# ─────────────────────────────────────────────
#  SCALES & CHORD PROGRESSIONS
# ─────────────────────────────────────────────
SCALES = {
    "Minor (Aeolian)": [0, 2, 3, 5, 7, 8, 10],
    "Major":           [0, 2, 4, 5, 7, 9, 11],
    "Dorian":          [0, 2, 3, 5, 7, 9, 10],
    "Mixolydian":      [0, 2, 4, 5, 7, 9, 10],
    "Phrygian":        [0, 1, 3, 5, 7, 8, 10],
}

CHORD_PROGRESSIONS = {
    "Minor (Aeolian)": [[0,3,7],[5,8,12],[3,7,10],[7,10,14]],
    "Major":           [[0,4,7],[5,9,12],[7,11,14],[4,7,11]],
    "Dorian":          [[0,3,7],[5,9,12],[7,10,14],[3,7,10]],
    "Mixolydian":      [[0,4,7],[5,9,12],[7,10,14],[4,7,11]],
    "Phrygian":        [[0,3,7],[1,5,8],[3,7,10],[5,8,12]],
}

KEY_ROOTS = {
    "C": 48, "C#": 49, "D": 50, "D#": 51, "E": 52,
    "F": 53, "F#": 54, "G": 55, "G#": 56, "A": 57,
    "A#": 58, "B": 59,
}

# ─────────────────────────────────────────────
#  LEAD PATTERNS
#  5 original styles inspired by project files
#  -999 = rest
# ─────────────────────────────────────────────
LEAD_VARIATIONS = {
    # Inspired by DFAgreat.py Sister Savior — sparse octave/fifth pulse
    # Hits root and fifth only, lots of space, hypnotic repetition
    "Sparse Pulse":    [0, -999, 7, -999, 0, -999, 7, -999,
                        0, -999, 7, -999, 5,  7,  -999, 0],

    # Inspired by DFAgreat1.py Beat Connection — bouncy climbing arp
    # Energetic, hits every step, climbs up the chord then back down
    "Bouncy Climb":    [0, 4, 7, 4, 7, 12, 7, 12,
                        0, 4, 7, 4, 5,  7,  4,  0],

    # Inspired by DFAgreat2.py Terje — long ascending hypnotic sweep
    # Rises slowly across the bar, falls back, feels cosmic and open
    "Cosmic Sweep":    [0, 2, 4, 7, 9, 12, 9, 7,
                        4, 7, 9, 7, 4,  2,  0, -5],

    # Inspired by DFAgreat4.py Cavern — tight repeating two-note figure
    # Very locked in, almost mechanical, roots and thirds only
    "Locked Loop":     [7, 4, 7, 4, 7, 4, 0, 4,
                        7, 4, 7, 4, 7, 0, 4, 7],

    # Inspired by DFAgreat6.py Unknown Zone — dark minimal two-note grind
    # Minor second movement, industrial feel, lots of rests
    "Dark Grind":      [0, -999, 3, -999, 5, -999, 3, -999,
                        0, -999, 3,  5,   3, -999, 0, -999],
}

# ─────────────────────────────────────────────
#  BASS PATTERNS
#  5 original styles inspired by project files
# ─────────────────────────────────────────────
BASS_VARIATIONS = {
    # Inspired by DFAgreat.py Sister Savior — syncopated sparse
    # Root anchors with offbeat movement, lots of breath between hits
    "Synco Breath":    [0, -999, 0, -7,  0, -999, -5, -999,
                        0, -999, 0, -7, -5,  -7,  -5,  0],

    # Inspired by DFAgreat1.py Beat Connection — driving 8th note push
    # Almost no rests, relentless forward motion, classic disco engine
    "Disco Engine":    [0, 0, -5, 0,  0,  0, -7, -5,
                        2, 2, -3, 2,  0, -5, -7,  0],

    # Inspired by DFAgreat2.py Terje — cosmic descending groove
    # Longer note gaps, descends and returns, feels weightless
    "Cosmic Descend":  [0, -999, -5, -999, -7, -999, -5, 0,
                        2, -999, -3, -999, -5,  -3,  -5, 0],

    # Inspired by DFAgreat4.py Cavern — no rests, stomping 16ths
    # Every single step hits, alternates root and lower notes, relentless
    "Full Stomp":      [0,  0, -5,  0, -7,  0, -5, -7,
                        0,  0, -5,  0, -7, -5,  0,  0],

    # Inspired by DFAgreat6.py Unknown Zone — dark sparse industrial
    # Minor intervals, long silences, feels heavy and slow-burning
    "Industrial Drip": [0, -999, -999, 0, -2, -999, -999, -2,
                        0, -999,  -4,  0, -2,  -4,  -999,  0],
}

# ─────────────────────────────────────────────
#  CHORD / PAD TRIGGER PATTERNS
#  5 original styles inspired by project files
#  1 = trigger chord on this 16th step
# ─────────────────────────────────────────────
CHORD_VARIATIONS = {
    # Inspired by DFAgreat.py Sister Savior — long atmospheric pad swells
    # Single hit per bar, held for 8 beats, wide open sound
    "Swell Pads":        [1,0,0,0,0,0,0,0, 0,0,0,0,0,0,0,0],

    # Inspired by DFAgreat1.py Beat Connection — offbeat stab pattern
    # Hits on the and's of beats, classic disco stab feel
    "Offbeat Stabs":     [0,0,1,0,0,0,1,0, 0,0,1,0,0,0,1,0],

    # Inspired by DFAgreat3.py Electronic Disco — syncopated dense stabs
    # More hits per bar, pushes and pulls against the beat
    "Synco Stabs":       [1,0,0,1,0,0,1,0, 0,1,0,0,1,0,0,1],

    # Inspired by DFAgreat5.py Crosseyed — angular one-hit-per-bar
    # Single downbeat hit held long, very angular and post-punk
    "Angular Hit":       [1,0,0,0,0,0,0,0, 1,0,0,0,0,0,0,0],

    # Inspired by lcdwmod.py FHR — funky syncopated disco chord hits
    # Hits on unexpected steps, creates that funky push-pull
    "Funk Push":         [1,0,0,0,1,0,0,1, 0,1,0,0,0,1,0,0],
}

# ─────────────────────────────────────────────
#  DRUM STYLES
#  5 original styles inspired by project files
# ─────────────────────────────────────────────
DRUM_VARIATIONS = {
    # Inspired by DFAgreat.py Sister Savior
    # 4-on-floor kick, dual layered hi-hats (closed + pedal), snare builds in
    "Sister Drive":    "sister",

    # Inspired by DFAgreat1.py Beat Connection
    # 4-on-floor kick, ghost snare notes on 7+15, two hat layers
    "Ghost Machine":   "ghost",

    # Inspired by DFAgreat4.py Cavern
    # 4-on-floor kick, every 16th hat, cowbell on quarter notes
    "Cowbell Stomp":   "cavern",

    # Inspired by DFAgreat5.py Crosseyed
    # Polyrhythmic kick (3s and 4s fighting), shifting hat accents
    "Poly Kick":       "poly",

    # Inspired by DFAgreat6.py Unknown Zone
    # Sparse kick every 8 steps, swung hats, open hat in later sections
    "Industrial Sparse": "sparse",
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

# ─────────────────────────────────────────────
#  MIDI GENERATION
# ─────────────────────────────────────────────
def generate_midi(config):
    filename_base  = config["filename"]
    key_name       = config["key"]
    bpm            = config["bpm"]
    scale_name     = config["scale"]
    lead_var       = config["lead"]
    bass_var       = config["bass"]
    chord_var      = config["chord"]
    drum_var       = config["drum"]
    structure_name = config["structure"]
    length_min     = config["length"]
    output_dir     = config["output_dir"]

    root_note      = KEY_ROOTS[key_name]
    scale          = SCALES[scale_name]
    chords         = CHORD_PROGRESSIONS[scale_name]
    lead_pattern   = LEAD_VARIATIONS[lead_var]
    bass_pattern   = BASS_VARIATIONS[bass_var]
    chord_trig     = CHORD_VARIATIONS[chord_var]
    drum_style     = DRUM_VARIATIONS[drum_var]
    structure      = STRUCTURE_STYLES[structure_name]

    beats_per_bar = 4
    steps_per_bar = 16
    total_beats   = int(length_min * 60 / (60 / bpm))
    total_bars    = total_beats // beats_per_bar
    step_dur      = beats_per_bar / steps_per_bar

    midi = MIDIFile(4, file_format=1)
    for t in range(4):
        midi.addTempo(t, 0, bpm)

    # Instruments — matching project files exactly
    midi.addProgramChange(0, 0, 0, 81)   # Lead: Sawtooth
    midi.addProgramChange(1, 1, 0, 80)   # Bass: Square
    midi.addProgramChange(2, 2, 0, 91)   # Pads: Choir pad
    # Track 3: drums ch 9 = device ch 10

    sec_vols = {
        "intro": 60, "verse": 80, "build": 95,
        "peak": 110, "breakdown": 50, "outro": 65
    }

    for bar in range(total_bars):
        position  = bar / total_bars
        section   = get_section(position, structure)
        base_vol  = sec_vols.get(section, 80)
        chord_idx = bar % len(chords)
        chord     = chords[chord_idx]

        # Swell pads placed every 8 bars — inspired by DFAgreat.py and DFAgreat2.py
        if chord_var in ("Swell Pads", "Angular Hit") and bar % 8 == 0 and position > 0.15:
            pad_vol = get_vol(position - 0.15, 40, 72)
            for note in chord:
                offset = random.uniform(0, 0.08)
                midi.addNote(2, 2,
                             safe_note(root_note + note + 24),
                             bar * beats_per_bar + offset,
                             8.0,
                             safe_vol(pad_vol + random.randint(-8, 8)))

        for step in range(steps_per_bar):
            beat_time = bar * beats_per_bar + step * step_dur
            step_pos  = step % steps_per_bar

            # ── LEAD (Track 0 / Device Ch 1) ──────────────────────
            # Sparse Pulse: inspired by Sister Savior — drops out in breakdown
            # Others: come in after short intro, sparse in breakdown
            if lead_var == "Sparse Pulse":
                lead_on = (0.15 < position < 0.5) or (position > 0.6)
            elif section == "breakdown":
                lead_on = step % 8 == 0
            else:
                lead_on = position > 0.10

            if lead_on:
                interval = lead_pattern[step_pos]
                if interval != -999:
                    lead_note = safe_note(root_note + interval + 12)
                    lead_vol  = safe_vol(base_vol - 10)
                    if section == "intro":
                        lead_vol = safe_vol(lead_vol * 0.6)
                    elif section == "outro":
                        lead_vol = safe_vol(lead_vol * 0.8)
                    # Peak octave doubling — from DFAgreat2/3 style
                    if section == "peak" and step % 4 == 0:
                        midi.addNote(0, 0,
                                     safe_note(lead_note + 12),
                                     beat_time, 0.18,
                                     safe_vol(lead_vol - 20))
                    dur = 0.45 if lead_var == "Sparse Pulse" else 0.2
                    midi.addNote(0, 0, lead_note, beat_time, dur, lead_vol)

            # ── BASS (Track 1 / Device Ch 2) ──────────────────────
            # Full Stomp starts from bar 0 — like Cavern Stomp in DFAgreat4
            # Industrial Drip starts very early — like Unknown Zone in DFAgreat6
            if bass_var == "Full Stomp":
                bass_on = True
            elif bass_var == "Industrial Drip":
                bass_on = position > 0.02
            else:
                bass_on = position > 0.05

            if bass_on:
                interval = bass_pattern[step_pos]
                if interval != -999:
                    bass_note = safe_note(root_note + interval)
                    bass_vol  = safe_vol(base_vol + 5)
                    if section == "intro":
                        bass_vol = safe_vol(bass_vol * 0.7)
                    elif section == "breakdown":
                        bass_vol = safe_vol(bass_vol * 0.75)
                    dur = 0.4 if bass_var == "Full Stomp" else 0.3
                    midi.addNote(1, 1, bass_note, beat_time, dur, bass_vol)

            # ── CHORDS / PADS (Track 2 / Device Ch 3) ─────────────
            # Swell and Angular handled by bar-level swell above
            if chord_var not in ("Swell Pads", "Angular Hit"):
                if chord_trig[step_pos] == 1 and position > 0.10:
                    chord_vol = safe_vol(base_vol - 15)
                    if section in ("breakdown", "intro"):
                        chord_vol = safe_vol(chord_vol * 0.55)
                    for interval in chord:
                        ch_note = safe_note(root_note + interval + 12)
                        midi.addNote(2, 2, ch_note, beat_time, 0.18, chord_vol)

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

            # -- KICK --
            if drum_style == "sister":
                # Clean 4-on-floor — DFAgreat.py
                if step % 4 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)

            elif drum_style == "ghost":
                # 4-on-floor — DFAgreat1.py
                if step % 4 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)

            elif drum_style == "cavern":
                # 4-on-floor — DFAgreat4.py
                if step % 4 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)

            elif drum_style == "poly":
                # Polyrhythmic 3s vs 4s — DFAgreat5.py
                if step % 4 == 0 or step % 3 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)

            elif drum_style == "sparse":
                # Every 8 steps only — DFAgreat6.py
                if step % 8 == 0 or (step + 4) % 8 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)

            # -- SNARE --
            if step in [4, 12]:
                if drum_style == "sister" and position > 0.10:
                    # Snare builds in gradually — DFAgreat.py
                    midi.addNote(3, 9, 38, beat_time, 0.2,
                                 get_vol(position, 70, 90))
                elif drum_style in ("ghost", "cavern", "poly"):
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)
                elif drum_style == "sparse" and position > 0.20:
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)

            # Ghost snare notes — DFAgreat1.py Beat Connection
            if drum_style == "ghost" and step in [7, 15] and position > 0.10:
                midi.addNote(3, 9, 38, beat_time, 0.2,
                             safe_vol(snare_vol * 0.50))

            # -- HI-HATS --
            if drum_style == "sister":
                # Main hat every step + offset pedal hat — DFAgreat.py
                hat_v = safe_vol(70 + (step % 2) * 20)
                if section == "breakdown":
                    hat_v = safe_vol(hat_v * 0.5)
                midi.addNote(3, 9, 42, beat_time, 0.2, hat_v)
                pedal = [0.9,0,0.7,0,0.9,0,0.7,0,0.9,0,0.7,0,0.9,0,0.7,0]
                if pedal[step_pos] > 0:
                    midi.addNote(3, 9, 44, beat_time + 0.02, 0.2,
                                 safe_vol(pedal[step_pos] * 85))

            elif drum_style == "ghost":
                # Two hat layers — DFAgreat1.py
                midi.addNote(3, 9, 42, beat_time, 0.2,
                             safe_vol(80 + (step % 2) * 20))
                hat2 = [1.0,0.5,0.8,0.5,1.0,0.5,0.8,0.5,
                        1.0,0.5,0.8,0.5,1.0,0.5,0.8,0.5]
                if hat2[step_pos] > 0:
                    midi.addNote(3, 9, 44, beat_time + 0.02, 0.2,
                                 safe_vol(hat2[step_pos] * 90))

            elif drum_style == "cavern":
                # Every 16th step — DFAgreat4.py
                midi.addNote(3, 9, 42, beat_time, 0.2, hat_vol)

            elif drum_style == "poly":
                # Shifting accents — DFAgreat5.py
                hat2 = [1.0,0.7,1.0,0.7,1.0,0.7,1.0,0.7,
                        1.0,0.7,1.0,0.7,1.0,0.7,1.0,0.7]
                midi.addNote(3, 9, 42, beat_time, 0.2,
                             safe_vol(hat2[step_pos] * 90))
                if step % 3 == 0 and position > 0.2:
                    midi.addNote(3, 9, 46, beat_time, 0.2, 85)

            elif drum_style == "sparse":
                # Swung hats on even steps only — DFAgreat6.py
                if step % 2 == 0:
                    vol = 85 if step % 4 == 0 else 70
                    midi.addNote(3, 9, 42, beat_time + 0.02, 0.2, vol)
                if step % 6 == 0 and position > 0.5:
                    midi.addNote(3, 9, 46, beat_time, 0.2, 80)

            # -- COWBELL on quarter notes — DFAgreat4.py Cavern only
            if drum_style == "cavern" and step % 4 == 0 and position > 0.10:
                midi.addNote(3, 9, 56, beat_time, 0.2, 90)

            # -- OPEN HAT on beat 3 upbeat in build/peak
            if drum_style in ("sister", "ghost") and step == 9:
                if section in ("peak", "build"):
                    midi.addNote(3, 9, 46, beat_time, 0.25,
                                 safe_vol(hat_vol - 5))

    # ── Filename — 10 char stem matching project file convention ──
    scale_suffix = {
        "Minor (Aeolian)": "m", "Major": "",
        "Dorian": "dor", "Mixolydian": "mix", "Phrygian": "phr"
    }
    suffix   = scale_suffix.get(scale_name, "")
    stem     = f"{filename_base}{key_name}{suffix}{bpm}"[:10]
    out_name = stem + ".mid"
    out_path = os.path.join(output_dir, out_name)
    os.makedirs(output_dir, exist_ok=True)
    with open(out_path, "wb") as f:
        midi.writeFile(f)
    return out_path


# ─────────────────────────────────────────────
#  GUI — exact match to uploaded reference
# ─────────────────────────────────────────────
class DFAGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("DFA MIDI Generator")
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

        # ── Title ─────────────────────────────────────────────────
        tk.Label(outer, text="DFA MIDI GENERATOR",
                 font=title_font, bg=BG, fg=ACCENT
                 ).grid(row=0, column=0, columnspan=4,
                        pady=(0,4), sticky="w")
        tk.Label(outer,
                 text="disco-punk / house / post-punk composition tool",
                 font=small_font, bg=BG, fg=MUTED
                 ).grid(row=1, column=0, columnspan=4,
                        sticky="w", pady=(0,16))

        def section_label(text, row, col, colspan=1):
            tk.Label(outer, text=text, font=label_font, bg=BG, fg=MUTED
                     ).grid(row=row, column=col, columnspan=colspan,
                            sticky="w", pady=(8,2))

        # ── File / Key / BPM / Length ──────────────────────────────
        section_label("FILE NAME (5 chars)", 2, 0)
        section_label("KEY",                 2, 1)
        section_label("BPM",                 2, 2)
        section_label("LENGTH",              2, 3)

        self.filename_var = tk.StringVar(value="track")
        tk.Entry(outer, textvariable=self.filename_var,
                 width=8, bg=ENTRY_BG, fg=ACCENT,
                 insertbackground=ACCENT,
                 font=("Courier New", 14, "bold"), bd=0,
                 highlightthickness=1, highlightbackground=BORDER
                 ).grid(row=3, column=0, padx=4, pady=2,
                        sticky="ew", ipady=8)
        self.filename_var.trace("w", self._limit_filename)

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

        # ── Scale + Structure row — exact reference layout ──────────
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

        # ── Track dropdowns — 2x2 grid, exact reference layout ─────
        track_configs = [
            ("TRACK 0 — LEAD SYNTH",    LEAD_VARIATIONS,  "lead_var",  "Bouncy Climb"),
            ("TRACK 1 — BASS",           BASS_VARIATIONS,  "bass_var",  "Disco Engine"),
            ("TRACK 2 — CHORDS / STABS", CHORD_VARIATIONS, "chord_var", "Offbeat Stabs"),
            ("TRACK 3 — DRUMS",          DRUM_VARIATIONS,  "drum_var",  "Sister Drive"),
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

        # ── Status bar ─────────────────────────────────────────────
        self.status_var = tk.StringVar(value="ready.")
        tk.Label(outer, textvariable=self.status_var,
                 font=small_font, bg=BG, fg=MUTED, anchor="w"
                 ).grid(row=17, column=0, columnspan=4,
                        sticky="w", padx=4, pady=(8,0))

    # ── Helpers ────────────────────────────────────────────────────
    def _limit_filename(self, *args):
        val   = self.filename_var.get()
        clean = "".join(c for c in val if c.isalnum())[:5]
        if clean != val:
            self.filename_var.set(clean)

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
        self.chord_var.set(random.choice(list(CHORD_VARIATIONS.keys())))
        self.drum_var.set(random.choice(list(DRUM_VARIATIONS.keys())))
        self.length_var.set(random.choice([3, 4, 5]))
        self.status_var.set("randomized — hit generate when ready.")

    def _generate(self):
        fname = self.filename_var.get().strip()
        if not fname:
            messagebox.showerror("Error", "Enter a filename (up to 5 chars)")
            return
        if len(fname) > 5:
            fname = fname[:5]

        config = {
            "filename":   fname,
            "key":        self.key_var.get(),
            "bpm":        int(self.bpm_var.get()),
            "scale":      self.scale_var.get(),
            "lead":       self.lead_var.get(),
            "bass":       self.bass_var.get(),
            "chord":      self.chord_var.get(),
            "drum":       self.drum_var.get(),
            "structure":  self.structure_var.get(),
            "length":     int(self.length_var.get()),
            "output_dir": self.output_dir.get(),
        }

        self.status_var.set("generating...")
        self.root.update()

        try:
            out_path = generate_midi(config)
            self.status_var.set(f"✓  saved → {out_path}")
        except Exception as e:
            self.status_var.set(f"error: {e}")
            messagebox.showerror("Generation Error", str(e))


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app = DFAGeneratorApp(root)
    root.mainloop()
