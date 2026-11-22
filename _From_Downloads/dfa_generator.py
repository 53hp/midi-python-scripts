import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import random
from midiutil import MIDIFile

# ─────────────────────────────────────────────
#  KEY ROOTS
# ─────────────────────────────────────────────
KEY_ROOTS = {
    "C": 48, "C#": 49, "D": 50, "D#": 51, "E": 52,
    "F": 53, "F#": 54, "G": 55, "G#": 56, "A": 57,
    "A#": 58, "B": 59,
}

# ─────────────────────────────────────────────
#  CHORD PROGRESSIONS  (one per "key feel")
# ─────────────────────────────────────────────
CHORD_PROGRESSIONS = {
    "Minor":      [[0,3,7], [5,8,12], [3,7,10], [7,10,14]],
    "Major":      [[0,4,7], [5,9,12], [7,11,14], [4,7,11]],
    "Dorian":     [[0,3,7], [5,9,12], [7,10,14], [3,7,10]],
    "Mixolydian": [[0,4,7], [5,9,12], [7,10,14], [4,7,11]],
    "Phrygian":   [[0,3,7], [1,5,8],  [3,7,10],  [5,8,12]],
}

# ─────────────────────────────────────────────
#  SONG STRUCTURE  (position fractions + name)
# ─────────────────────────────────────────────
STRUCTURES = {
    "Gradual Build":   [(0.0,0.15,"intro"),(0.15,0.35,"verse"),
                        (0.35,0.55,"build"),(0.55,0.75,"peak"),(0.75,1.0,"outro")],
    "Peak Early":      [(0.0,0.10,"intro"),(0.10,0.35,"peak"),
                        (0.35,0.55,"verse"),(0.55,0.75,"build"),(0.75,1.0,"outro")],
    "Breakdown Heavy": [(0.0,0.15,"intro"),(0.15,0.35,"peak"),
                        (0.35,0.55,"breakdown"),(0.55,0.80,"build"),(0.80,1.0,"peak")],
}

# ─────────────────────────────────────────────
#  TRACK 0 — LEAD SYNTH  (5 variations)
#  16-step semitone patterns; -999 = rest
# ─────────────────────────────────────────────
LEAD_VARIATIONS = {
    "Chord Pad":          None,   # special: one long chord note per bar
    "Stepwise Melodic":   [0,  2,  4,  7,  9,  7,  4,  2,
                           0,  2,  4,  7,  9, 11,  7,  4],
    "Hooky Disco":        [0,  3,  7,  3,  0,  3,  7,  3,
                           0,  3,  7,  3,  0, -2, -3, -5],
    "Arpeggiator":        [0,  7,  4,  7, 11,  7,  4,  7,
                           0,  7,  4,  7, 11,  7,  4,  0],
    "Angular Post-Punk":  [0,-999, 7,-999, 4,-999,11,-999,
                           0,-999, 4,-999, 7,-999,11,-999],
}

# ─────────────────────────────────────────────
#  TRACK 1 — BASS  (5 variations)
# ─────────────────────────────────────────────
BASS_VARIATIONS = {
    "Root Pulse":         [0,  0,  0,  0,  0,  0,  0,  0,
                           0,  0,  0,  0,  0,  0, -5, -7],
    "Disco 8th Notes":    [0,  0,  0,  0,  7,  7,  5,  5,
                           0,  0,  0,  0,  5,  5,  7,  7],
    "Syncopated Funk":    [0,  0,  7,  0,  0,  0,  7,  0,
                           0,  0,  7,  0,  5,  3,  2,  0],
    "Acid Pattern":       [0,  0,  0,  0,  4,  4,  4,  4,
                           7,  7,  7,  7,  0,  0,  0,  0],
    "Chromatic Walk":     [0,  2,  3,  5,  7,  5,  3,  2,
                           0,  0,  7,  5,  3,  2,  0, -2],
}

# ─────────────────────────────────────────────
#  TRACK 2 — PIANO / STABS  (5 variations)
#  1 = stab hit, 0 = rest
# ─────────────────────────────────────────────
CHORD_VARIATIONS = {
    "Classic House Stab": [1,0,0,1, 0,0,1,0, 0,1,0,0, 1,0,1,0],
    "Sparse On-Beat":     [1,0,0,0, 1,0,0,0, 1,0,0,0, 1,0,1,0],
    "Open Ending":        [1,0,0,1, 0,0,1,0, 0,1,0,0, 1,0,0,0],
    "Syncopated Unique":  [1,0,0,0, 1,0,1,0, 0,0,1,0, 0,1,0,1],
    "Pad (whole bar)":    [1,0,0,0, 0,0,0,0, 0,0,0,0, 0,0,0,0],
}

# ─────────────────────────────────────────────
#  TRACK 3 — DRUMS  (5 variations, named modes)
# ─────────────────────────────────────────────
DRUM_VARIATIONS = {
    "Basic House":           "basic_house",
    "Disco House":           "disco_house",
    "DFA Disco-Punk":        "dfa_punk",
    "90s House w/ Shaker":   "house_shaker",
    "High Energy Peak":      "high_energy",
}

# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────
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
    filename_base = config["filename"]
    key_name      = config["key"]
    bpm           = config["bpm"]
    mode_name     = config["mode"]
    lead_var      = config["lead"]
    bass_var      = config["bass"]
    chord_var     = config["chord"]
    drum_var      = config["drum"]
    structure_name= config["structure"]
    length_min    = config["length"]
    output_dir    = config["output_dir"]

    root_note     = KEY_ROOTS[key_name]
    chords        = CHORD_PROGRESSIONS[mode_name]
    lead_pattern  = LEAD_VARIATIONS[lead_var]
    bass_pattern  = BASS_VARIATIONS[bass_var]
    chord_pattern = CHORD_VARIATIONS[chord_var]
    drum_style    = DRUM_VARIATIONS[drum_var]
    structure     = STRUCTURES[structure_name]

    beats_per_bar = 4
    steps_per_bar = 16
    step_dur      = beats_per_bar / steps_per_bar   # 0.25 beats per 16th note
    total_bars    = int((length_min * 60 / (60 / bpm)) / beats_per_bar)

    midi = MIDIFile(4, file_format=1)
    for t in range(4):
        midi.addTempo(t, 0, bpm)

    # Instruments — all under program 20 as per your script conventions
    midi.addProgramChange(0, 0, 0, 81)   # Track 0: Lead Synth (ch1)
    midi.addProgramChange(1, 1, 0, 38)   # Track 1: Synth Bass (ch2)
    midi.addProgramChange(2, 2, 0, 0)    # Track 2: Piano/Stabs (ch3)
    # Track 3: Drums on ch10 (channel index 9)

    # Section volume map
    sec_vols = {
        "intro":     55,
        "verse":     80,
        "build":     95,
        "peak":     110,
        "breakdown": 50,
        "outro":     65,
    }

    for bar in range(total_bars):
        position  = bar / total_bars
        section   = get_section(position, structure)
        chord_idx = bar % len(chords)
        chord     = chords[chord_idx]
        base_vol  = sec_vols.get(section, 80)

        time = bar * beats_per_bar

        # ── TRACK 0 — LEAD SYNTH ──────────────────────────────────────────
        if lead_pattern is None:
            # Chord Pad: one long chord tone per bar on root of chord
            if section not in ["intro"] or bar > 2:
                note = safe_note(root_note + chord[0] + 12)
                vol  = safe_vol(base_vol - 10)
                midi.addNote(0, 0, note, time, 3.8, vol)
        else:
            for step in range(steps_per_bar):
                beat_time = time + step * step_dur
                idx       = step % len(lead_pattern)
                interval  = lead_pattern[idx]

                if interval == -999:
                    continue

                # Intro: sparse — only every 4 steps
                if section == "intro" and step % 4 != 0:
                    continue

                note = safe_note(root_note + interval + 12)
                vol  = safe_vol(base_vol - 10)
                if section == "intro":
                    vol = safe_vol(vol * 0.65)

                # Atmospheric Pad gets longer notes; arpeggiator gets shorter
                if lead_var == "Arpeggiator":
                    dur = 0.18
                elif lead_var == "Angular Post-Punk":
                    dur = 0.22
                else:
                    dur = 0.28

                midi.addNote(0, 0, note, beat_time, dur, vol)

        # ── TRACK 1 — BASS ────────────────────────────────────────────────
        for step in range(steps_per_bar):
            beat_time = time + step * step_dur
            idx       = step % len(bass_pattern)
            interval  = bass_pattern[idx]

            if interval == -999:
                continue

            # Intro: bass comes in on quarter notes only
            if section == "intro" and step % 4 != 0:
                continue
            # Breakdown: sparse, every 8 steps
            if section == "breakdown" and step % 8 != 0:
                continue

            if interval == 0:
                note = safe_note(root_note + chord[0] - 12)
            else:
                note = safe_note(root_note + interval - 12)

            vol = safe_vol(base_vol)
            if section == "intro":
                vol = safe_vol(vol * 0.7)

            # Note length varies by section
            if section in ["peak", "build"]:
                dur = 0.22
            elif section == "breakdown":
                dur = 0.5
            else:
                dur = 0.28

            midi.addNote(1, 1, note, beat_time, dur, vol)

        # ── TRACK 2 — CHORDS / STABS ──────────────────────────────────────
        for step in range(steps_per_bar):
            if chord_pattern[step] != 1:
                continue

            beat_time = time + step * step_dur

            # Pad variation: one long note the whole bar
            is_pad = (chord_var == "Pad (whole bar)")
            dur    = 3.8 if is_pad else 0.18

            # Breakdown: longer, softer stabs
            if section == "breakdown":
                dur = 1.5 if not is_pad else 3.8

            # Breakdown/intro only hit on the downbeat
            if section in ["breakdown", "intro"] and step != 0:
                continue

            stab_vol = safe_vol(base_vol - 15)
            if section in ["breakdown", "intro"]:
                stab_vol = safe_vol(stab_vol * 0.6)

            for note_idx, interval in enumerate(chord):
                note     = safe_note(root_note + interval + 12)
                note_vol = safe_vol(stab_vol - note_idx * 5)
                midi.addNote(2, 2, note, beat_time, dur, note_vol)

        # ── TRACK 3 — DRUMS ───────────────────────────────────────────────
        for step in range(steps_per_bar):
            beat_time   = time + step * step_dur
            beat_in_bar = step // 4          # 0-3
            is_quarter  = (step % 4 == 0)
            is_backbeat = (beat_in_bar in [1, 3])
            is_8th      = (step % 2 == 0)

            kick_vol  = safe_vol(base_vol + 5)
            snare_vol = safe_vol(base_vol - 5)
            hat_vol   = safe_vol(base_vol - 20)

            if section == "intro":
                kick_vol  = safe_vol(kick_vol  * 0.6)
                snare_vol = safe_vol(snare_vol * 0.6)
                hat_vol   = safe_vol(hat_vol   * 0.7)

            if section == "breakdown":
                kick_vol  = safe_vol(kick_vol  * 0.75)
                snare_vol = safe_vol(snare_vol * 0.6)
                hat_vol   = safe_vol(hat_vol   * 0.5)

            # ── KICK ──────────────────────────────────────
            if is_quarter:
                # All styles: 4-on-the-floor baseline
                # Intro: build up gradually
                if section == "intro" and bar < 2 and beat_in_bar > 0:
                    pass   # just beat 1 in first 2 bars
                elif section == "breakdown" and beat_in_bar > 0 and bar % 2 != 0:
                    pass   # half-time in breakdown
                else:
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)



            # Ghost kick on offbeat step 9 in peak (high_energy) - not on a quarter note
            if drum_style == "high_energy" and section == "peak" and step == 9 and bar % 2 == 1:
                midi.addNote(3, 9, 36, beat_time, 0.1, safe_vol(kick_vol - 25))
            # Anticipation kick just before the next bar (high_energy only)
            # Place it at step 15 position to avoid going past bar boundary
            if drum_style in ["high_energy"] and step == 15 and section in ["peak", "build"]:
                midi.addNote(3, 9, 36, beat_time, 0.15, safe_vol(kick_vol - 20))

            # Syncopated extra kick step 10 (chorus feel) for high_energy
            if drum_style == "high_energy" and step == 10 and section in ["peak", "build"]:
                midi.addNote(3, 9, 36, beat_time, 0.2, safe_vol(kick_vol - 15))

            # ── SNARE / CLAP ──────────────────────────────
            if is_backbeat:
                # Intro: no snare until bar 4
                if section == "intro" and bar < 4:
                    pass
                # Breakdown: very sparse
                elif section == "breakdown" and bar % 2 != 0:
                    pass
                else:
                    if drum_style == "basic_house":
                        # Clap only
                        midi.addNote(3, 9, 39, beat_time, 0.2, snare_vol)

                    elif drum_style == "disco_house":
                        # Clap, + snare layered in peak/build
                        midi.addNote(3, 9, 39, beat_time, 0.2, snare_vol)
                        if section in ["peak", "build"]:
                            midi.addNote(3, 9, 40, beat_time, 0.2, safe_vol(snare_vol - 15))

                    elif drum_style == "dfa_punk":
                        # Always snare + clap with slight offset — DFA signature
                        midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)
                        midi.addNote(3, 9, 39, beat_time + 0.02, 0.2, safe_vol(snare_vol - 15))

                    elif drum_style == "house_shaker":
                        # Clap in verses, snare+clap in peak/build
                        midi.addNote(3, 9, 39, beat_time, 0.2, snare_vol)
                        if section in ["peak", "build"]:
                            midi.addNote(3, 9, 38, beat_time, 0.2, safe_vol(snare_vol - 10))

                    elif drum_style == "high_energy":
                        # Snare + clap always, layered clap in peak
                        midi.addNote(3, 9, 40, beat_time, 0.2, snare_vol)
                        midi.addNote(3, 9, 39, beat_time + 0.01, 0.2, safe_vol(snare_vol - 10))

            # Sidestick rimshot instead of snare (dfa_punk in breakdown)
            if drum_style == "dfa_punk" and section == "breakdown" and is_backbeat:
                if bar % 2 == 0 and beat_in_bar == 1:
                    midi.addNote(3, 9, 37, beat_time, 0.12, safe_vol(snare_vol - 20))

            # ── HI-HATS ───────────────────────────────────
            if section == "intro" and bar < 2:
                pass   # no hats very early in intro
            else:
                # 8th note closed hats for all styles
                if is_8th:
                    # Velocity accent on quarter notes
                    accent = 8 if is_quarter else 0
                    hat_v  = safe_vol(hat_vol + accent)

                    # Breakdown: thin hats only on quarters
                    if section == "breakdown" and not is_quarter:
                        hat_v = safe_vol(hat_v * 0.4)

                    midi.addNote(3, 9, 42, beat_time, 0.1, hat_v)

                # Open hi-hat on beat 3 of each half-bar (step 2 of each group of 4)
                if step % 4 == 2 and section not in ["intro", "breakdown"]:
                    if drum_style in ["disco_house", "dfa_punk", "house_shaker", "high_energy"]:
                        midi.addNote(3, 9, 46, beat_time, 0.2, safe_vol(hat_vol - 5))

                # Open hat accent in peak (all styles)
                if step == 8 and section in ["peak", "build"]:
                    midi.addNote(3, 9, 46, beat_time, 0.3, safe_vol(hat_vol + 5))

            # ── COWBELL — DFA signature ────────────────────
            if drum_style == "dfa_punk" and section in ["peak", "build", "verse"]:
                # Every 8 steps on the offbeat (step 6 of each half-bar)
                if step % 8 == 6:
                    cowbell_vol = safe_vol(base_vol - 25)
                    midi.addNote(3, 9, 56, beat_time, 0.1, cowbell_vol)

            # ── TAMBOURINE — offbeats in peak ─────────────
            if drum_style == "high_energy" and section in ["peak", "build"]:
                if step % 2 == 1:
                    tamb_vol = safe_vol(base_vol - 30)
                    midi.addNote(3, 9, 54, beat_time, 0.1, tamb_vol)

            # ── SHAKER — choruses/peak ─────────────────────
            if drum_style == "house_shaker" and section in ["peak", "build"]:
                if step % 2 == 1:
                    shaker_vol = safe_vol(base_vol - 35)
                    midi.addNote(3, 9, 70, beat_time, 0.1, shaker_vol)

            # ── SNARE FILL — last bar before peak ─────────
            next_pos     = (bar + 1) / total_bars
            next_section = get_section(next_pos, structure)
            if next_section == "peak" and section != "peak":
                if bar % 4 == 3 and step >= 12:
                    fill_vol = safe_vol(snare_vol - 10 + (step - 12) * 5)
                    midi.addNote(3, 9, 38, beat_time, 0.1, fill_vol)

            # ── TOM FILL — into breakdown (mrjones style) ──
            if next_section == "breakdown" and section != "breakdown":
                if bar % 4 == 3:
                    if step == 8:
                        midi.addNote(3, 9, 48, beat_time, 0.2, safe_vol(base_vol - 10))
                    elif step == 10:
                        midi.addNote(3, 9, 47, beat_time, 0.2, safe_vol(base_vol - 8))
                    elif step == 12:
                        midi.addNote(3, 9, 45, beat_time, 0.2, safe_vol(base_vol - 5))
                    elif step == 14:
                        midi.addNote(3, 9, 41, beat_time, 0.2, safe_vol(base_vol))

    # ── Build output filename ──────────────────────────────────────────────
    mode_suffix = {"Minor":"m","Major":"","Dorian":"dor","Mixolydian":"mix","Phrygian":"phr"}
    suffix      = mode_suffix.get(mode_name, "")
    out_name    = f"{filename_base}_{key_name}{suffix}_{bpm}bpm.mid"
    out_path    = os.path.join(output_dir, out_name)
    os.makedirs(output_dir, exist_ok=True)

    with open(out_path, "wb") as f:
        midi.writeFile(f)

    return out_path


# ─────────────────────────────────────────────
#  GUI
# ─────────────────────────────────────────────
class DFAGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("DFA MIDI Generator")
        self.root.configure(bg="#0a0a0a")
        self.root.resizable(False, False)

        # ── Palette ─────────────────────────────
        BG       = "#0a0a0a"
        PANEL    = "#111111"
        ACCENT   = "#e8ff00"
        TEXT     = "#f0f0f0"
        MUTED    = "#555555"
        ENTRY_BG = "#1a1a1a"
        BORDER   = "#2a2a2a"

        title_font = ("Courier New", 22, "bold")
        label_font = ("Courier New",  9, "bold")
        drop_font  = ("Courier New", 10)
        small_font = ("Courier New",  8)

        # ── ttk style ───────────────────────────
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox",
            fieldbackground=ENTRY_BG,
            background=ENTRY_BG,
            foreground=TEXT,
            selectbackground=ACCENT,
            selectforeground="#000000",
            bordercolor=BORDER,
            arrowcolor=ACCENT,
            font=drop_font,
        )
        style.map("TCombobox", fieldbackground=[("readonly", ENTRY_BG)])

        # ── Outer container ─────────────────────
        outer = tk.Frame(root, bg=BG, padx=24, pady=20)
        outer.pack()

        # Title
        tk.Label(outer, text="DFA MIDI GENERATOR",
            font=title_font, bg=BG, fg=ACCENT
            ).grid(row=0, column=0, columnspan=4, pady=(0,4), sticky="w")
        tk.Label(outer, text="disco-punk / house / post-punk composition tool",
            font=small_font, bg=BG, fg=MUTED
            ).grid(row=1, column=0, columnspan=4, sticky="w", pady=(0,16))

        # ── Helper: section label ────────────────
        def sec_label(text, row, col, colspan=1):
            tk.Label(outer, text=text, font=label_font, bg=BG, fg=MUTED
                ).grid(row=row, column=col, columnspan=colspan,
                       sticky="w", pady=(8,2), padx=4)

        def combo(row, col, var, values, width=14, colspan=1):
            cb = ttk.Combobox(outer, textvariable=var, values=values,
                state="readonly", width=width)
            cb.grid(row=row, column=col, columnspan=colspan,
                padx=4, pady=2, sticky="ew", ipady=6)
            return cb

        # ── Row: filename / key / bpm / length ──
        sec_label("FILE NAME (5 chars)", 2, 0)
        sec_label("KEY",                 2, 1)
        sec_label("BPM",                 2, 2)
        sec_label("LENGTH (min)",        2, 3)

        self.filename_var = tk.StringVar(value="track")
        fname_entry = tk.Entry(outer, textvariable=self.filename_var,
            width=8, bg=ENTRY_BG, fg=ACCENT, insertbackground=ACCENT,
            font=("Courier New", 14, "bold"), bd=0,
            highlightthickness=1, highlightbackground=BORDER)
        fname_entry.grid(row=3, column=0, padx=4, pady=2, sticky="ew", ipady=8)
        self.filename_var.trace("w", self._limit_filename)

        self.key_var = tk.StringVar(value="A")
        combo(3, 1, self.key_var, list(KEY_ROOTS.keys()), width=6)

        self.bpm_var = tk.IntVar(value=128)
        combo(3, 2, self.bpm_var, [108, 118, 122, 128, 138], width=6)

        self.length_var = tk.IntVar(value=4)
        combo(3, 3, self.length_var, [3, 4, 5, 6], width=6)

        # ── Row: mode / structure ────────────────
        sec_label("CHORD MODE",    4, 0, 2)
        sec_label("SONG STRUCTURE",4, 2, 2)

        self.mode_var = tk.StringVar(value="Minor")
        combo(5, 0, self.mode_var, list(CHORD_PROGRESSIONS.keys()), width=18, colspan=2)

        self.structure_var = tk.StringVar(value="Gradual Build")
        combo(5, 2, self.structure_var, list(STRUCTURES.keys()), width=18, colspan=2)

        # ── Divider ──────────────────────────────
        tk.Frame(outer, bg=BORDER, height=1
            ).grid(row=6, column=0, columnspan=4, sticky="ew", pady=14)

        # ── Track dropdowns ──────────────────────
        # Each track: label colour, heading, variable name, options dict, default
        track_configs = [
            ("#e8ff00", "TRACK 0  —  LEAD SYNTH",    "lead_var",  LEAD_VARIATIONS,  "Stepwise Melodic"),
            ("#ff6b35", "TRACK 1  —  BASS",           "bass_var",  BASS_VARIATIONS,  "Disco 8th Notes"),
            ("#00d4ff", "TRACK 2  —  PIANO / STABS",  "chord_var", CHORD_VARIATIONS, "Classic House Stab"),
            ("#ff3366", "TRACK 3  —  DRUMS",          "drum_var",  DRUM_VARIATIONS,  "Disco House"),
        ]

        for i, (color, heading, varname, options, default) in enumerate(track_configs):
            col = (i % 2) * 2
            row = 7 + (i // 2) * 3

            tk.Label(outer, text=heading, font=label_font, bg=BG, fg=color
                ).grid(row=row, column=col, columnspan=2,
                       sticky="w", pady=(10,2), padx=4)

            var = tk.StringVar(value=default)
            setattr(self, varname, var)

            cb = ttk.Combobox(outer, textvariable=var,
                values=list(options.keys()), state="readonly", width=26)
            cb.grid(row=row+1, column=col, columnspan=2,
                padx=4, pady=2, sticky="ew", ipady=6)

        # ── Output folder ────────────────────────
        tk.Frame(outer, bg=BORDER, height=1
            ).grid(row=13, column=0, columnspan=4, sticky="ew", pady=14)

        sec_label("OUTPUT FOLDER", 14, 0, 3)

        self.output_dir = tk.StringVar(value=os.path.expanduser("~/Desktop/DFA_Output"))

        dir_frame = tk.Frame(outer, bg=BG)
        dir_frame.grid(row=15, column=0, columnspan=4, sticky="ew", padx=4, pady=2)

        tk.Entry(dir_frame, textvariable=self.output_dir,
            bg=ENTRY_BG, fg=TEXT, insertbackground=TEXT,
            font=("Courier New", 9), bd=0,
            highlightthickness=1, highlightbackground=BORDER, width=38
            ).pack(side="left", ipady=6, padx=(0,6))

        tk.Button(dir_frame, text="BROWSE", font=label_font,
            bg=BORDER, fg=TEXT, activebackground=MUTED,
            activeforeground=TEXT, bd=0, padx=10, pady=6,
            cursor="hand2", command=self._browse_dir
            ).pack(side="left")

        # ── Buttons ──────────────────────────────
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

        # ── Status bar ───────────────────────────
        self.status_var = tk.StringVar(value="ready.")
        tk.Label(outer, textvariable=self.status_var,
            font=small_font, bg=BG, fg=MUTED, anchor="w"
            ).grid(row=17, column=0, columnspan=4,
                   sticky="w", padx=4, pady=(8,0))

    # ── Callbacks ────────────────────────────────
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
        self.bpm_var.set(random.choice([108, 118, 122, 128, 138]))
        self.mode_var.set(random.choice(list(CHORD_PROGRESSIONS.keys())))
        self.structure_var.set(random.choice(list(STRUCTURES.keys())))
        self.lead_var.set(random.choice(list(LEAD_VARIATIONS.keys())))
        self.bass_var.set(random.choice(list(BASS_VARIATIONS.keys())))
        self.chord_var.set(random.choice(list(CHORD_VARIATIONS.keys())))
        self.drum_var.set(random.choice(list(DRUM_VARIATIONS.keys())))
        self.length_var.set(random.choice([3, 4, 5, 6]))
        self.status_var.set("randomized — hit generate when ready.")

    def _generate(self):
        fname = self.filename_var.get().strip()
        if not fname:
            messagebox.showerror("Error", "Enter a filename (up to 5 chars)")
            return
        fname = fname[:5]

        config = {
            "filename":   fname,
            "key":        self.key_var.get(),
            "bpm":        int(self.bpm_var.get()),
            "mode":       self.mode_var.get(),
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
    app  = DFAGeneratorApp(root)
    root.mainloop()
