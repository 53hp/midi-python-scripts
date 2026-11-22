import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from mido import MidiFile, MidiTrack, Message, MetaMessage
import os
import shutil

class MidiScaleQuantizer:
    def __init__(self, root):
        self.root = root
        self.root.title("MIDI Scale Quantizer")
        self.root.geometry("550x400")
        self.root.configure(bg='#2b2b2b')
        
        # All 12 notes
        self.all_notes = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        
        # Note to MIDI number mapping
        self.note_to_num = {note: i for i, note in enumerate(self.all_notes)}
        
        # Scale patterns (intervals from root)
        self.scale_patterns = {
            'Major Hexatonic (no 7th)': [0, 2, 4, 5, 7, 9],
            'Major Pentatonic': [0, 2, 4, 7, 9]
        }
        
        # Short prefixes for scale types
        self.scale_prefixes = {
            'Major Hexatonic (no 7th)': 'Hex',
            'Major Pentatonic': 'Pent'
        }
        
        self.create_widgets()
    
    def get_scale_notes(self, root_note, scale_type):
        """Generate scale notes based on root and pattern"""
        root_num = self.note_to_num[root_note]
        pattern = self.scale_patterns[scale_type]
        
        # Generate all octaves of the scale
        scale_midi_notes = []
        for octave in range(-1, 10):  # Cover full MIDI range
            for interval in pattern:
                midi_note = (octave * 12) + root_num + interval
                if 0 <= midi_note <= 127:
                    scale_midi_notes.append(midi_note)
        
        return sorted(scale_midi_notes)
    
    def get_filename_suffix(self, root_note, scale_type):
        """Generate short filename suffix like HexE or PentCs"""
        prefix = self.scale_prefixes[scale_type]
        root_clean = root_note.replace('#', 's')
        return f"{prefix}{root_clean}"
    
    def create_widgets(self):
        # Title
        title_label = tk.Label(self.root, 
                              text="MIDI Scale Quantizer",
                              font=('Helvetica', 20, 'bold'),
                              bg='#2b2b2b',
                              fg='#ffffff')
        title_label.pack(pady=15)
        
        # Scale selection frame
        scale_frame = tk.Frame(self.root, bg='#3d3d3d', relief=tk.RAISED, borderwidth=2)
        scale_frame.pack(padx=20, pady=10, fill=tk.X)
        
        # Scale type dropdown
        type_frame = tk.Frame(scale_frame, bg='#3d3d3d')
        type_frame.pack(pady=10, padx=15, fill=tk.X)
        
        tk.Label(type_frame,
                text="Scale Type:",
                font=('Helvetica', 11, 'bold'),
                bg='#3d3d3d',
                fg='#ffffff').pack(side=tk.LEFT, padx=(0, 10))
        
        self.scale_type_var = tk.StringVar(value='Major Hexatonic (no 7th)')
        scale_type_dropdown = ttk.Combobox(type_frame,
                                          textvariable=self.scale_type_var,
                                          values=list(self.scale_patterns.keys()),
                                          state='readonly',
                                          width=25,
                                          font=('Helvetica', 10))
        scale_type_dropdown.pack(side=tk.LEFT)
        
        # Root note dropdown
        root_frame = tk.Frame(scale_frame, bg='#3d3d3d')
        root_frame.pack(pady=10, padx=15, fill=tk.X)
        
        tk.Label(root_frame,
                text="Root Note:",
                font=('Helvetica', 11, 'bold'),
                bg='#3d3d3d',
                fg='#ffffff').pack(side=tk.LEFT, padx=(0, 10))
        
        self.root_note_var = tk.StringVar(value='E')
        root_dropdown = ttk.Combobox(root_frame,
                                    textvariable=self.root_note_var,
                                    values=self.all_notes,
                                    state='readonly',
                                    width=5,
                                    font=('Helvetica', 10))
        root_dropdown.pack(side=tk.LEFT)
        
        # Preview label
        preview_frame = tk.Frame(scale_frame, bg='#3d3d3d')
        preview_frame.pack(pady=10, padx=15)
        
        self.preview_label = tk.Label(preview_frame,
                                      text="",
                                      font=('Helvetica', 10),
                                      bg='#3d3d3d',
                                      fg='#88ff88')
        self.preview_label.pack()
        
        # Update preview when selections change
        self.scale_type_var.trace('w', self.update_preview)
        self.root_note_var.trace('w', self.update_preview)
        self.update_preview()
        
        # Folder selection
        folder_frame = tk.Frame(self.root, bg='#2b2b2b')
        folder_frame.pack(pady=15, padx=20, fill=tk.X)
        
        tk.Label(folder_frame,
                text="Select Folder with MIDI Files:",
                font=('Helvetica', 11),
                bg='#2b2b2b',
                fg='#ffffff').pack(anchor='w', pady=(0, 5))
        
        folder_select_frame = tk.Frame(folder_frame, bg='#2b2b2b')
        folder_select_frame.pack(fill=tk.X)
        
        self.folder_path = tk.StringVar()
        tk.Entry(folder_select_frame,
                textvariable=self.folder_path,
                font=('Helvetica', 10),
                width=35).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        tk.Button(folder_select_frame,
                 text="Browse",
                 command=self.browse_folder,
                 bg='#4CAF50',
                 fg='white',
                 font=('Helvetica', 10, 'bold'),
                 padx=10).pack(side=tk.LEFT)
        
        # Process button
        tk.Button(self.root,
                 text="QUANTIZE MIDI FILES",
                 command=self.process_files,
                 bg='#2196F3',
                 fg='white',
                 font=('Helvetica', 14, 'bold'),
                 padx=30,
                 pady=15).pack(pady=20)
        
        # Status label
        self.status_label = tk.Label(self.root,
                                     text="",
                                     font=('Helvetica', 9),
                                     bg='#2b2b2b',
                                     fg='#cccccc')
        self.status_label.pack()
    
    def update_preview(self, *args):
        """Update the preview of selected scale notes"""
        root = self.root_note_var.get()
        scale_type = self.scale_type_var.get()
        pattern = self.scale_patterns[scale_type]
        
        # Get note names in first octave
        notes = []
        root_num = self.note_to_num[root]
        for interval in pattern:
            note_num = (root_num + interval) % 12
            notes.append(self.all_notes[note_num])
        
        # Create suffix
        suffix = self.get_filename_suffix(root, scale_type)
        
        self.preview_label.config(text=f"Scale notes: {', '.join(notes)}  →  Filename suffix: _{suffix}")
    
    def browse_folder(self):
        folder = filedialog.askdirectory(title="Select folder with MIDI files")
        if folder:
            self.folder_path.set(folder)
    
    def quantize_note(self, note, scale_notes):
        """Find the closest note in the scale"""
        if not scale_notes:
            return note
        
        # Find closest note
        closest = min(scale_notes, key=lambda x: abs(x - note))
        return closest
    
    def process_midi_file(self, input_file, output_file, scale_notes):
        """Process a single MIDI file and quantize notes"""
        try:
            midi = MidiFile(input_file)
            new_midi = MidiFile(type=midi.type, ticks_per_beat=midi.ticks_per_beat)
            
            notes_changed = 0
            
            for track in midi.tracks:
                new_track = MidiTrack()
                new_midi.tracks.append(new_track)
                
                for msg in track:
                    if msg.type in ['note_on', 'note_off'] and msg.channel != 9:  # Skip drums
                        # Quantize the note
                        new_note = self.quantize_note(msg.note, scale_notes)
                        if new_note != msg.note:
                            notes_changed += 1
                        new_msg = msg.copy(note=new_note)
                        new_track.append(new_msg)
                    else:
                        new_track.append(msg.copy())
            
            new_midi.save(output_file)
            return notes_changed
            
        except Exception as e:
            raise Exception(f"Error processing {os.path.basename(input_file)}: {str(e)}")
    
    def process_files(self):
        folder = self.folder_path.get()
        if not folder:
            messagebox.showerror("Error", "Please select a folder")
            return
        
        root_note = self.root_note_var.get()
        scale_type = self.scale_type_var.get()
        
        # Get scale notes
        scale_notes = self.get_scale_notes(root_note, scale_type)
        
        # Create suffix
        suffix = self.get_filename_suffix(root_note, scale_type)
        
        # Get note names for display
        pattern = self.scale_patterns[scale_type]
        note_names = []
        root_num = self.note_to_num[root_note]
        for interval in pattern:
            note_num = (root_num + interval) % 12
            note_names.append(self.all_notes[note_num])
        
        # Create output folder
        output_folder = os.path.join(folder, f"Quantized_{suffix}")
        
        try:
            # Find all MIDI files recursively
            midi_files = []
            for root_dir, dirs, files in os.walk(folder):
                # Skip the output folder if it exists
                if output_folder in root_dir:
                    continue
                for file in files:
                    if file.lower().endswith(('.mid', '.midi')):
                        midi_files.append(os.path.join(root_dir, file))
            
            if not midi_files:
                messagebox.showwarning("No Files", "No MIDI files found in selected folder")
                return
            
            # Create output folder
            os.makedirs(output_folder, exist_ok=True)
            
            # Process each file
            total_notes_changed = 0
            files_processed = 0
            
            self.status_label.config(text=f"Processing {len(midi_files)} files...")
            self.root.update()
            
            for input_file in midi_files:
                # Preserve folder structure
                rel_path = os.path.relpath(input_file, folder)
                
                # Add scale suffix to filename
                base_name = os.path.splitext(os.path.basename(rel_path))[0]
                new_name = f"{base_name}_{suffix}.mid"
                
                # Create output path preserving directory structure
                output_subdir = os.path.dirname(rel_path)
                output_dir = os.path.join(output_folder, output_subdir)
                os.makedirs(output_dir, exist_ok=True)
                
                output_file = os.path.join(output_dir, new_name)
                
                # Process file
                notes_changed = self.process_midi_file(input_file, output_file, scale_notes)
                total_notes_changed += notes_changed
                files_processed += 1
            
            # Success message
            scale_name = f"{root_note} {scale_type}"
            messagebox.showinfo("Success",
                              f"Processed {files_processed} MIDI files!\n\n"
                              f"Scale: {scale_name}\n"
                              f"Notes: {', '.join(note_names)}\n"
                              f"Total notes quantized: {total_notes_changed}\n\n"
                              f"Output folder: Quantized_{suffix}")
            
            self.status_label.config(text=f"Complete! {files_processed} files processed, {total_notes_changed} notes quantized")
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            self.status_label.config(text="Error occurred")

if __name__ == "__main__":
    root = tk.Tk()
    app = MidiScaleQuantizer(root)
    root.mainloop()