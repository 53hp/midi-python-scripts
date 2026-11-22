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
#  LEAD PATTERNS — original, inspired by project files
#  -999 = rest
# ─────────────────────────────────────────────
LEAD_VARIATIONS = {
    # Inspired by DFAgreat.py Sister Savior — sparse root/fifth pulse
    "Sparse Pulse":    [0, -999, 7, -999, 0, -999, 7, -999,
                        0, -999, 7, -999, 5,  7,  -999, 0],
    # Inspired by DFAgreat1.py Beat Connection — bouncy climbing arp
    "Bouncy Climb":    [0, 4, 7, 4, 7, 12, 7, 12,
                        0, 4, 7, 4, 5,  7,  4,  0],
    # Inspired by DFAgreat2.py Terje — rising cosmic sweep
    "Cosmic Sweep":    [0, 2, 4, 7, 9, 12, 9, 7,
                        4, 7, 9, 7, 4,  2,  0, -5],
    # Inspired by DFAgreat4.py Cavern — locked mechanical loop
    "Locked Loop":     [7, 4, 7, 4, 7, 4, 0, 4,
                        7, 4, 7, 4, 7, 0, 4, 7],
    # Inspired by DFAgreat6.py Unknown Zone — dark minimal grind
    "Dark Grind":      [0, -999, 3, -999, 5, -999, 3, -999,
                        0, -999, 3,  5,   3, -999, 0, -999],
}

# ─────────────────────────────────────────────
#  BASS PATTERNS — original, inspired by project files
# ─────────────────────────────────────────────
BASS_VARIATIONS = {
    "Synco Breath":    [0, -999, 0, -7,  0, -999, -5, -999,
                        0, -999, 0, -7, -5,  -7,  -5,  0],
    "Disco Engine":    [0, 0, -5, 0,  0,  0, -7, -5,
                        2, 2, -3, 2,  0, -5, -7,  0],
    "Cosmic Descend":  [0, -999, -5, -999, -7, -999, -5, 0,
                        2, -999, -3, -999, -5,  -3,  -5, 0],
    "Full Stomp":      [0,  0, -5,  0, -7,  0, -5, -7,
                        0,  0, -5,  0, -7, -5,  0,  0],
    "Industrial Drip": [0, -999, -999, 0, -2, -999, -999, -2,
                        0, -999,  -4,  0, -2,  -4,  -999,  0],
}

# ─────────────────────────────────────────────
#  TRACK 2 — LEAD SHADOW OCTAVE VARIATIONS
#  Track 2 mirrors the lead pattern exactly, note for note,
#  with octave displacement decided by a RUNNING NOTE COUNTER
#  that starts at the first note of the song and never resets
#  at the bar line — so the octave pattern drifts and evolves.
# ─────────────────────────────────────────────
SHADOW_VARIATIONS = {
    "Full Octave Down":  "all_down",     # every note -12
    "Alternating Down":  "alt",          # count of 2: note 2 down
    "Every 3rd Down":    "third",        # count of 3: note 3 down
    "Three-Two Pattern": "three_two",    # count of 5: notes 4,5 down
    "Random 4th":        "random4",      # count of 4: note 4 random +/-12
}

def shadow_offset(mode, counter, rng):
    """Return octave offset for this note based on running counter."""
    if mode == "all_down":
        return -12
    elif mode == "alt":
        return -12 if counter % 2 == 1 else 0
    elif mode == "third":
        return -12 if counter % 3 == 2 else 0
    elif mode == "three_two":
        return -12 if counter % 5 in (3, 4) else 0
    elif mode == "random4":
        if counter % 4 == 3:
            return rng.choice([-12, 12])
        return 0
    return 0

# ─────────────────────────────────────────────
#  DRUM STYLES — original, inspired by project files
# ─────────────────────────────────────────────
DRUM_VARIATIONS = {
    "Sister Drive":      "sister",
    "Ghost Machine":     "ghost",
    "Cowbell Stomp":     "cavern",
    "Poly Kick":         "poly",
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
    lead_pattern = LEAD_VARIATIONS[lead_var]
    bass_pattern = BASS_VARIATIONS[bass_var]
    shadow_mode  = SHADOW_VARIATIONS[shadow_var]
    drum_style   = DRUM_VARIATIONS[drum_var]
    structure    = STRUCTURE_STYLES[structure_name]

    rng = random.Random()

    beats_per_bar = 4
    steps_per_bar = 16
    total_beats   = int(length_min * 60 / (60 / bpm))
    total_bars    = total_beats // beats_per_bar
    step_dur      = beats_per_bar / steps_per_bar

    midi = MIDIFile(4, file_format=1)
    for t in range(4):
        midi.addTempo(t, 0, bpm)

    # Instruments — matching project file choices
    midi.addProgramChange(0, 0, 0, 81)   # Track 0 Lead:   Sawtooth
    midi.addProgramChange(1, 1, 0, 80)   # Track 1 Bass:   Square
    midi.addProgramChange(2, 2, 0, 81)   # Track 2 Shadow: Sawtooth (blends with lead)
    # Track 3: drums ch 9 = device ch 10

    sec_vols = {
        "intro": 60, "verse": 80, "build": 95,
        "peak": 110, "breakdown": 50, "outro": 95
    }

    song_end = total_bars * beats_per_bar  # loop boundary — clip durations here

    # RUNNING STEP COUNTER for the shadow track — never resets.
    # Advances on EVERY 16th-note slot from the start of the song,
    # including rests. Octave-down of a pause is still a pause,
    # but the counter moves on — so the octave pattern marches
    # forward uniformly no matter which lead is selected.
    step_counter = 0

    for bar in range(total_bars):
        position  = bar / total_bars
        section   = get_section(position, structure)
        base_vol  = sec_vols.get(section, 80)

        # DFA-style fill bars: the last bar of every section, and the
        # final bar of the song (which fills back into the loop start
        # so the track feels continuous when looped).
        if bar + 1 >= total_bars:
            is_fill_bar = True   # final bar fills into the loop point
        else:
            next_section = get_section((bar + 1) / total_bars, structure)
            is_fill_bar  = next_section != section

        for step in range(steps_per_bar):
            beat_time = bar * beats_per_bar + step * step_dur
            step_pos  = step % steps_per_bar

            # ── LEAD gating ───────────────────────────────────────
            if lead_var == "Sparse Pulse":
                lead_on = (0.15 < position < 0.5) or (position > 0.6)
            elif section == "breakdown":
                lead_on = step % 8 == 0
            else:
                lead_on = position > 0.10

            # ── LEAD + SHADOW (Tracks 0 and 2) ────────────────────
            interval = lead_pattern[step_pos]
            if interval != -999:
                # Root register, matching the DFAgreat files — no +12.
                # Keeps the lead in synth midrange (C3-C4 territory) and
                # leaves the top octave to the hats. Peak doubling below
                # is the only moment it reaches up.
                lead_note = safe_note(root_note + interval)
                lead_vol  = safe_vol(base_vol - 10)
                if section == "intro":
                    lead_vol = safe_vol(lead_vol * 0.6)
                dur = 0.45 if lead_var == "Sparse Pulse" else 0.2
                dur = min(dur, song_end - beat_time)  # don't ring past loop point

                if lead_on:
                    midi.addNote(0, 0, lead_note, beat_time, dur, lead_vol)
                    # Peak octave doubling on lead only
                    if section == "peak" and step % 4 == 0:
                        midi.addNote(0, 0, safe_note(lead_note + 12),
                                     beat_time, 0.18, safe_vol(lead_vol - 20))

                # ── SHADOW: mirrors the lead with octave logic ─
                # Offset comes from the global step counter, which
                # counts rests too — a pause gets the octave applied
                # to nothing, stays a pause, and the count moves on.
                # The shadow keeps playing through the Sparse Pulse
                # 50-60% dropout, holding the melody with the bass
                # while the lead sits out.
                sparse_gap = (lead_var == "Sparse Pulse"
                              and not lead_on
                              and 0.5 <= position <= 0.6)
                if position > 0.25 and (lead_on or sparse_gap):
                    offset = shadow_offset(shadow_mode, step_counter, rng)
                    shadow_note = safe_note(lead_note + offset)
                    shadow_vol  = safe_vol(lead_vol - 15)  # sits under the lead
                    midi.addNote(2, 2, shadow_note, beat_time, dur, shadow_vol)

            # Advance the shadow counter on EVERY slot — including
            # rests and steps where the lead is gated off — so the
            # octave pattern marches uniformly through the whole song.
            step_counter += 1

            # ── BASS (Track 1 / Device Ch 2) ──────────────────────
            if bass_var == "Full Stomp":
                bass_on = True
            elif bass_var == "Industrial Drip":
                bass_on = position > 0.02
            else:
                bass_on = position > 0.05

            if bass_on:
                interval = bass_pattern[step_pos]
                if interval != -999:
                    # An octave below root — the DFA pocket (D2 territory).
                    # Fundamentals lock with the kick; the shadow's octave
                    # drops now sit clearly above the bass instead of on it.
                    bass_note = safe_note(root_note + interval - 12)
                    bass_vol  = safe_vol(base_vol + 5)
                    if section == "intro":
                        bass_vol = safe_vol(bass_vol * 0.7)
                    elif section == "breakdown":
                        bass_vol = safe_vol(bass_vol * 0.75)
                    dur = 0.4 if bass_var == "Full Stomp" else 0.3
                    dur = min(dur, song_end - beat_time)  # don't ring past loop point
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

            # -- KICK --
            if drum_style in ("sister", "ghost", "cavern"):
                if step % 4 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            elif drum_style == "poly":
                if step % 4 == 0 or step % 3 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            elif drum_style == "sparse":
                if step % 8 == 0 or (step + 4) % 8 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)

            # -- SNARE -- (fill replaces the regular hits on fill bars)
            if step in [4, 12] and not (is_fill_bar and step == 12):
                if drum_style == "sister" and position > 0.10:
                    midi.addNote(3, 9, 38, beat_time, 0.2,
                                 get_vol(position, 70, 90))
                elif drum_style in ("ghost", "cavern", "poly"):
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)
                elif drum_style == "sparse" and position > 0.20:
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)

            # Ghost snare notes (skipped on fill bars where the fill takes over)
            if drum_style == "ghost" and step in [7, 15] and position > 0.10 \
                    and not (is_fill_bar and step == 15):
                midi.addNote(3, 9, 38, beat_time, 0.2,
                             safe_vol(snare_vol * 0.50))

            # -- HI-HATS --
            if drum_style == "sister":
                hat_v = safe_vol(70 + (step % 2) * 20)
                if section == "breakdown":
                    hat_v = safe_vol(hat_v * 0.5)
                midi.addNote(3, 9, 42, beat_time, 0.2, hat_v)
                pedal = [0.9,0,0.7,0,0.9,0,0.7,0,0.9,0,0.7,0,0.9,0,0.7,0]
                if pedal[step_pos] > 0:
                    # 0.02 late on purpose — the lazy-left-hand DFA flam
                    midi.addNote(3, 9, 44, beat_time + 0.02, 0.2,
                                 safe_vol(pedal[step_pos] * 85))
            elif drum_style == "ghost":
                # Main hat accents the offbeat 8ths (like Sister Drive)
                midi.addNote(3, 9, 42, beat_time, 0.2,
                             safe_vol(80 + (step % 2) * 20))
                # Second hat lives on the odd 16ths only — the in-between
                # "e" and "a" — opposite of Sister's downbeat pedal, so it
                # whispers between the main hits like its ghost snares do
                hat2 = [0,0.8,0,0.6,0,0.8,0,0.6,
                        0,0.8,0,0.6,0,0.8,0,0.6]
                if hat2[step_pos] > 0:
                    # 0.02 late on purpose — humanized second hat layer
                    midi.addNote(3, 9, 44, beat_time + 0.02, 0.2,
                                 safe_vol(hat2[step_pos] * 90))
            elif drum_style == "cavern":
                # Hats accent the offbeat 8ths (steps 3,7,11,15 in 1-count)
                # — contrary to the cowbell holding the downbeats. Stays
                # perfectly on-grid: rigid is this style's identity.
                if step % 4 == 2:
                    hat_v = safe_vol(hat_vol + 18)   # push against cowbell
                elif step % 2 == 0:
                    hat_v = hat_vol
                else:
                    hat_v = safe_vol(hat_vol - 12)
                midi.addNote(3, 9, 42, beat_time, 0.2, hat_v)
            elif drum_style == "poly":
                # Hats accent the holes where the tumbling kick ISN'T —
                # contrary accents against the kick instead of the hats
                kick_here = (step % 4 == 0 or step % 3 == 0)
                hat_v = safe_vol(hat_vol - 15) if kick_here \
                        else safe_vol(hat_vol + 12)
                midi.addNote(3, 9, 42, beat_time, 0.2, hat_v)
                # Late pedal hat traces the 3s, underlining the polyrhythm
                if step % 3 == 0:
                    # 0.02 late on purpose — drags against the tight kick
                    midi.addNote(3, 9, 44, beat_time + 0.02, 0.2,
                                 safe_vol(hat_vol - 8))
                if step % 3 == 0 and position > 0.2:
                    midi.addNote(3, 9, 46, beat_time, 0.2, 85)
            elif drum_style == "sparse":
                if step % 2 == 0:
                    vol = 85 if step % 4 == 0 else 70
                    # 0.02 late on purpose — swung industrial hats
                    midi.addNote(3, 9, 42, beat_time + 0.02, 0.2, vol)
                # Quiet pedal tick on the "a" before each beat — a whispered
                # anticipation against the swung hats. Stays sparse.
                if step % 4 == 3:
                    # 0.02 late on purpose — matches the swing
                    midi.addNote(3, 9, 44, beat_time + 0.02, 0.2,
                                 safe_vol(hat_vol - 22))
                if step % 6 == 0 and position > 0.5:
                    midi.addNote(3, 9, 46, beat_time, 0.2, 80)

            # -- COWBELL (Cowbell Stomp only) --
            if drum_style == "cavern" and step % 4 == 0 and position > 0.10:
                midi.addNote(3, 9, 56, beat_time, 0.2, 90)

            # -- OPEN HAT in build/peak --
            if drum_style in ("sister", "ghost") and step == 9:
                if section in ("peak", "build"):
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
        self.root.title("DFA MIDI Generator M")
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
            ("TRACK 0 — LEAD SYNTH",     LEAD_VARIATIONS,   "lead_var",   "Bouncy Climb"),
            ("TRACK 1 — BASS",            BASS_VARIATIONS,   "bass_var",   "Disco Engine"),
            ("TRACK 2 — LEAD SHADOW",     SHADOW_VARIATIONS, "shadow_var", "Alternating Down"),
            ("TRACK 3 — DRUMS",           DRUM_VARIATIONS,   "drum_var",   "Sister Drive"),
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
