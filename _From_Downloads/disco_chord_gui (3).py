#!/usr/bin/env python3
"""
70s Disco DFA Remix Generator - GUI Version
Select your own 4-chord progression including sus chords
"""

from midiutil import MIDIFile
import tkinter as tk
from tkinter import ttk, messagebox
import random
import os
from dataclasses import dataclass

@dataclass
class DrumConfig:
    """Limited drum kit as per requirements"""
    KICK: int = 36
    SNARE: int = 38
    CLAP: int = 39
    HIHAT_CLOSED: int = 42
    HIHAT_OPEN: int = 46
    RIDE: int = 51

# Root note to MIDI note mapping (using middle C octave)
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

class DiscoGeneratorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("70s Disco DFA Generator - Chord Builder")
        self.root.geometry("650x500")
        
        # Default progression: C Major, A Minor, F Major, G Major
        self.default_roots = ['C', 'A', 'F', 'G']
        self.default_types = ['Major', 'Minor', 'Major', 'Major']
        
        self.create_widgets()
        
    def create_widgets(self):
        # Title
        title = tk.Label(self.root, text="70s Disco DFA Generator", 
                        font=("Arial", 16, "bold"))
        title.pack(pady=10)
        
        subtitle = tk.Label(self.root, text="Build Your 4-Chord Progression", 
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
        
        ttk.Label(settings_frame, text="(108=chill, 118=disco, 128=high energy)", 
                 font=("Arial", 8), foreground="gray").grid(row=0, column=2, padx=5)
        
        # Generate button
        generate_btn = ttk.Button(self.root, text="Generate Disco MIDI (or press Enter)", 
                                 command=self.generate_midi)
        generate_btn.pack(pady=15)
        
        # Status label
        self.status_label = tk.Label(self.root, text="Ready to generate!", font=("Arial", 9))
        self.status_label.pack(pady=5)
        
        # Bind Enter key
        self.root.bind('<Return>', lambda e: self.generate_midi())
    
    def update_chord_preview(self, idx, label):
        """Update the chord preview"""
        root_text = self.root_dropdowns[idx].get()
        type_text = self.type_dropdowns[idx].get()
        
        # Get the actual root note (handle sharps/flats)
        root = root_text.split('/')[0]  # Take first option if slash notation
        
        preview = f"{root} {type_text}"
        label.config(text=preview)
    
    def generate_midi(self):
        """Generate MIDI with selected chord progression"""
        # Build progression from dropdowns
        progression = []
        chord_names = []
        
        for i in range(4):
            root_text = self.root_dropdowns[i].get()
            type_text = self.type_dropdowns[i].get()
            
            # Get actual root note (handle slash notation like C#/Db)
            root = root_text.split('/')[0]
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
        
        # Get BPM
        bpm = int(self.bpm_var.get())
        
        # Generate filename with chord progression
        # Extract root notes for filename (e.g., CGAG)
        root_letters = []
        for i in range(4):
            root_text = self.root_dropdowns[i].get()
            # Get first letter/note name (handle slash notation)
            root = root_text.split('/')[0]
            # Remove sharp/flat symbols for filename
            root_clean = root.replace('#', '').replace('b', '')
            root_letters.append(root_clean)
        
        chord_string = ''.join(root_letters).lower()
        filename = f"disco_{bpm}bpm{chord_string}.mid"
        
        self.status_label.config(text="Generating MIDI...")
        self.root.update()
        
        # Generate MIDI
        success = create_dfa_remix(progression, bpm, filename, chord_names)
        
        if success:
            progression_str = " → ".join(chord_names)
            self.status_label.config(text=f"✓ Generated: {filename}")
            messagebox.showinfo("Success", 
                f"MIDI file created: {filename}\n\nProgression:\n{progression_str}\n\nBPM: {bpm}")
        else:
            self.status_label.config(text="✗ Generation failed")
            messagebox.showerror("Error", "Failed to create MIDI file")

def clamp_velocity(velocity: int) -> int:
    """Ensure velocity is within MIDI range"""
    return max(0, min(127, velocity))

def create_dfa_remix(progression, bpm, filename, chord_names):
    """Generate DFA-style disco remix with custom chord progression"""
    
    # Create MIDI file with required configuration
    midi = MIDIFile(4, file_format=1)
    
    # Set tempo for all tracks
    for track in range(4):
        midi.addTempo(track, 0, bpm)
    
    # Set instruments (0-25 range ONLY)
    midi.addProgramChange(0, 0, 0, 4)   # Electric Piano for lead
    midi.addProgramChange(1, 1, 0, 1)   # Bright Acoustic for bass
    midi.addProgramChange(2, 2, 0, 0)   # Acoustic Grand for stabs
    
    # Calculate bars based on BPM (3-minute track)
    total_beats = 3 * bpm
    total_bars = total_beats // 4
    
    # Section boundaries
    sections = {
        'intro': (0, total_bars//8),
        'verse': (total_bars//8, total_bars//2),
        'chorus': (total_bars//2, 3*total_bars//4),
        'breakdown': (3*total_bars//4, 7*total_bars//8),
        'build': (7*total_bars//8, 15*total_bars//16),
        'peak': (15*total_bars//16, total_bars)
    }
    
    # Bass patterns
    bass_patterns = [
        [0, -1, 7, -1, 3, -1, 5, -1],    # DFA sparse funk
        [0, -1, 3, -1, 7, -1, 0, -1],    # Driving pattern
    ]
    selected_bass_pattern = random.choice(bass_patterns)
    
    # Arp patterns
    arp_patterns = [
        [0, 4, 7, 4, 0, 7, 4, 0],       # Classic house
        [0, 7, 4, 7, 0, 4, 7, 0],       # Up-down
    ]
    selected_arp_pattern = random.choice(arp_patterns)
    
    # Event lists
    lead_events = []
    bass_events = []
    piano_events = []
    drum_events = []
    
    # Generate music
    print(f"Generating {total_bars} bars...")
    print(f"Progression: {chord_names}")
    
    for bar in range(total_bars):
        # Determine current section
        current_section = 'intro'
        for section_name, (start, end) in sections.items():
            if start <= bar < end:
                current_section = section_name
                break
        
        # Get current chord from progression (cycle through 4 chords)
        chord_index = bar % len(progression)
        current_chord = progression[chord_index]
        
        # Track 0: Lead Synth
        if current_section not in ['intro', 'breakdown']:
            for eighth_note in range(8):
                arp_index = eighth_note % len(selected_arp_pattern)
                interval_index = selected_arp_pattern[arp_index]
                
                # Map arp pattern to chord tones
                if interval_index >= 0 and interval_index < 12:
                    # Find closest chord tone to this interval
                    chord_tone_idx = 0
                    for idx, note in enumerate(current_chord):
                        if (note % 12) == (current_chord[0] % 12 + interval_index) % 12:
                            chord_tone_idx = idx
                            break
                    
                    if chord_tone_idx < len(current_chord):
                        note = current_chord[chord_tone_idx]
                        if 48 <= note <= 84:
                            velocity = clamp_velocity(random.randint(75, 95))
                            lead_events.append((0, 0, note, bar * 4 + eighth_note * 0.5, 0.4, velocity))
        
        # Track 1: Bass
        bass_root = current_chord[0] - 24  # Two octaves down
        for eighth_note in range(8):
            pattern_index = eighth_note % len(selected_bass_pattern)
            interval = selected_bass_pattern[pattern_index]
            
            if interval >= 0:
                note = bass_root + interval
                if 24 <= note <= 60:
                    velocity = clamp_velocity(random.randint(90, 110))
                    bass_events.append((1, 1, note, bar * 4 + eighth_note * 0.5, 0.4, velocity))
        
        # Track 2: Piano/Stabs
        if current_section in ['verse', 'chorus', 'peak'] and bar % 2 == 0:
            for beat in [0.5, 2.5]:
                for note in current_chord[:3]:  # First 3 notes of chord
                    if 48 <= note <= 84:
                        velocity = clamp_velocity(random.randint(85, 105))
                        piano_events.append((2, 2, note, bar * 4 + beat, 0.2, velocity))
        
        # Track 3: Drums
        for beat in range(4):
            beat_time = bar * 4 + beat
            
            # Kick on 1 and 3
            if beat in [0, 2]:
                drum_events.append((3, 9, DrumConfig.KICK, beat_time, 0.5, 110))
            
            # Snare on 2 and 4
            if beat in [1, 3]:
                drum_events.append((3, 9, DrumConfig.SNARE, beat_time, 0.5, 100))
                if current_section in ['chorus', 'peak', 'build']:
                    drum_events.append((3, 9, DrumConfig.CLAP, beat_time, 0.5, 80))
            
            # Hi-hats
            for sixteenth in range(4):
                hat_time = beat_time + (sixteenth * 0.25)
                if sixteenth % 2 == 1:
                    hat_vel = clamp_velocity(random.randint(60, 75))
                    drum_events.append((3, 9, DrumConfig.HIHAT_CLOSED, hat_time, 0.1, hat_vel))
                    
                    if random.random() < 0.2 and current_section in ['chorus', 'peak']:
                        drum_events.append((3, 9, DrumConfig.HIHAT_OPEN, hat_time, 0.2, 65))
        
        # DFA signature: Cowbell (using RIDE)
        if current_section in ['build', 'peak'] and bar % 8 == 6:
            drum_events.append((3, 9, DrumConfig.RIDE, bar * 4 + 2.5, 0.1, 85))
    
    # Add all events to MIDI
    print(f"Adding {len(lead_events)} lead events...")
    for track, channel, note, time, duration, velocity in lead_events:
        midi.addNote(track, channel, note, time, duration, velocity)
    
    print(f"Adding {len(bass_events)} bass events...")
    for track, channel, note, time, duration, velocity in bass_events:
        midi.addNote(track, channel, note, time, duration, velocity)
    
    print(f"Adding {len(piano_events)} piano events...")
    for track, channel, note, time, duration, velocity in piano_events:
        midi.addNote(track, channel, note, time, duration, velocity)
    
    print(f"Adding {len(drum_events)} drum events...")
    for track, channel, note, time, duration, velocity in drum_events:
        midi.addNote(track, channel, note, time, duration, velocity)
    
    # Write file
    try:
        with open(filename, "wb") as f:
            midi.writeFile(f)
        print(f"✓ Successfully created: {filename}")
        print(f"✓ Track length: {total_bars} bars at {bpm} BPM")
        return True
    except Exception as e:
        print(f"✗ Error writing file: {str(e)}")
        return False

if __name__ == "__main__":
    root = tk.Tk()
    app = DiscoGeneratorGUI(root)
    root.mainloop()
