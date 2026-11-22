import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import mido
from mido import Message, MidiFile, MidiTrack
import re
import os

# Dictionary mapping chord names to MIDI note numbers
# Starting with C3 (MIDI note 48) as base
CHORD_MAP = {
    # Major chords
    "C": [48, 52, 55, 60],     # C, E, G, C
    "C#": [49, 53, 56, 61],    # C#, F, G#, C#
    "Db": [49, 53, 56, 61],    # Same as C#
    "D": [50, 54, 57, 62],     # D, F#, A, D
    "D#": [51, 55, 58, 63],    # D#, G, A#, D#
    "Eb": [51, 55, 58, 63],    # Same as D#
    "E": [52, 56, 59, 64],     # E, G#, B, E
    "F": [53, 57, 60, 65],     # F, A, C, F
    "F#": [54, 58, 61, 66],    # F#, A#, C#, F#
    "Gb": [54, 58, 61, 66],    # Same as F#
    "G": [55, 59, 62, 67],     # G, B, D, G
    "G#": [56, 60, 63, 68],    # G#, C, D#, G#
    "Ab": [56, 60, 63, 68],    # Same as G#
    "A": [57, 61, 64, 69],     # A, C#, E, A
    "A#": [58, 62, 65, 70],    # A#, D, F, A#
    "Bb": [58, 62, 65, 70],    # Same as A#
    "B": [59, 63, 66, 71],     # B, D#, F#, B
    
    # Minor chords (m)
    "Cm": [48, 51, 55, 60],    # C, Eb, G, C
    "C#m": [49, 52, 56, 61],   # C#, E, G#, C#
    "Dbm": [49, 52, 56, 61],   # Same as C#m
    "Dm": [50, 53, 57, 62],    # D, F, A, D
    "D#m": [51, 54, 58, 63],   # D#, F#, A#, D#
    "Ebm": [51, 54, 58, 63],   # Same as D#m
    "Em": [52, 55, 59, 64],    # E, G, B, E
    "Fm": [53, 56, 60, 65],    # F, Ab, C, F
    "F#m": [54, 57, 61, 66],   # F#, A, C#, F#
    "Gbm": [54, 57, 61, 66],   # Same as F#m
    "Gm": [55, 58, 62, 67],    # G, Bb, D, G
    "G#m": [56, 59, 63, 68],   # G#, B, D#, G#
    "Abm": [56, 59, 63, 68],   # Same as G#m
    "Am": [57, 60, 64, 69],    # A, C, E, A
    "A#m": [58, 61, 65, 70],   # A#, C#, F, A#
    "Bbm": [58, 61, 65, 70],   # Same as A#m
    "Bm": [59, 62, 66, 71],    # B, D, F#, B
    
    # Seventh chords (7)
    "C7": [48, 52, 55, 58],    # C, E, G, Bb
    "C#7": [49, 53, 56, 59],   # C#, F, G#, B
    "D7": [50, 54, 57, 60],    # D, F#, A, C
    "D#7": [51, 55, 58, 61],   # D#, G, A#, C#
    "E7": [52, 56, 59, 62],    # E, G#, B, D
    "F7": [53, 57, 60, 63],    # F, A, C, Eb
    "F#7": [54, 58, 61, 64],   # F#, A#, C#, E
    "G7": [55, 59, 62, 65],    # G, B, D, F
    "G#7": [56, 60, 63, 66],   # G#, C, D#, F#
    "A7": [57, 61, 64, 67],    # A, C#, E, G
    "A#7": [58, 62, 65, 68],   # A#, D, F, G#
    "B7": [59, 63, 66, 69],    # B, D#, F#, A
    
    # Minor seventh chords (m7)
    "Cm7": [48, 51, 55, 58],   # C, Eb, G, Bb
    "C#m7": [49, 52, 56, 59],  # C#, E, G#, B
    "Dm7": [50, 53, 57, 60],   # D, F, A, C
    "D#m7": [51, 54, 58, 61],  # D#, F#, A#, C#
    "Em7": [52, 55, 59, 62],   # E, G, B, D
    "Fm7": [53, 56, 60, 63],   # F, Ab, C, Eb
    "F#m7": [54, 57, 61, 64],  # F#, A, C#, E
    "Gm7": [55, 58, 62, 65],   # G, Bb, D, F
    "G#m7": [56, 59, 63, 66],  # G#, B, D#, F#
    "Am7": [57, 60, 64, 67],   # A, C, E, G
    "A#m7": [58, 61, 65, 68],  # A#, C#, F, G#
    "Bm7": [59, 62, 66, 69],   # B, D, F#, A
    
    # Major seventh chords (maj7)
    "Cmaj7": [48, 52, 55, 59], # C, E, G, B
    "C#maj7": [49, 53, 56, 60], # C#, F, G#, C
    "Dmaj7": [50, 54, 57, 61], # D, F#, A, C#
    "D#maj7": [51, 55, 58, 62], # D#, G, A#, D
    "Emaj7": [52, 56, 59, 63], # E, G#, B, D#
    "Fmaj7": [53, 57, 60, 64], # F, A, C, E
    "F#maj7": [54, 58, 61, 65], # F#, A#, C#, F
    "Gmaj7": [55, 59, 62, 66], # G, B, D, F#
    "G#maj7": [56, 60, 63, 67], # G#, C, D#, G
    "Amaj7": [57, 61, 64, 68], # A, C#, E, G#
    "A#maj7": [58, 62, 65, 69], # A#, D, F, A
    "Bmaj7": [59, 63, 66, 70], # B, D#, F#, A#
    
    # Sus4 chords
    "Csus4": [48, 53, 55, 60], # C, F, G, C
    "C#sus4": [49, 54, 56, 61], # C#, F#, G#, C#
    "Dsus4": [50, 55, 57, 62], # D, G, A, D
    "D#sus4": [51, 56, 58, 63], # D#, G#, A#, D#
    "Esus4": [52, 57, 59, 64], # E, A, B, E
    "Fsus4": [53, 58, 60, 65], # F, Bb, C, F
    "F#sus4": [54, 59, 61, 66], # F#, B, C#, F#
    "Gsus4": [55, 60, 62, 67], # G, C, D, G
    "G#sus4": [56, 61, 63, 68], # G#, C#, D#, G#
    "Asus4": [57, 62, 64, 69], # A, D, E, A
    "A#sus4": [58, 63, 65, 70], # A#, D#, F, A#
    "Bsus4": [59, 64, 66, 71], # B, E, F#, B
    
    # Diminished chords (dim)
    "Cdim": [48, 51, 54, 60],  # C, Eb, Gb, C
    "C#dim": [49, 52, 55, 61], # C#, E, G, C#
    "Ddim": [50, 53, 56, 62],  # D, F, Ab, D
    "D#dim": [51, 54, 57, 63], # D#, F#, A, D#
    "Edim": [52, 55, 58, 64],  # E, G, Bb, E
    "Fdim": [53, 56, 59, 65],  # F, Ab, B, F
    "F#dim": [54, 57, 60, 66], # F#, A, C, F#
    "Gdim": [55, 58, 61, 67],  # G, Bb, Db, G
    "G#dim": [56, 59, 62, 68], # G#, B, D, G#
    "Adim": [57, 60, 63, 69],  # A, C, Eb, A
    "A#dim": [58, 61, 64, 70], # A#, C#, E, A#
    "Bdim": [59, 62, 65, 71],  # B, D, F, B
    
    # Augmented chords (aug)
    "Caug": [48, 52, 56, 60],  # C, E, G#, C
    "C#aug": [49, 53, 57, 61], # C#, F, A, C#
    "Daug": [50, 54, 58, 62],  # D, F#, A#, D
    "D#aug": [51, 55, 59, 63], # D#, G, B, D#
    "Eaug": [52, 56, 60, 64],  # E, G#, C, E
    "Faug": [53, 57, 61, 65],  # F, A, C#, F
    "F#aug": [54, 58, 62, 66], # F#, A#, D, F#
    "Gaug": [55, 59, 63, 67],  # G, B, D#, G
    "G#aug": [56, 60, 64, 68], # G#, C, E, G#
    "Aaug": [57, 61, 65, 69],  # A, C#, F, A
    "A#aug": [58, 62, 66, 70], # A#, D, F#, A#
    "Baug": [59, 63, 67, 71],  # B, D#, G, B
    
    # Default chord for any unrecognized chord
    "N": [0, 0, 0, 0]          # Silent/No chord
}

def parse_chord(chord_name):
    """Parse chord name and return corresponding MIDI notes"""
    # Clean up chord name
    clean_chord = chord_name.strip()
    
    # Handle special case for no chord
    if clean_chord == "N" or clean_chord == "":
        return CHORD_MAP["N"]
    
    # Try to match the chord directly
    if clean_chord in CHORD_MAP:
        return CHORD_MAP[clean_chord]
    
    # For complex chords not in our map, try to find the closest match
    # Extract the root note
    match = re.match(r'([A-G][b#]?)(.*)', clean_chord)
    if match:
        root, quality = match.groups()
        # Try with just the root as major chord
        if root in CHORD_MAP:
            print(f"Using {root} for complex chord {clean_chord}")
            return CHORD_MAP[root]
        # Try common substitutions
        if root+"m" in CHORD_MAP:  # Try minor
            print(f"Using {root}m for complex chord {clean_chord}")
            return CHORD_MAP[root+"m"]
    
    # If all fails, return C major as fallback
    print(f"Unrecognized chord: {clean_chord}, using C major as fallback")
    return CHORD_MAP["C"]

def create_midi_from_csv(csv_file, quantize=True, bpm=120):
    """Convert CSV chord data to MIDI file with option to quantize to quarter notes"""
    try:
        # Try to get the title from the file first
        try:
            # Read the first line of the CSV to get the title
            with open(csv_file, 'r', encoding='utf-8') as f:
                first_line = f.readline().strip()
                # Use the first 8 characters of the first line as the title
                title = first_line[:8]
                # Clean up the title for use in a filename
                title = re.sub(r'[\\/*?:"<>|,]', "", title)
                # If empty after cleanup, use default name
                if not title.strip():
                    title = "csv_song"
        except:
            title = "csv_song"
            
        # Get current time in format HHMM
        from datetime import datetime
        current_time = datetime.now().strftime("%H%M")
        
        # Create final filename
        output_file = os.path.join(os.path.expanduser("~/Desktop"), f"{title}_{current_time}.mid")
        
        # Now read the CSV file for processing
        df = pd.read_csv(csv_file)
        
        # Validate required columns
        required_columns = ['chord', 'start', 'end']
        for col in required_columns:
            if col not in df.columns:
                raise ValueError(f"Missing required column: {col}")
                
        # Create a new MIDI file with one track
        midi_file = MidiFile()
        track = MidiTrack()
        midi_file.tracks.append(track)
        
        # Set tempo (default 120 BPM)
        track.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))
        
        # Set instrument to piano (program change 0)
        track.append(Message('program_change', program=0, time=0))
        
        # Convert seconds to ticks (assuming 480 ticks per beat)
        # At 120 BPM, 1 beat = 0.5 seconds, 1 quarter note = 1 beat
        # So 1 second = 2 beats = 2 * 480 = 960 ticks
        ticks_per_second = 960 * (bpm / 120)
        
        # Calculate quarter note duration in seconds
        quarter_note_seconds = 60 / bpm  # seconds per beat
        
        # Process each chord
        last_chord_end = 0  # Track when to turn off previous notes
        active_notes = set()  # Keep track of currently playing notes
        
        for i, row in df.iterrows():
            chord_name = row['chord']
            start_time = float(row['start'])
            
            # Get end time, either from current row or from next chord's start time
            if i < len(df) - 1:
                end_time = float(df.iloc[i+1]['start'])
            else:
                end_time = float(row['end'])
            
            # Quantize to nearest quarter note if enabled
            if quantize:
                # Quantize start time to nearest quarter note
                start_time_quarters = round(start_time / quarter_note_seconds)
                start_time = start_time_quarters * quarter_note_seconds
                
                # Quantize end time to nearest quarter note
                end_time_quarters = round(end_time / quarter_note_seconds)
                end_time = end_time_quarters * quarter_note_seconds
                
                # Ensure at least one quarter note duration
                if end_time <= start_time:
                    end_time = start_time + quarter_note_seconds
            
            # Calculate time since last chord in ticks
            if i == 0:
                time_since_last = 0  # First chord starts at time 0
            else:
                time_since_last = int((start_time - last_chord_end) * ticks_per_second)
                
            # Calculate duration in ticks (for future reference)
            duration_ticks = int((end_time - start_time) * ticks_per_second)
            
            # Turn off all active notes at the start time of this chord
            if active_notes:
                for note in sorted(active_notes):
                    # First note off gets the time delta, others are simultaneous (time=0)
                    if note == min(active_notes):
                        track.append(Message('note_off', note=note, velocity=64, time=time_since_last))
                    else:
                        track.append(Message('note_off', note=note, velocity=64, time=0))
                active_notes.clear()
            
            # Get MIDI notes for the chord
            chord_notes = parse_chord(chord_name)
            
            # Add note on events for the chord (time=0 for all notes except the first)
            for j, note in enumerate(chord_notes):
                if note > 0:  # Skip silent notes
                    if j == 0 and (i == 0 or time_since_last == 0):
                        # First note of first chord or simultaneous chord change
                        track.append(Message('note_on', note=note, velocity=100, time=0))
                    elif j == 0:
                        # First note of subsequent chords gets timing
                        track.append(Message('note_on', note=note, velocity=100, time=time_since_last))
                    else:
                        # Subsequent notes start at the same time
                        track.append(Message('note_on', note=note, velocity=100, time=0))
                    active_notes.add(note)
            
            # Update the last chord end time for the next iteration
            last_chord_end = start_time
        
        # Turn off any remaining active notes at the end
        if active_notes:
            for note in sorted(active_notes):
                if note == min(active_notes):
                    # Add a little extra time for the last chord
                    extra_ticks = int(quarter_note_seconds * ticks_per_second)
                    track.append(Message('note_off', note=note, velocity=64, time=extra_ticks))
                else:
                    track.append(Message('note_off', note=note, velocity=64, time=0))
        
        # Output file has already been set
        
        # Save MIDI file
        midi_file.save(output_file)
        return output_file
    
    except Exception as e:
        raise Exception(f"Error creating MIDI file: {str(e)}")

class ChordToMidiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Chord CSV to MIDI Converter")
        self.root.geometry("500x400")
        
        # Set a dark theme
        root.configure(bg="#333333")
        
        # Create main frame
        main_frame = tk.Frame(root, padx=20, pady=20, bg="#333333")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title label
        title_label = tk.Label(main_frame, text="Chord CSV to MIDI Converter", 
                              font=("Arial", 16, "bold"), bg="#333333", fg="white")
        title_label.pack(pady=(0, 20))
        
        # Instructions
        instructions = tk.Label(main_frame, 
                               text="Select a CSV file with chord data (columns: chord, start, end)",
                               bg="#333333", fg="white")
        instructions.pack(pady=(0, 10))
        
        # Create a more visible file selection section with clearly defined buttons
        # Label for file selection
        file_label = tk.Label(main_frame, text="CSV File:", bg="#333333", fg="white", font=("Arial", 10, "bold"))
        file_label.pack(anchor="w", pady=(10, 5))
        
        # File selection frame with button and text entry clearly separated
        file_frame = tk.Frame(main_frame, bg="#333333")
        file_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Large, prominent Browse button
        browse_button = tk.Button(
            file_frame, 
            text="Browse for CSV File", 
            command=self.browse_file,
            width=20, 
            height=2, 
            bg="#007BFF", 
            fg="white",
            font=("Arial", 10, "bold")
        )
        browse_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # File path entry
        self.file_path_var = tk.StringVar()
        file_path_entry = tk.Entry(file_frame, textvariable=self.file_path_var, width=40)
        file_path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Output info label - updated for 1 bar per chord
        output_info = tk.Label(main_frame, 
                             text="MIDI files will be saved to Desktop with each chord lasting one bar", 
                             bg="#333333", fg="#AAAAAA", font=("Arial", 9))
        output_info.pack(fill=tk.X, pady=5)
        
        # Create a completely new options frame with just one BPM control
        options_frame = tk.Frame(main_frame, bg="#333333")
        options_frame.pack(fill=tk.X, pady=10)
        
        # Left-aligned container for BPM input
        bpm_container = tk.Frame(options_frame, bg="#333333")
        bpm_container.pack(side=tk.LEFT, anchor="w", padx=(0, 20))
        
        # BPM label and entry field
        bpm_label = tk.Label(bpm_container, text="BPM:", bg="#333333", fg="white",
                           font=("Arial", 10, "bold"))
        bpm_label.pack(side=tk.LEFT, padx=(0, 5))
        
        self.bpm_var = tk.StringVar(value="120")
        bpm_entry = tk.Entry(bpm_container, textvariable=self.bpm_var, width=5,
                            font=("Arial", 10))
        bpm_entry.pack(side=tk.LEFT)
        
        # Separate container for chord info
        info_container = tk.Frame(options_frame, bg="#333333")
        info_container.pack(side=tk.LEFT, anchor="w")
        
        # Info about one bar per chord
        chord_info = tk.Label(info_container, text="Each chord will be one bar long", 
                            bg="#333333", fg="white", font=("Arial", 10))
        chord_info.pack(side=tk.LEFT)
        
        self.bpm_var = tk.StringVar(value="120")
        bpm_entry = tk.Entry(options_frame, textvariable=self.bpm_var, width=5)
        bpm_entry.pack(side=tk.LEFT)
        
        # Convert button
        convert_button = tk.Button(main_frame, text="Convert to MIDI", command=self.convert, 
                                  font=("Arial", 12, "bold"), bg="#4CAF50", fg="white", 
                                  padx=30, pady=15)
        convert_button.pack(pady=25)
        
        # Status message
        self.status_var = tk.StringVar()
        status_label = tk.Label(main_frame, textvariable=self.status_var, 
                               fg="#4FC3F7", bg="#333333")
        status_label.pack(pady=10)
    
    def browse_file(self):
        file_path = filedialog.askopenfilename(
            title="Select CSV File",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if file_path:
            self.file_path_var.set(file_path)
            # Auto-suggest output name
            base_name = os.path.splitext(os.path.basename(file_path))[0]
            suggested_output = f"{base_name}_chords.mid"
            self.output_path_var.set(suggested_output)
    
    # Remove the browse_output method as we're auto-generating filenames
    
    def convert(self):
        # Get input CSV file
        csv_file = self.file_path_var.get()
        if not csv_file:
            messagebox.showerror("Error", "Please select a CSV file.")
            return
        
        try:
            # Get BPM value
            bpm = int(self.bpm_var.get())
            if bpm < 30 or bpm > 300:
                messagebox.showwarning("Warning", "BPM should be between 30 and 300. Using 120 BPM instead.")
                bpm = 120
        except ValueError:
            messagebox.showwarning("Warning", "Invalid BPM value. Using 120 BPM instead.")
            bpm = 120
        
        try:
            # Create MIDI file from CSV with each chord being 1 bar long
            result_file = create_midi_from_csv(csv_file, bpm=bpm)
            
            # Show success message
            message = f"Success! MIDI file created:\n{result_file}\n"
            message += f"Each chord is one bar long\n"
            message += f"Tempo: {bpm} BPM"
            
            self.status_var.set(f"Success! MIDI file created: {os.path.basename(result_file)}")
            messagebox.showinfo("Success", message)
        
        except Exception as e:
            # Show error message with full details
            error_message = f"Error: {str(e)}"
            self.status_var.set(error_message)
            messagebox.showerror("Error", error_message)
            
            # Print the full error for debugging
            import traceback
            traceback.print_exc()

# Run the application
if __name__ == "__main__":
    root = tk.Tk()
    app = ChordToMidiApp(root)
    root.mainloop()