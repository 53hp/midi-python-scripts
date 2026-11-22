#!/usr/bin/env python3
"""
Rancid Detroit Disco Punk Remix Generator - GUI Version
Customize section lengths with visual interface
"""

from midiutil import MIDIFile
import tkinter as tk
from tkinter import ttk, messagebox
import os

class RancidGeneratorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Rancid Detroit Disco Punk Generator")
        self.root.geometry("500x450")
        
        # Default section lengths (must total 64)
        self.sections = {
            'Intro': 8,
            'Verse 1': 8,
            'Chorus 1': 8,
            'Verse 2': 8,
            'Chorus 2': 8,
            'Breakdown': 8,
            'Build': 8,
            'Peak': 8
        }
        
        self.create_widgets()
        
    def create_widgets(self):
        # Title
        title = tk.Label(self.root, text="Rancid Detroit Disco Punk", 
                        font=("Arial", 16, "bold"))
        title.pack(pady=10)
        
        subtitle = tk.Label(self.root, text="Customize Section Lengths (Total must = 64 bars)", 
                           font=("Arial", 10))
        subtitle.pack(pady=5)
        
        # Frame for section inputs
        input_frame = ttk.Frame(self.root, padding="20")
        input_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create input fields for each section
        self.entries = {}
        row = 0
        for section, default_bars in self.sections.items():
            # Label
            label = ttk.Label(input_frame, text=f"{section}:", width=15)
            label.grid(row=row, column=0, sticky=tk.W, pady=5)
            
            # Entry field
            entry = ttk.Entry(input_frame, width=10)
            entry.insert(0, str(default_bars))
            entry.grid(row=row, column=1, padx=10, pady=5)
            self.entries[section] = entry
            
            # Bars label
            bars_label = ttk.Label(input_frame, text="bars")
            bars_label.grid(row=row, column=2, sticky=tk.W, pady=5)
            
            # Bind to update total on change
            entry.bind('<KeyRelease>', self.update_total)
            
            row += 1
        
        # Total display
        total_frame = ttk.Frame(self.root)
        total_frame.pack(pady=10)
        
        ttk.Label(total_frame, text="Total:", font=("Arial", 12, "bold")).pack(side=tk.LEFT, padx=5)
        self.total_label = ttk.Label(total_frame, text="64 bars", 
                                     font=("Arial", 12, "bold"), foreground="green")
        self.total_label.pack(side=tk.LEFT)
        
        # Generate button
        generate_btn = ttk.Button(self.root, text="Generate MIDI (or press Enter)", 
                                 command=self.generate_midi, style='Accent.TButton')
        generate_btn.pack(pady=20)
        
        # Status label
        self.status_label = tk.Label(self.root, text="", font=("Arial", 9))
        self.status_label.pack(pady=5)
        
        # Bind Enter key to generate
        self.root.bind('<Return>', lambda event: self.generate_midi())
        
    def update_total(self, event=None):
        """Update the total bars display"""
        total = 0
        valid = True
        
        for section, entry in self.entries.items():
            try:
                value = int(entry.get())
                if value < 0:
                    valid = False
                total += value
            except ValueError:
                valid = False
        
        if not valid:
            self.total_label.config(text="Invalid input", foreground="red")
        elif total == 64:
            self.total_label.config(text=f"{total} bars ✓", foreground="green")
        elif total < 64:
            self.total_label.config(text=f"{total} bars (need {64-total} more)", foreground="orange")
        else:
            self.total_label.config(text=f"{total} bars (too many by {total-64})", foreground="red")
    
    def generate_midi(self):
        """Validate and generate MIDI file"""
        # Collect section lengths
        section_lengths = {}
        total = 0
        
        try:
            for section, entry in self.entries.items():
                value = int(entry.get())
                if value < 0:
                    messagebox.showerror("Error", f"{section} must be a positive number")
                    return
                section_lengths[section] = value
                total += value
        except ValueError:
            messagebox.showerror("Error", "All fields must contain valid numbers")
            return
        
        if total != 64:
            messagebox.showerror("Error", f"Total bars must equal 64 (currently {total})")
            return
        
        # Generate MIDI
        self.status_label.config(text="Generating MIDI...")
        self.root.update()
        
        filename = create_rancid_detroit_remix(section_lengths)
        
        if filename:
            self.status_label.config(text=f"✓ Generated: {filename}")
            messagebox.showinfo("Success", f"MIDI file created:\n{filename}")
        else:
            self.status_label.config(text="✗ Generation failed")
            messagebox.showerror("Error", "Failed to create MIDI file")

def create_rancid_detroit_remix(section_lengths):
    """Generate MIDI file with custom section lengths"""
    # Track setup
    track_count = 4
    midi = MIDIFile(track_count, file_format=1)
    
    # Song parameters
    bpm = 118
    key = "Dm"
    bars = 64
    beats_per_bar = 4
    
    # Track configuration
    tracks = {
        'lead': {'track': 0, 'channel': 0, 'instrument': 4},    # Electric Piano
        'bass': {'track': 1, 'channel': 1, 'instrument': 1},    # Bright Acoustic
        'piano': {'track': 2, 'channel': 2, 'instrument': 0},   # Acoustic Grand
        'drums': {'track': 3, 'channel': 9, 'instrument': 0}    # Drum kit
    }
    
    # Setup tracks and tempo
    for name, config in tracks.items():
        midi.addTrackName(config['track'], 0, f"Rancid {name.title()}")
        midi.addTempo(config['track'], 0, bpm)
        if name != 'drums':
            midi.addProgramChange(config['track'], config['channel'], 0, config['instrument'])
    
    # Drum mapping
    drums = {'kick': 36, 'snare': 38, 'clap': 39, 'closed_hat': 42, 'open_hat': 46, 'ride': 51}
    
    # D minor chords
    dm_chords = {
        'Dm': [62, 65, 69],
        'Bb': [58, 62, 65],
        'F': [65, 69, 72],
        'C': [60, 64, 67],
        'Gm': [67, 70, 74],
        'A': [69, 73, 76]
    }
    
    # Build structure from GUI inputs
    structure = []
    current_bar = 0
    section_map = {
        'Intro': 'intro',
        'Verse 1': 'verse1',
        'Chorus 1': 'chorus1',
        'Verse 2': 'verse2',
        'Chorus 2': 'chorus2',
        'Breakdown': 'breakdown',
        'Build': 'build',
        'Peak': 'peak'
    }
    
    for section_name, bars in section_lengths.items():
        if bars > 0:  # Only add sections with length > 0
            section_key = section_map[section_name]
            structure.append((section_key, current_bar, current_bar + bars))
            current_bar += bars
    
    def add_drum_pattern(start_bar, end_bar, section):
        """Punk-inspired drum patterns"""
        drum_track = tracks['drums']['track']
        drum_channel = tracks['drums']['channel']
        
        for bar in range(start_bar, end_bar):
            beat_offset = bar * beats_per_bar
            
            if section in ['intro', 'breakdown']:
                # Minimal drums
                midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset, 0.25, 100)
                midi.addNote(drum_track, drum_channel, drums['closed_hat'], beat_offset + 0.5, 0.25, 60)
                midi.addNote(drum_track, drum_channel, drums['snare'], beat_offset + 2, 0.25, 90)
                midi.addNote(drum_track, drum_channel, drums['closed_hat'], beat_offset + 2.5, 0.25, 60)
            elif section == 'build':
                # Building intensity
                for beat in [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]:
                    velocity = int(70 + (bar - start_bar) * 5)
                    midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset + beat, 0.25, velocity)
                    if beat % 1 == 0.5:
                        midi.addNote(drum_track, drum_channel, drums['snare'], beat_offset + beat, 0.25, velocity)
            else:
                # Full punk-disco pattern
                midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset, 0.25, 110)
                midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset + 2, 0.25, 110)
                
                midi.addNote(drum_track, drum_channel, drums['snare'], beat_offset + 1, 0.25, 100)
                midi.addNote(drum_track, drum_channel, drums['snare'], beat_offset + 3, 0.25, 100)
                
                for eighth in [0.5, 1.5, 2.5, 3.5]:
                    midi.addNote(drum_track, drum_channel, drums['closed_hat'], beat_offset + eighth, 0.25, 70)
                
                if bar % 4 == 3:
                    midi.addNote(drum_track, drum_channel, drums['open_hat'], beat_offset + 3.5, 0.25, 80)
    
    def add_bass_pattern(start_bar, end_bar, section):
        """Driving bass patterns"""
        chord_progression = ['Dm', 'Bb', 'F', 'C'] if section in ['verse1', 'verse2'] else ['Dm', 'Gm', 'Bb', 'A']
        
        for bar in range(start_bar, end_bar):
            beat_offset = bar * beats_per_bar
            chord = chord_progression[(bar - start_bar) % len(chord_progression)]
            root_note = dm_chords[chord][0] - 12
            
            if section == 'intro':
                midi.addNote(tracks['bass']['track'], tracks['bass']['channel'], root_note, beat_offset, 4, 60)
            elif section == 'breakdown':
                midi.addNote(tracks['bass']['track'], tracks['bass']['channel'], root_note, beat_offset, 1, 70)
                midi.addNote(tracks['bass']['track'], tracks['bass']['channel'], root_note + 7, beat_offset + 2, 1, 70)
            elif section == 'build':
                velocity = int(60 + (bar - start_bar) * 8)
                for beat in [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]:
                    midi.addNote(tracks['bass']['track'], tracks['bass']['channel'], root_note, beat_offset + beat, 0.4, velocity)
            else:
                for eighth in [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]:
                    note = root_note if eighth % 1 == 0 else root_note + 7
                    velocity = 90 if eighth % 1 == 0 else 70
                    midi.addNote(tracks['bass']['track'], tracks['bass']['channel'], note, beat_offset + eighth, 0.4, velocity)
    
    def add_lead_pattern(start_bar, end_bar, section):
        """Synth lead patterns"""
        chord_progression = ['Dm', 'Bb', 'F', 'C'] if section in ['verse1', 'verse2'] else ['Dm', 'Gm', 'Bb', 'A']
        
        for bar in range(start_bar, end_bar):
            beat_offset = bar * beats_per_bar
            chord = chord_progression[(bar - start_bar) % len(chord_progression)]
            chord_tones = dm_chords[chord]
            
            if section == 'intro':
                for i, note in enumerate(chord_tones):
                    midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], note, beat_offset + i * 0.5, 0.4, 50)
            elif section in ['verse1', 'verse2']:
                midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], chord_tones[0], beat_offset, 0.25, 85)
                midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], chord_tones[2], beat_offset + 0.5, 0.25, 85)
                midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], chord_tones[1], beat_offset + 1.5, 0.25, 85)
                midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], chord_tones[0], beat_offset + 2, 0.25, 85)
                midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], chord_tones[2], beat_offset + 3, 0.25, 85)
            elif section in ['chorus1', 'chorus2', 'peak']:
                melody_pattern = [0, 2, 1, 2, 0, 1, 2, 0]
                for i, interval in enumerate(melody_pattern):
                    if i < len(chord_tones):
                        note = chord_tones[interval % len(chord_tones)]
                        midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], note, beat_offset + i * 0.5, 0.4, 95)
            elif section == 'build':
                arp_notes = chord_tones + [chord_tones[0] + 12]
                for i, note in enumerate(arp_notes):
                    if i < 8:
                        velocity = int(70 + (bar - start_bar) * 4 + i * 2)
                        midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], note, beat_offset + i * 0.5, 0.25, velocity)
    
    def add_piano_stabs(start_bar, end_bar, section):
        """Disco chord stabs"""
        chord_progression = ['Dm', 'Bb', 'F', 'C'] if section in ['verse1', 'verse2'] else ['Dm', 'Gm', 'Bb', 'A']
        
        for bar in range(start_bar, end_bar):
            if section in ['breakdown', 'intro']:
                continue
                
            beat_offset = bar * beats_per_bar
            chord = chord_progression[(bar - start_bar) % len(chord_progression)]
            chord_tones = dm_chords[chord]
            
            if section in ['chorus1', 'chorus2', 'peak']:
                for beat in [0.75, 1.75, 2.75, 3.75]:
                    for note in chord_tones:
                        velocity = 85 if section == 'peak' else 75
                        midi.addNote(tracks['piano']['track'], tracks['piano']['channel'], note + 12, beat_offset + beat, 0.2, velocity)
    
    # Generate arrangement
    for section_name, start_bar, end_bar in structure:
        add_bass_pattern(start_bar, end_bar, section_name)
        add_drum_pattern(start_bar, end_bar, section_name)
        add_lead_pattern(start_bar, end_bar, section_name)
        add_piano_stabs(start_bar, end_bar, section_name)
    
    # Generate filename and save
    filename = f"rancidDm{bpm}_custom.mid"
    
    try:
        with open(filename, 'wb') as midi_file:
            midi.writeFile(midi_file)
        print(f"✓ Generated: {filename}")
        print(f"✓ Key: {key}, BPM: {bpm}")
        print(f"✓ Custom structure: {bars} bars")
        return filename
    except Exception as e:
        print(f"Error creating MIDI file: {e}")
        return None

if __name__ == "__main__":
    root = tk.Tk()
    app = RancidGeneratorGUI(root)
    root.mainloop()
