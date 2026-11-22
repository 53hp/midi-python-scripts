import os
import tkinter as tk
from tkinter import filedialog, ttk, scrolledtext
import mido
from mido import MidiFile, MidiTrack, Message, MetaMessage
import threading

class BarBasedScaleMorpher:
    def __init__(self, root):
        self.root = root
        self.root.title("Bar-Based Scale Morpher")
        self.root.geometry("750x650")
        
        # Scale definitions by letter (A=7, B=6, C=5, D=4 notes)
        # Intervals from root note
        self.scale_types = {
            'A': [0, 2, 4, 5, 7, 9, 11],    # 7 notes - full major
            'B': [0, 2, 4, 5, 7, 9],        # 6 notes - hexatonic (no 7th)
            'C': [0, 2, 4, 7, 9],           # 5 notes - major pentatonic
            'D': [0, 2, 4, 7]               # 4 notes - tetratonic
        }
        
        # Pattern options
        self.patterns = ['ABAB', 'AABB', 'ABCD', 'ABCB', 'BBAA', 'BDBD', 'BBBA', 'BCBA']
        
        # Note names
        self.note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        
        self.input_folder = ""
        self.output_folder = ""
        
        self.create_widgets()
    
    def create_widgets(self):
        # Title
        title_label = tk.Label(self.root, text="Bar-Based Scale Morpher", 
                              font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Description
        desc_label = tk.Label(self.root, 
                             text="Morphs scales every N bars - Choose pattern and root note",
                             font=("Arial", 10), fg="gray")
        desc_label.pack(pady=5)
        
        # Settings frame
        settings_frame = tk.LabelFrame(self.root, text="Morph Settings", padx=20, pady=15)
        settings_frame.pack(padx=20, pady=10, fill="x")
        
        # Root Note dropdown
        root_frame = tk.Frame(settings_frame)
        root_frame.pack(pady=5)
        tk.Label(root_frame, text="Root Note:", font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
        self.root_note_var = tk.StringVar(value='E')
        root_dropdown = ttk.Combobox(root_frame, textvariable=self.root_note_var, 
                                     values=self.note_names, state='readonly', width=8)
        root_dropdown.pack(side=tk.LEFT, padx=5)
        
        # Pattern dropdown
        pattern_frame = tk.Frame(settings_frame)
        pattern_frame.pack(pady=5)
        tk.Label(pattern_frame, text="Pattern:", font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
        self.pattern_var = tk.StringVar(value='ABAB')
        pattern_dropdown = ttk.Combobox(pattern_frame, textvariable=self.pattern_var,
                                       values=self.patterns, state='readonly', width=10)
        pattern_dropdown.pack(side=tk.LEFT, padx=5)
        pattern_dropdown.bind('<<ComboboxSelected>>', self.update_pattern_info)
        
        # Bars per section
        bars_frame = tk.Frame(settings_frame)
        bars_frame.pack(pady=5)
        tk.Label(bars_frame, text="Bars per Section:", font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
        self.bars_var = tk.IntVar(value=8)
        bars_spinbox = tk.Spinbox(bars_frame, from_=2, to=32, textvariable=self.bars_var,
                                 width=5, font=("Arial", 11))
        bars_spinbox.pack(side=tk.LEFT, padx=5)
        tk.Label(bars_frame, text="(assumes 4/4 time)", font=("Arial", 9), 
                fg="gray").pack(side=tk.LEFT, padx=5)
        
        # Pattern info display
        self.pattern_info = tk.Label(settings_frame, text="", font=("Arial", 9),
                                    justify=tk.LEFT, fg="blue")
        self.pattern_info.pack(pady=10)
        self.update_pattern_info()
        
        # Folder selection frame
        folder_frame = tk.LabelFrame(self.root, text="Folders", padx=20, pady=15)
        folder_frame.pack(padx=20, pady=10, fill="x")
        
        # Input folder
        input_frame = tk.Frame(folder_frame)
        input_frame.pack(pady=5, fill="x")
        tk.Label(input_frame, text="Input Folder:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        self.input_label = tk.Label(input_frame, text="No folder selected", 
                                    fg="gray", anchor="w")
        self.input_label.pack(side=tk.LEFT, padx=5, fill="x", expand=True)
        tk.Button(input_frame, text="Browse", command=self.select_input_folder,
                 bg="#4CAF50", fg="white").pack(side=tk.RIGHT, padx=5)
        
        # Output info
        output_frame = tk.Frame(folder_frame)
        output_frame.pack(pady=5, fill="x")
        tk.Label(output_frame, text="Output Folder:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        tk.Label(output_frame, text="(Auto-created based on settings)", 
                fg="gray", font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        
        # Process button
        self.process_btn = tk.Button(self.root, text="Process MIDI Files", 
                                     command=self.process_files,
                                     bg="#2196F3", fg="white", font=("Arial", 12, "bold"),
                                     padx=20, pady=10)
        self.process_btn.pack(pady=15)
        
        # Log output
        log_frame = tk.LabelFrame(self.root, text="Processing Log", padx=10, pady=10)
        log_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, width=70,
                                                  font=("Courier", 9))
        self.log_text.pack(fill="both", expand=True)
        
        # Initial log message
        self.log("Ready to morph scales by bars!")
        self.log("Select settings and input folder. Output folder will be auto-created.")
    
    def update_pattern_info(self, event=None):
        """Update the pattern description"""
        pattern = self.pattern_var.get()
        info_text = {
            'ABAB': 'A: 7 notes (major) ↔ B: 6 notes (hex) - Alternating full/floating',
            'AABB': 'A: 7 notes (major) → A → B: 6 notes (hex) → B - Full first, hex second',
            'ABCD': 'A: 7 → B: 6 → C: 5 → D: 4 notes - Gradual thinning',
            'ABCB': 'A: 7 → B: 6 → C: 5 → B: 6 notes - Thin out, thicken back',
            'BBAA': 'B: 6 notes (hex) → B → A: 7 (major) → A - Floating first, full second',
            'BDBD': 'B: 6 notes (hex) ↔ D: 4 notes (sparse) - Hex/sparse alternating',
            'BBBA': 'B: 6 (hex) → B → B → A: 7 (major) - Mostly floating, resolves at end',
            'BCBA': 'B: 6 (hex) → C: 5 (pent) → B: 6 → A: 7 (major) - Gradual opening'
        }
        self.pattern_info.config(text=info_text.get(pattern, ''))
    
    def log(self, message):
        """Add message to log"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def select_input_folder(self):
        """Select input folder"""
        folder = filedialog.askdirectory(title="Select Input Folder with MIDI Files")
        if folder:
            self.input_folder = folder
            self.input_label.config(text=folder, fg="black")
            self.log(f"Input folder: {folder}")
    
    def get_scale_notes(self, root_note, scale_letter):
        """
        Generate all MIDI note numbers for the selected scale across all octaves
        """
        root_midi = self.note_names.index(root_note)  # 0-11
        intervals = self.scale_types[scale_letter]
        
        scale_notes = []
        for octave in range(-1, 10):  # Cover MIDI range 0-127
            for interval in intervals:
                note = root_midi + (octave * 12) + interval
                if 0 <= note <= 127:
                    scale_notes.append(note)
        
        return sorted(set(scale_notes))
    
    def note_to_name(self, midi_note):
        """Convert MIDI note number to note name"""
        octave = (midi_note // 12) - 1
        note_name = self.note_names[midi_note % 12]
        return f"{note_name}{octave}"
    
    def quantize_note(self, note, scale_notes):
        """
        Quantize a note to the nearest note in the scale
        """
        if note in scale_notes:
            return note
        
        # Find closest note in scale
        closest = min(scale_notes, key=lambda x: abs(x - note))
        return closest
    
    def process_midi_file(self, input_path, output_path, root_note, pattern, bars_per_section):
        """
        Process a single MIDI file, morphing scales by bars
        Pattern cycles throughout entire track
        """
        try:
            midi = MidiFile(input_path)
            new_midi = MidiFile(type=midi.type, ticks_per_beat=midi.ticks_per_beat)
            
            # Get number of sections in pattern
            pattern_length = len(pattern)
            
            # Calculate ticks per section
            beats_per_bar = 4  # 4/4 time
            ticks_per_bar = midi.ticks_per_beat * beats_per_bar
            ticks_per_section = ticks_per_bar * bars_per_section
            
            # Prepare scale notes for each letter in pattern
            pattern_scales = {}
            for letter in set(pattern):  # Only create scales for unique letters
                pattern_scales[letter] = self.get_scale_notes(root_note, letter)
            
            total_notes_changed = 0
            
            for track in midi.tracks:
                new_track = MidiTrack()
                new_midi.tracks.append(new_track)
                
                current_tick = 0
                
                for msg in track:
                    current_tick += msg.time
                    
                    if msg.type == 'note_on' or msg.type == 'note_off':
                        # Skip drum channel (channel 9)
                        if msg.channel == 9:
                            new_track.append(msg)
                            continue
                        
                        # Calculate which section we're in (cycles through pattern)
                        section_number = int(current_tick / ticks_per_section)
                        pattern_index = section_number % pattern_length
                        
                        # Get the letter for this position in pattern
                        current_letter = pattern[pattern_index]
                        
                        # Get appropriate scale for this letter
                        scale_notes = pattern_scales[current_letter]
                        
                        original_note = msg.note
                        quantized_note = self.quantize_note(original_note, scale_notes)
                        
                        if original_note != quantized_note:
                            total_notes_changed += 1
                        
                        new_msg = msg.copy(note=quantized_note)
                        new_track.append(new_msg)
                    else:
                        new_track.append(msg)
            
            new_midi.save(output_path)
            return total_notes_changed
            
        except Exception as e:
            raise Exception(f"Error processing {input_path}: {str(e)}")
    
    def process_files_thread(self):
        """Process all MIDI files (runs in separate thread)"""
        try:
            # Get all MIDI files
            midi_files = [f for f in os.listdir(self.input_folder) 
                         if f.lower().endswith(('.mid', '.midi'))]
            
            if not midi_files:
                self.log("No MIDI files found in input folder!")
                return
            
            # Get settings
            root_note = self.root_note_var.get()
            pattern = self.pattern_var.get()
            bars_per_section = self.bars_var.get()
            
            # Create output folder name based on settings
            output_folder_name = f"{root_note}_{pattern}_{bars_per_section}bars"
            self.output_folder = os.path.join(self.input_folder, output_folder_name)
            
            # Create output folder if it doesn't exist
            if not os.path.exists(self.output_folder):
                os.makedirs(self.output_folder)
                self.log(f"Created output folder: {output_folder_name}")
            else:
                self.log(f"Using existing folder: {output_folder_name}")
            
            self.log(f"Found {len(midi_files)} MIDI file(s)")
            self.log("")
            
            total_files_processed = 0
            total_notes_changed = 0
            
            # Show pattern info with actual notes
            self.log(f"Root Note: {root_note}")
            self.log(f"Pattern: {pattern} ({bars_per_section} bars per section)")
            self.log("")
            
            for i, letter in enumerate(pattern):
                scale_notes = self.get_scale_notes(root_note, letter)
                note_names = [self.note_to_name(n) for n in scale_notes[:12]]
                self.log(f"Section {i+1} ({letter}): {len(scale_notes[:12])} notes - {', '.join(note_names)}")
            
            self.log("")
            
            # File prefix for output files
            file_prefix = f"{root_note}_{pattern}_{bars_per_section}bars_"
            
            # Process each file
            for filename in midi_files:
                input_path = os.path.join(self.input_folder, filename)
                output_filename = file_prefix + filename
                output_path = os.path.join(self.output_folder, output_filename)
                
                try:
                    notes_changed = self.process_midi_file(
                        input_path, output_path, root_note, pattern, bars_per_section
                    )
                    total_notes_changed += notes_changed
                    total_files_processed += 1
                    self.log(f"✓ {filename} → {output_filename} - {notes_changed} notes quantized")
                    
                except Exception as e:
                    self.log(f"✗ {filename} - ERROR: {str(e)}")
            
            self.log("")
            self.log("="*60)
            self.log(f"COMPLETE! Processed {total_files_processed}/{len(midi_files)} files")
            self.log(f"Output folder: {output_folder_name}")
            self.log(f"Total notes morphed: {total_notes_changed}")
            self.log("="*60)
            
        except Exception as e:
            self.log(f"ERROR: {str(e)}")
        
        finally:
            self.process_btn.config(state='normal')
    
    def process_files(self):
        """Start processing in a separate thread"""
        if not self.input_folder:
            self.log("ERROR: Please select an input folder")
            return
        
        self.log("\n" + "="*60)
        self.log("STARTING BAR-BASED SCALE MORPHING...")
        self.log("="*60)
        
        # Disable button during processing
        self.process_btn.config(state='disabled')
        
        # Start processing in separate thread
        thread = threading.Thread(target=self.process_files_thread)
        thread.daemon = True
        thread.start()


def main():
    root = tk.Tk()
    app = BarBasedScaleMorpher(root)
    root.mainloop()


if __name__ == "__main__":
    main()
