#!/usr/bin/env python3
"""
Disco Fever DFA Generator - GUI Version
Build your own 4-chord progression with root note + chord type dropdowns
"""

from midiutil import MIDIFile
import tkinter as tk
from tkinter import ttk, messagebox
import random
import os

# Root note to MIDI note mapping
ROOT_NOTES = {
    'C': 60, 'C#': 61, 'Db': 61,
    'D': 62, 'D#': 63, 'Eb': 63,
    'E': 64,
    'F': 65, 'F#': 66, 'Gb': 66,
    'G': 67, 'G#': 68, 'Ab': 68,
    'A': 69, 'A#': 70, 'Bb': 70,
    'B': 71
}

# Chord quality intervals
CHORD_TYPES = {
    'Major': [0, 4, 7],
    'Minor': [0, 3, 7],
    'Sus2': [0, 2, 7],
    'Sus4': [0, 5, 7],
    'Augmented': [0, 4, 8],
    'Diminished': [0, 3, 6],
    'Major 7': [0, 4, 7, 11],
    'Minor 7': [0, 3, 7, 10],
    'Dominant 7': [0, 4, 7, 10],
    '7sus4': [0, 5, 7, 10],
    'Power (5)': [0, 7]
}

class DiscoFeverGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Disco Fever DFA Generator")
        self.root.geometry("650x550")
        
        # Default progression: G Minor → C Minor → D Minor → Eb Major
        self.default_roots = ['G', 'C', 'D', 'D#/Eb']
        self.default_types = ['Minor', 'Minor', 'Minor', 'Major']
        
        self.create_widgets()
        
    def create_widgets(self):
        # Title
        title = tk.Label(self.root, text="Disco Fever DFA Generator", 
                        font=("Arial", 16, "bold"))
        title.pack(pady=10)
        
        subtitle = tk.Label(self.root, text="Build Your 4-Chord Disco Progression", 
                           font=("Arial", 11))
        subtitle.pack(pady=5)
        
        # Frame for chord selections
        chord_frame = ttk.LabelFrame(self.root, text="Chord Progression (8 Dropdowns)", padding="20")
        chord_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Lists for dropdowns
        self.root_dropdowns = []
        self.type_dropdowns = []
        
        # Root note options
        root_options = ['C', 'C#/Db', 'D', 'D#/Eb', 'E', 'F', 'F#/Gb', 'G', 'G#/Ab', 'A', 'A#/Bb', 'B']
        type_options = list(CHORD_TYPES.keys())
        
        # Create 4 rows (one for each chord)
        for i in range(4):
            # Chord number label
            chord_label = ttk.Label(chord_frame, text=f"Chord {i+1}:", 
                                   font=("Arial", 10, "bold"))
            chord_label.grid(row=i, column=0, sticky=tk.W, pady=10, padx=5)
            
            # Root note dropdown
            root_dropdown = ttk.Combobox(chord_frame, values=root_options, 
                                        state='readonly', width=12)
            root_dropdown.set(self.default_roots[i])
            root_dropdown.grid(row=i, column=1, pady=10, padx=5)
            self.root_dropdowns.append(root_dropdown)
            
            # Chord type dropdown
            type_dropdown = ttk.Combobox(chord_frame, values=type_options,
                                        state='readonly', width=15)
            type_dropdown.set(self.default_types[i])
            type_dropdown.grid(row=i, column=2, pady=10, padx=5)
            self.type_dropdowns.append(type_dropdown)
            
            # Preview label
            preview_label = ttk.Label(chord_frame, text="", 
                                     font=("Arial", 9), foreground="gray")
            preview_label.grid(row=i, column=3, sticky=tk.W, pady=10, padx=5)
            
            # Update preview when either dropdown changes
            root_dropdown.bind('<<ComboboxSelected>>', 
                             lambda e, idx=i, lbl=preview_label: self.update_chord_preview(idx, lbl))
            type_dropdown.bind('<<ComboboxSelected>>',
                             lambda e, idx=i, lbl=preview_label: self.update_chord_preview(idx, lbl))
            
            # Initial preview
            self.update_chord_preview(i, preview_label)
        
        # Settings frame
        settings_frame = ttk.LabelFrame(self.root, text="Settings", padding="10")
        settings_frame.pack(pady=10, padx=20, fill=tk.X)
        
        # BPM selector
        ttk.Label(settings_frame, text="BPM:", font=("Arial", 10)).grid(row=0, column=0, padx=10)
        self.bpm_var = tk.StringVar(value="118")
        bpm_combo = ttk.Combobox(settings_frame, textvariable=self.bpm_var, 
                                values=['108', '118', '128'], state='readonly', width=8)
        bpm_combo.grid(row=0, column=1, padx=5)
        
        # Length selector
        ttk.Label(settings_frame, text="Length:", font=("Arial", 10)).grid(row=0, column=2, padx=10)
        self.length_var = tk.StringVar(value="6.5")
        length_combo = ttk.Combobox(settings_frame, textvariable=self.length_var,
                                   values=['3.0', '4.5', '6.0', '6.5', '8.0'], state='readonly', width=8)
        length_combo.grid(row=0, column=3, padx=5)
        ttk.Label(settings_frame, text="minutes", font=("Arial", 9), foreground="gray").grid(row=0, column=4, padx=5)
        
        # Generate button
        generate_btn = ttk.Button(self.root, text="Generate Disco Fever MIDI (or press Enter)", 
                                 command=self.generate_midi)
        generate_btn.pack(pady=15)
        
        # Status label
        self.status_label = tk.Label(self.root, text="Ready to generate disco fever!", font=("Arial", 9))
        self.status_label.pack(pady=5)
        
        # Bind Enter key
        self.root.bind('<Return>', lambda e: self.generate_midi())
    
    def update_chord_preview(self, idx, label):
        """Update the chord preview"""
        root_text = self.root_dropdowns[idx].get()
        type_text = self.type_dropdowns[idx].get()
        
        # Get the actual root note (handle sharps/flats)
        root = root_text.split('/')[0]
        
        preview = f"{root} {type_text}"
        label.config(text=preview)
    
    def generate_midi(self):
        """Generate MIDI with selected chord progression"""
        # Build progression from dropdowns
        progression = []
        chord_names = []
        root_letters = []
        
        for i in range(4):
            root_text = self.root_dropdowns[i].get()
            type_text = self.type_dropdowns[i].get()
            
            # Get actual root note (handle slash notation)
            root = root_text.split('/')[0]
            
            # Get MIDI note for root
            if root == 'C#':
                root_midi = ROOT_NOTES['C#']
            elif root == 'D#':
                root_midi = ROOT_NOTES['D#']
            elif root == 'F#':
                root_midi = ROOT_NOTES['F#']
            elif root == 'G#':
                root_midi = ROOT_NOTES['G#']
            elif root == 'A#':
                root_midi = ROOT_NOTES['A#']
            else:
                root_midi = ROOT_NOTES[root]
            
            # Get chord intervals
            intervals = CHORD_TYPES[type_text]
            
            # Build chord (root + intervals)
            chord = [root_midi + interval for interval in intervals]
            progression.append(chord)
            chord_names.append(f"{root} {type_text}")
            
            # Clean root for filename
            root_clean = root.replace('#', '').replace('b', '')
            root_letters.append(root_clean)
        
        # Get settings
        bpm = int(self.bpm_var.get())
        length = float(self.length_var.get())
        
        # Generate filename with chord progression
        chord_string = ''.join(root_letters).lower()
        filename = f"disco_{bpm}bpm{chord_string}.mid"
        
        self.status_label.config(text="Generating Disco Fever MIDI...")
        self.root.update()
        
        # Generate MIDI
        success = create_disco_dfa_remix(filename, length, progression, bpm, chord_names)
        
        if success:
            progression_str = " → ".join(chord_names)
            self.status_label.config(text=f"✓ Generated: {filename}")
            messagebox.showinfo("Success", 
                f"Disco Fever MIDI created:\n{filename}\n\nProgression:\n{progression_str}\n\nBPM: {bpm}\nLength: {length} minutes")
        else:
            self.status_label.config(text="✗ Generation failed")
            messagebox.showerror("Error", "Failed to create MIDI file")

def safe_vol(vol):
    """Ensure volume is within valid MIDI range"""
    return max(0, min(127, int(vol)))

def get_vol(pos, start=0, end=127):
    """Helper function to calculate volume based on position"""
    return int(start + (pos * (end - start)))

def create_disco_dfa_remix(output_file: str, length_minutes: float, progression, tempo: int, chord_names):
    """
    Create a DFA-compliant disco remix with custom chord progression
    Full original complexity restored: alternating patterns, dense rhythms
    """
    
    # Create DFA-compliant MIDI file
    midi = MIDIFile(4, file_format=1)
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # DFA-compliant instrument mapping (0-25 range only)
    midi.addProgramChange(0, 0, 0, 25)    # Track 0: Guitar Harmonics - lead synth
    midi.addProgramChange(1, 1, 0, 4)     # Track 1: Electric Piano - synth bass
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Acoustic Piano - stabs
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # ORIGINAL PATTERNS - Main disco-inspired bassline with DFA angular flavor
    bass_pattern = [
        0, 0, 7, 0, 0, 0, 7, 0,
        0, 0, 7, 0, 5, 3, 2, 0
    ]
    
    # ORIGINAL - Secondary bass pattern for variation
    alt_bass_pattern = [
        0, 0, 0, 0, 7, 7, 10, 7,
        5, 5, 3, 3, 2, 2, 0, 0
    ]
    
    # ORIGINAL - Synth line pattern with disco influence
    synth_pattern = [
        7, 7, 10, 7, 12, 10, 7, 5,
        7, 7, 10, 7, 5, 3, 5, 0
    ]
    
    # ORIGINAL - Secondary synth pattern for development
    alt_synth_pattern = [
        12, 10, 12, 15, 12, 10, 7, 5,
        7, 10, 12, 10, 7, 5, 7, 3
    ]
    
    # ORIGINAL - Piano/stab pattern
    piano_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 1, 0
    ]
    
    # DFA song structure
    sections = {
        "intro": (0.0, 0.12),
        "build1": (0.12, 0.20),
        "groove1": (0.20, 0.35),
        "breakdown1": (0.35, 0.45),
        "build2": (0.45, 0.55),
        "groove2": (0.55, 0.70),
        "breakdown2": (0.70, 0.80),
        "build3": (0.80, 0.90),
        "peak": (0.90, 0.95),
        "outro": (0.95, 1.0)
    }
    
    def get_current_section(position):
        """Get current section based on position"""
        for section, (start, end) in sections.items():
            if start <= position < end:
                return section
        return "outro"
    
    print(f"Generating {total_bars} bars with FULL ORIGINAL COMPLEXITY...")
    print(f"Progression: {chord_names}")
    
    # Generate all bars with FULL ORIGINAL DENSITY
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_current_section(position)
        
        # Get current chord from custom progression
        chord_index = bar % len(progression)
        current_chord = progression[chord_index]
        root_note = current_chord[0]  # Use first note as root
        
        # PIANO/STABS - ORIGINAL FULL COMPLEXITY
        for step in range(16):
            if piano_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                if section == "intro":
                    if bar > total_bars * 0.08:
                        piano_vol = safe_vol(get_vol(position, 60, 75))
                        for note in current_chord[:3]:
                            if 0 <= note <= 127:
                                midi.addNote(2, 2, note, beat_time, 0.15, piano_vol)
                
                elif section in ["build1", "build2", "build3"]:
                    build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    piano_vol = safe_vol(get_vol(position, 70 + int(build_progress * 15), 90))
                    for note in current_chord[:3]:
                        if 0 <= note <= 127:
                            midi.addNote(2, 2, note, beat_time, 0.15, piano_vol)
                
                elif section in ["groove1", "groove2"]:
                    piano_vol = safe_vol(get_vol(position, 85, 100))
                    for note in current_chord[:3]:
                        if 0 <= note <= 127:
                            midi.addNote(2, 2, note, beat_time, 0.15, piano_vol)
                
                elif section == "peak":
                    piano_vol = safe_vol(get_vol(position, 95, 110))
                    for note in current_chord[:3]:
                        if 0 <= note <= 127:
                            midi.addNote(2, 2, note, beat_time, 0.12, piano_vol)
                
                elif section in ["breakdown1", "breakdown2"]:
                    if step % 8 == 0:
                        piano_vol = safe_vol(get_vol(position, 65, 80))
                        for note in current_chord[:3]:
                            if 0 <= note <= 127:
                                midi.addNote(2, 2, note, beat_time, 0.3, piano_vol)
                
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    piano_vol = safe_vol(int(get_vol(position, 75, 90) * fade_factor))
                    for note in current_chord[:3]:
                        if 0 <= note <= 127:
                            midi.addNote(2, 2, note, beat_time, 0.2, piano_vol)
        
        # DRUMS - ORIGINAL FULL 6-DRUM COMPLEXITY
        for step in range(16):
            beat_time = time + step * 0.25
            kick_hit = False
            
            if section == "intro":
                if step % 4 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.25, 100)  # Kick
                    kick_hit = True
                if step == 6 or step == 14:
                    midi.addNote(3, 9, 38, beat_time, 0.2, 90)  # Snare
                if step % 2 == 1:
                    midi.addNote(3, 9, 42, beat_time, 0.15, 70)  # Closed hat
            
            elif section in ["build1", "build2", "build3"]:
                if step % 4 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.25, 110)  # Kick
                    kick_hit = True
                if step == 6 or step == 14:
                    midi.addNote(3, 9, 38, beat_time, 0.2, 95)  # Snare
                    midi.addNote(3, 9, 39, beat_time, 0.2, 85)  # Clap
                if step % 2 == 1:
                    midi.addNote(3, 9, 42, beat_time, 0.15, 75)  # Closed hat
                
                # Add ride cymbal hits during builds
                if step % 8 == 3 and bar % 4 >= 2:
                    midi.addNote(3, 9, 51, beat_time, 0.15, 85)  # Ride
            
            elif section in ["groove1", "groove2"]:
                # Four-on-floor kick
                if step % 4 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.25, 115)  # Kick
                    kick_hit = True
                # Snare and clap on backbeat
                if step == 6 or step == 14:
                    midi.addNote(3, 9, 38, beat_time, 0.2, 100)  # Snare
                    midi.addNote(3, 9, 39, beat_time, 0.2, 90)  # Clap
                # Consistent 16th note hats
                if step % 2 == 1:
                    midi.addNote(3, 9, 42, beat_time, 0.15, 80)  # Closed hat
                # Occasional open hats
                if step % 8 == 3 and random.random() < 0.3:
                    midi.addNote(3, 9, 46, beat_time, 0.2, 75)  # Open hat
            
            elif section == "peak":
                # Maximum intensity four-on-floor
                if step % 4 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.25, 120)  # Kick
                    kick_hit = True
                if step == 6 or step == 14:
                    midi.addNote(3, 9, 38, beat_time, 0.2, 105)  # Snare
                    midi.addNote(3, 9, 39, beat_time, 0.2, 95)  # Clap
                if step % 2 == 1:
                    midi.addNote(3, 9, 42, beat_time, 0.15, 85)  # Closed hat
                # DFA signature ride on specific bars
                if bar % 8 == 6 and step == 10:
                    midi.addNote(3, 9, 51, beat_time, 0.15, 95)  # Ride
            
            elif section in ["breakdown1", "breakdown2"]:
                # Sparse minimal drums
                if step % 8 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.25, 90)  # Sparse kick
                    kick_hit = True
                if step % 4 == 1:
                    midi.addNote(3, 9, 42, beat_time, 0.15, 60)  # Sparse hats
                # Occasional open hat for atmosphere
                if step == 7 and bar % 4 == 0:
                    midi.addNote(3, 9, 46, beat_time, 0.3, 55)  # Open hat
            
            elif section == "outro":
                if step % 4 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    midi.addNote(3, 9, 36, beat_time, 0.25, int(95 * fade_factor))
                    kick_hit = True
                if step % 2 == 1:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    midi.addNote(3, 9, 42, beat_time, 0.15, int(65 * fade_factor))
        
        # BASS - ORIGINAL ALTERNATING PATTERN COMPLEXITY
        for step in range(16):
            beat_time = time + step * 0.25
            
            if section == "intro":
                # Minimal bass entry
                if bar > total_bars * 0.06 and step % 8 == 0:
                    bass_vol = safe_vol(get_vol(position, 70, 85))
                    bass_note = root_note - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
            
            elif section in ["build1", "build2", "build3"]:
                # Building bass pattern
                if step % 2 == 0:
                    build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    bass_vol = safe_vol(get_vol(position, 80 + int(build_progress * 15), 105))
                    
                    # Use main bass pattern during builds
                    bass_idx = step // 2 % len(bass_pattern)
                    bass_offset = bass_pattern[bass_idx]
                    bass_note = root_note + bass_offset - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.22, bass_vol)
            
            elif section in ["groove1", "groove2"]:
                # FULL DENSITY - alternating patterns based on bar and section
                if step % 2 == 0:
                    # Alternate between patterns for variation (ORIGINAL BEHAVIOR)
                    if section == "groove2" or bar % 2 == 1:
                        bass_idx = step // 2 % len(alt_bass_pattern)
                        bass_offset = alt_bass_pattern[bass_idx]
                    else:
                        bass_idx = step // 2 % len(bass_pattern)
                        bass_offset = bass_pattern[bass_idx]
                    
                    bass_vol = safe_vol(get_vol(position, 90, 110))
                    bass_note = root_note + bass_offset - 12
                    if 0 <= bass_note <= 127:
                        note_length = 0.22 if section != "peak" else 0.18
                        midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            elif section == "peak":
                # Maximum intensity bass
                if step % 2 == 0:
                    bass_vol = safe_vol(get_vol(position, 100, 115))
                    bass_idx = step // 2 % len(alt_bass_pattern)
                    bass_offset = alt_bass_pattern[bass_idx]
                    bass_note = root_note + bass_offset - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.18, bass_vol)
            
            elif section in ["breakdown1", "breakdown2"]:
                # Sparse, atmospheric bass
                if step % 8 == 0:
                    bass_vol = safe_vol(get_vol(position, 75, 90))
                    bass_note = root_note - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.4, bass_vol)
            
            elif section == "outro":
                # Gradually simplifying pattern
                if step % 4 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    bass_vol = safe_vol(int(get_vol(position, 85, 100) * fade_factor))
                    bass_note = root_note - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.25, bass_vol)
        
        # LEAD SYNTH - ORIGINAL ALTERNATING PATTERN COMPLEXITY
        for step in range(16):
            beat_time = time + step * 0.25
            
            if section == "intro":
                # Minimal synth hints
                if bar > total_bars * 0.08 and step % 8 == 0:
                    synth_vol = safe_vol(get_vol(position, 65, 80))
                    synth_idx = (bar % 2) * 2 + (step // 8)
                    synth_note = root_note + synth_pattern[synth_idx * 4] + 12
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.5, synth_vol)
            
            elif section in ["build1", "build2", "build3"]:
                # Building pattern intensity
                if step % 4 == 0:
                    build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    synth_vol = safe_vol(get_vol(position, 70 + int(build_progress * 15), 90))
                    
                    synth_idx = (bar % 4 * 4 + step // 4) % len(synth_pattern)
                    synth_note = root_note + synth_pattern[synth_idx] + 12
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.3, synth_vol)
            
            elif section in ["groove1", "groove2"]:
                # FULL DENSITY - main synth lines - alternate between patterns (ORIGINAL)
                if step % 2 == 0:
                    synth_vol = safe_vol(get_vol(position, 80, 95))
                    
                    # Alternate between patterns for variety (ORIGINAL BEHAVIOR)
                    if bar % 2 == 0:
                        synth_idx = step // 2 % len(synth_pattern)
                        synth_note = root_note + synth_pattern[synth_idx] + 12
                    else:
                        synth_idx = step // 2 % len(alt_synth_pattern)
                        synth_note = root_note + alt_synth_pattern[synth_idx] + 12
                    
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.25, synth_vol)
            
            elif section in ["breakdown1", "breakdown2"]:
                # Atmospheric, sparse synth elements
                if step % 8 == 0:
                    synth_vol = safe_vol(get_vol(position, 70, 85))
                    synth_idx = bar % 4
                    # Use actual chord tones from progression
                    chord_tone = current_chord[synth_idx % len(current_chord)] - root_note
                    synth_note = root_note + chord_tone + 24  # Two octaves up
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 1.0, synth_vol)
            
            elif section == "peak":
                # Most intense synth pattern
                if step % 2 == 0:
                    synth_vol = safe_vol(get_vol(position, 90, 105))
                    
                    synth_idx = step // 2 % len(alt_synth_pattern)
                    synth_note = root_note + alt_synth_pattern[synth_idx] + 12
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.2, synth_vol)
                    
                    # Add octave doubling for peak intensity (ORIGINAL)
                    if step % 4 == 0:
                        higher_note = synth_note + 12
                        if 0 <= higher_note <= 127:
                            midi.addNote(0, 0, higher_note, beat_time, 0.2, synth_vol - 15)
            
            elif section == "outro":
                # Fading melody elements
                if step % 4 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    synth_vol = safe_vol(int(get_vol(position, 75, 90) * fade_factor))
                    
                    synth_idx = step // 4 % 4
                    synth_note = root_note + synth_pattern[synth_idx * 2] + 12
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.4, synth_vol)
    
    # Write the MIDI file
    try:
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        print(f"✓ Successfully created: {output_file}")
        print(f"✓ Track length: {total_bars} bars at {tempo} BPM")
        print(f"✓ FULL ORIGINAL COMPLEXITY with alternating patterns restored!")
        return True
    except Exception as e:
        print(f"✗ Error writing file: {str(e)}")
        return False

if __name__ == "__main__":
    root = tk.Tk()
    app = DiscoFeverGUI(root)
    root.mainloop()
