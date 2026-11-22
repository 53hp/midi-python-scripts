#!/usr/bin/env python3
"""
MIDI Note Quantizer
- Select a folder of MIDI files
- Choose 3 notes to create your scale
- Quantizes all notes (except drums on channel 9) to the closest selected note
- Works across all octaves
- Saves to a separate output folder
"""

import os
import tkinter as tk
from tkinter import filedialog, scrolledtext, ttk
from pathlib import Path
import mido

class MIDINoteQuantizerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("MIDI Note Quantizer")
        self.root.geometry("700x650")
        self.root.configure(bg='#2b2b2b')
        
        # Note names for dropdowns
        self.note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        
        # Main container
        main_frame = tk.Frame(root, bg='#2b2b2b')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title = tk.Label(main_frame, 
                        text="MIDI Note Quantizer",
                        font=('Helvetica', 24, 'bold'),
                        bg='#2b2b2b',
                        fg='#ffffff')
        title.pack(pady=(0, 10))
        
        subtitle = tk.Label(main_frame,
                           text="Lock notes to your chosen scale",
                           font=('Helvetica', 12),
                           bg='#2b2b2b',
                           fg='#cccccc')
        subtitle.pack(pady=(0, 20))
        
        # Scale selection frame
        scale_frame = tk.Frame(main_frame, 
                              bg='#3d3d3d',
                              relief=tk.SUNKEN,
                              borderwidth=3)
        scale_frame.pack(fill=tk.X, pady=(0, 20))
        
        scale_label = tk.Label(scale_frame,
                              text="Select 3 Notes for Your Scale:",
                              font=('Helvetica', 12, 'bold'),
                              bg='#3d3d3d',
                              fg='#ffffff',
                              pady=10)
        scale_label.pack()
        
        # Preset buttons frame
        preset_frame = tk.Frame(scale_frame, bg='#3d3d3d')
        preset_frame.pack(pady=(5, 10))
        
        preset_label = tk.Label(preset_frame,
                               text="Quick Presets:",
                               font=('Helvetica', 10),
                               bg='#3d3d3d',
                               fg='#cccccc')
        preset_label.grid(row=0, column=0, columnspan=11, padx=(10, 10), sticky='w')
        
        # Major triads (2 rows of 5)
        major_label = tk.Label(preset_frame,
                              text="Major:",
                              font=('Helvetica', 9, 'bold'),
                              bg='#3d3d3d',
                              fg='#ffffff')
        major_label.grid(row=1, column=0, padx=(10, 5), sticky='e')
        
        major_presets = [
            ("C", ['C', 'E', 'G']),
            ("D", ['D', 'F#', 'A']),
            ("E", ['E', 'G#', 'B']),
            ("F", ['F', 'A', 'C']),
            ("G", ['G', 'B', 'D']),
            ("A", ['A', 'C#', 'E']),
            ("F#", ['F#', 'A#', 'C#']),
            ("D#", ['D#', 'G', 'A#']),
            ("G#", ['G#', 'C', 'D#']),
            ("A#", ['A#', 'D', 'F'])
        ]
        
        # First row of major (5 buttons)
        for i in range(5):
            name, notes = major_presets[i]
            btn = tk.Button(preset_frame,
                          text=name,
                          command=lambda n=notes: self.set_notes(n),
                          font=('Helvetica', 9),
                          bg='#5a9fd4',
                          fg='black',
                          activebackground='#4a8fc4',
                          activeforeground='black',
                          relief=tk.FLAT,
                          padx=8,
                          pady=2,
                          cursor='hand2',
                          width=4)
            btn.grid(row=1, column=i+1, padx=2)
        
        # Second row of major (5 buttons)
        for i in range(5, 10):
            name, notes = major_presets[i]
            btn = tk.Button(preset_frame,
                          text=name,
                          command=lambda n=notes: self.set_notes(n),
                          font=('Helvetica', 9),
                          bg='#5a9fd4',
                          fg='black',
                          activebackground='#4a8fc4',
                          activeforeground='black',
                          relief=tk.FLAT,
                          padx=8,
                          pady=2,
                          cursor='hand2',
                          width=4)
            btn.grid(row=2, column=i-4, padx=2, pady=(2, 0))
        
        # Minor triads (2 rows of 5)
        minor_label = tk.Label(preset_frame,
                              text="Minor:",
                              font=('Helvetica', 9, 'bold'),
                              bg='#3d3d3d',
                              fg='#ffffff')
        minor_label.grid(row=3, column=0, padx=(10, 5), sticky='e', pady=(8, 0))
        
        minor_presets = [
            ("Am", ['A', 'C', 'E']),
            ("Dm", ['D', 'F', 'A']),
            ("Em", ['E', 'G', 'B']),
            ("Cm", ['C', 'D#', 'G']),
            ("Gm", ['G', 'A#', 'D']),
            ("F#m", ['F#', 'A', 'C#']),
            ("C#m", ['C#', 'E', 'G#']),
            ("Bm", ['B', 'D', 'F#']),
            ("G#m", ['G#', 'B', 'D#']),
            ("D#m", ['D#', 'F#', 'A#'])
        ]
        
        # First row of minor (5 buttons)
        for i in range(5):
            name, notes = minor_presets[i]
            btn = tk.Button(preset_frame,
                          text=name,
                          command=lambda n=notes: self.set_notes(n),
                          font=('Helvetica', 9),
                          bg='#8b6bb7',
                          fg='black',
                          activebackground='#7b5ba7',
                          activeforeground='black',
                          relief=tk.FLAT,
                          padx=8,
                          pady=2,
                          cursor='hand2',
                          width=4)
            btn.grid(row=3, column=i+1, padx=2, pady=(8, 0))
        
        # Second row of minor (5 buttons)
        for i in range(5, 10):
            name, notes = minor_presets[i]
            btn = tk.Button(preset_frame,
                          text=name,
                          command=lambda n=notes: self.set_notes(n),
                          font=('Helvetica', 9),
                          bg='#8b6bb7',
                          fg='black',
                          activebackground='#7b5ba7',
                          activeforeground='black',
                          relief=tk.FLAT,
                          padx=8,
                          pady=2,
                          cursor='hand2',
                          width=4)
            btn.grid(row=4, column=i-4, padx=2, pady=(2, 0))
        
        # Dropdown container
        dropdown_frame = tk.Frame(scale_frame, bg='#3d3d3d')
        dropdown_frame.pack(pady=(0, 15))
        
        # Create 3 dropdowns
        self.note_vars = []
        self.dropdowns = []
        
        for i in range(3):
            # Label
            label = tk.Label(dropdown_frame,
                           text=f"Note {i+1}:",
                           font=('Helvetica', 11),
                           bg='#3d3d3d',
                           fg='#ffffff')
            label.grid(row=0, column=i*2, padx=(10, 5), pady=5)
            
            # Dropdown
            var = tk.StringVar(value=self.note_names[i * 4 % 12])  # Default: C, E, G#
            dropdown = ttk.Combobox(dropdown_frame,
                                   textvariable=var,
                                   values=self.note_names,
                                   state='readonly',
                                   width=5,
                                   font=('Helvetica', 11))
            dropdown.grid(row=0, column=i*2+1, padx=(0, 10), pady=5)
            
            self.note_vars.append(var)
            self.dropdowns.append(dropdown)
        
        # Buttons frame
        button_frame = tk.Frame(main_frame, bg='#2b2b2b')
        button_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Select folder button
        self.folder_btn = tk.Button(button_frame,
                                    text="📂 Select Folder",
                                    command=self.select_folder,
                                    font=('Helvetica', 12, 'bold'),
                                    bg='#4a90e2',
                                    fg='black',
                                    activebackground='#357abd',
                                    activeforeground='black',
                                    relief=tk.FLAT,
                                    padx=20,
                                    pady=10,
                                    cursor='hand2')
        self.folder_btn.pack(side=tk.LEFT, padx=5)
        
        # Clear button
        self.clear_btn = tk.Button(button_frame,
                                   text="🗑️ Clear",
                                   command=self.clear_output,
                                   font=('Helvetica', 12, 'bold'),
                                   bg='#666666',
                                   fg='black',
                                   activebackground='#555555',
                                   activeforeground='black',
                                   relief=tk.FLAT,
                                   padx=20,
                                   pady=10,
                                   cursor='hand2')
        self.clear_btn.pack(side=tk.RIGHT, padx=5)
        
        # Output text area
        output_label = tk.Label(main_frame,
                               text="Output:",
                               font=('Helvetica', 10, 'bold'),
                               bg='#2b2b2b',
                               fg='#ffffff',
                               anchor='w')
        output_label.pack(fill=tk.X, pady=(0, 5))
        
        self.output_text = scrolledtext.ScrolledText(main_frame,
                                                     height=15,
                                                     font=('Courier', 10),
                                                     bg='#1e1e1e',
                                                     fg='#00ff00',
                                                     insertbackground='white',
                                                     relief=tk.FLAT,
                                                     borderwidth=2)
        self.output_text.pack(fill=tk.BOTH, expand=True)
        
        self.log("Ready! Select your scale notes and choose a folder to process.")
    
    def log(self, message):
        """Add message to output text area"""
        self.output_text.insert(tk.END, message + "\n")
        self.output_text.see(tk.END)
        self.root.update()
    
    def set_notes(self, notes):
        """Set the dropdown values from a preset"""
        for i, note in enumerate(notes):
            self.note_vars[i].set(note)
    
    def clear_output(self):
        """Clear the output text area"""
        self.output_text.delete(1.0, tk.END)
        self.log("Ready! Select your scale notes and choose a folder to process.")
    
    def select_folder(self):
        """Open folder selection dialog"""
        folder = filedialog.askdirectory(title="Select Folder Containing MIDI Files")
        if folder:
            self.process_folder(folder)
    
    def get_selected_notes(self):
        """Get the selected note values from dropdowns as MIDI note numbers (0-11)"""
        selected_notes = []
        for var in self.note_vars:
            note_name = var.get()
            note_num = self.note_names.index(note_name)
            selected_notes.append(note_num)
        return selected_notes
    
    def find_closest_note(self, original_note, allowed_notes):
        """
        Find the closest allowed note to the original note.
        original_note: MIDI note number (0-127)
        allowed_notes: list of note values within octave (0-11)
        Returns: closest MIDI note number
        """
        # Get the note within the octave (0-11)
        note_in_octave = original_note % 12
        octave = original_note // 12
        
        # If the note is already in the allowed list, return it
        if note_in_octave in allowed_notes:
            return original_note
        
        # Find closest allowed note
        min_distance = 12
        closest_note = allowed_notes[0]
        
        for allowed in allowed_notes:
            # Calculate distance (accounting for wraparound)
            distance = min(abs(note_in_octave - allowed), 
                         12 - abs(note_in_octave - allowed))
            
            if distance < min_distance:
                min_distance = distance
                closest_note = allowed
            elif distance == min_distance:
                # If equidistant, choose the higher note
                if allowed > closest_note:
                    closest_note = allowed
        
        # Reconstruct the full MIDI note number
        # Handle wraparound for notes near octave boundaries
        new_note = octave * 12 + closest_note
        
        # Check if we need to adjust octave
        if abs(new_note - original_note) > 6:
            # We wrapped around, adjust octave
            if new_note < original_note:
                new_note += 12
            else:
                new_note -= 12
        
        return new_note
    
    def quantize_midi_file(self, midi_file, allowed_notes, output_folder):
        """Quantize a single MIDI file to the allowed notes"""
        try:
            mid = mido.MidiFile(midi_file)
            
            total_changed = 0
            
            # Process each track
            for track in mid.tracks:
                for msg in track:
                    # Only process note messages on non-drum channels
                    if msg.type in ('note_on', 'note_off') and hasattr(msg, 'channel'):
                        if msg.channel != 9:  # Skip drum channel
                            original_note = msg.note
                            new_note = self.find_closest_note(original_note, allowed_notes)
                            
                            if new_note != original_note:
                                msg.note = new_note
                                total_changed += 1
            
            # Save to output folder
            output_file = output_folder / midi_file.name
            mid.save(output_file)
            
            return total_changed
            
        except Exception as e:
            raise Exception(f"Error processing {midi_file.name}: {e}")
    
    def process_folder(self, folder_path):
        """Process all MIDI files in a folder"""
        self.log("\n" + "="*60)
        self.log(f"Processing folder: {folder_path}")
        
        # Get selected notes
        selected_notes = self.get_selected_notes()
        note_names_display = [self.note_names[n] for n in selected_notes]
        self.log(f"Scale notes: {', '.join(note_names_display)}")
        
        path = Path(folder_path)
        midi_files = list(path.glob("*.mid")) + list(path.glob("*.midi"))
        
        if not midi_files:
            self.log("❌ No MIDI files found in folder!")
            return
        
        self.log(f"Found {len(midi_files)} MIDI file(s)")
        
        # Create output folder with scale notes in name
        folder_name = f"Quantized_{'-'.join(note_names_display)}"
        output_folder = path / folder_name
        output_folder.mkdir(exist_ok=True)
        self.log(f"Output folder: {output_folder}\n")
        
        # Process files
        total_files = 0
        total_notes_changed = 0
        skipped = 0
        
        for midi_file in midi_files:
            try:
                changed = self.quantize_midi_file(midi_file, selected_notes, output_folder)
                total_files += 1
                total_notes_changed += changed
                
                if changed > 0:
                    self.log(f"✓ {midi_file.name}: {changed} notes quantized")
                else:
                    self.log(f"○ {midi_file.name}: No changes needed")
                    
            except Exception as e:
                self.log(f"✗ {midi_file.name}: {e}")
                skipped += 1
        
        # Summary
        self.log("\n" + "="*60)
        self.log("SUMMARY:")
        self.log(f"  Total files processed: {total_files}")
        self.log(f"  Total notes quantized: {total_notes_changed}")
        self.log(f"  Files skipped: {skipped}")
        self.log(f"  Output folder: {output_folder}")
        self.log("="*60)
        self.log("✅ Done!\n")

def main():
    root = tk.Tk()
    app = MIDINoteQuantizerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
