#!/usr/bin/env python3
"""
MIDI BPM Sorter
- Recursively scans all subfolders for MIDI files
- Detects tempo (BPM) from each file
- Sorts into 5 BPM range folders (90-95, 95-100, 100-105, etc.)
- Flattens folder structure (removes artist subfolders)
"""

import os
import tkinter as tk
from tkinter import filedialog, scrolledtext
from pathlib import Path
import mido

class MIDIBPMSorter:
    def __init__(self, root):
        self.root = root
        self.root.title("MIDI BPM Sorter")
        self.root.geometry("700x600")
        self.root.configure(bg='#2b2b2b')
        
        # BPM range settings
        self.bpm_window = 5  # 5 BPM windows
        
        # Main container
        main_frame = tk.Frame(root, bg='#2b2b2b')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title = tk.Label(main_frame, 
                        text="MIDI BPM Sorter",
                        font=('Helvetica', 18, 'bold'),
                        bg='#2b2b2b',
                        fg='#ffffff')
        title.pack(pady=(0, 10))
        
        subtitle = tk.Label(main_frame,
                           text="Sort MIDI files into 5 BPM range folders",
                           font=('Helvetica', 12),
                           bg='#2b2b2b',
                           fg='#cccccc')
        subtitle.pack(pady=(0, 20))
        
        # Info box
        info_frame = tk.Frame(main_frame, 
                             bg='#3d3d3d',
                             relief=tk.SUNKEN,
                             borderwidth=3)
        info_frame.pack(fill=tk.X, pady=(0, 20))
        
        info_label = tk.Label(info_frame,
                             text="📁 Select folder with MIDI files\n\n"
                                  "Files will be sorted into folders like:\n"
                                  "90-95, 95-100, 100-105, 105-110, etc.\n\n"
                                  "Artist subfolders will be flattened",
                             font=('Helvetica', 10),
                             bg='#3d3d3d',
                             fg='#ffffff',
                             pady=15,
                             justify=tk.CENTER)
        info_label.pack(fill=tk.X)
        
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
                                                     font=('Courier', 9),
                                                     bg='#1e1e1e',
                                                     fg='#00ff00',
                                                     insertbackground='white',
                                                     relief=tk.FLAT,
                                                     borderwidth=2)
        self.output_text.pack(fill=tk.BOTH, expand=True)
        
        self.log("Ready! Select a folder containing MIDI files to begin.")
    
    def log(self, message):
        """Add message to output text area"""
        self.output_text.insert(tk.END, message + "\n")
        self.output_text.see(tk.END)
        self.root.update()
    
    def clear_output(self):
        """Clear the output text area"""
        self.output_text.delete(1.0, tk.END)
        self.log("Ready! Select a folder containing MIDI files to begin.")
    
    def select_folder(self):
        """Open folder selection dialog"""
        folder = filedialog.askdirectory(title="Select Folder Containing MIDI Files")
        if folder:
            self.process_folder(folder)
    
    def get_bpm_from_midi(self, filepath):
        """Extract BPM (tempo) from MIDI file"""
        try:
            mid = mido.MidiFile(filepath)
            
            # Look for tempo meta message
            for track in mid.tracks:
                for msg in track:
                    if msg.type == 'set_tempo':
                        # Convert microseconds per beat to BPM
                        bpm = mido.tempo2bpm(msg.tempo)
                        return round(bpm, 1)
            
            # If no tempo found, return None
            return None
            
        except Exception as e:
            self.log(f"Error reading {Path(filepath).name}: {str(e)}")
            return None
    
    def get_bpm_range(self, bpm):
        """Get the BPM range folder name for a given BPM"""
        if bpm is None:
            return "Unknown_BPM"
        
        # Calculate lower bound (rounded down to nearest 5)
        lower = int(bpm // self.bpm_window) * self.bpm_window
        upper = lower + self.bpm_window
        
        return f"{lower}-{upper}"
    
    def process_folder(self, folder_path):
        """Process all MIDI files in folder and subfolders"""
        self.log("\n" + "="*60)
        self.log(f"Scanning folder (including subfolders): {folder_path}")
        
        path = Path(folder_path)
        
        # Recursively find all MIDI files
        midi_files = list(path.rglob("*.mid")) + list(path.rglob("*.midi"))
        
        if not midi_files:
            self.log("❌ No MIDI files found in folder or subfolders!")
            return
        
        self.log(f"Found {len(midi_files)} MIDI files\n")
        
        # Create base output folder
        output_base = path / "Sorted_by_BPM"
        output_base.mkdir(exist_ok=True)
        
        self.log(f"Output folder: {output_base}\n")
        self.log("Analyzing tempo and sorting files...\n")
        
        # Statistics
        bpm_ranges = {}
        no_tempo_count = 0
        processed_count = 0
        error_count = 0
        
        # Process each file
        for idx, midi_file in enumerate(midi_files, 1):
            try:
                # Get BPM
                bpm = self.get_bpm_from_midi(midi_file)
                
                if bpm is None:
                    no_tempo_count += 1
                
                # Get BPM range folder name
                range_name = self.get_bpm_range(bpm)
                
                # Track statistics
                if range_name not in bpm_ranges:
                    bpm_ranges[range_name] = 0
                bpm_ranges[range_name] += 1
                
                # Create range folder
                range_folder = output_base / range_name
                range_folder.mkdir(exist_ok=True)
                
                # Get artist name (parent folder name)
                artist_folder = midi_file.parent.name
                
                # Get song name (filename without extension)
                song_name = midi_file.stem
                
                # Truncate song name to first 8 characters if longer
                if len(song_name) > 8:
                    song_name = song_name[:8]
                
                # Create new filename: Artist_Song.mid
                new_filename = f"{artist_folder}_{song_name}{midi_file.suffix}"
                
                # Copy file (flattened - no subfolders)
                output_file = range_folder / new_filename
                
                # Handle duplicate filenames
                counter = 1
                base_name = f"{artist_folder}_{song_name}"
                while output_file.exists():
                    output_file = range_folder / f"{base_name}_{counter}{midi_file.suffix}"
                    counter += 1
                
                # Copy the file
                import shutil
                shutil.copy2(midi_file, output_file)
                
                # Log progress
                bpm_str = f"{bpm:.1f}" if bpm else "Unknown"
                relative_path = midi_file.relative_to(path)
                self.log(f"[{idx}/{len(midi_files)}] {relative_path} → {new_filename} ({bpm_str} BPM)")
                
                processed_count += 1
                
            except Exception as e:
                self.log(f"✗ Error processing {midi_file.name}: {str(e)}")
                error_count += 1
        
        # Summary
        self.log("\n" + "="*60)
        self.log("SUMMARY:")
        self.log(f"  Total files: {len(midi_files)}")
        self.log(f"  Successfully sorted: {processed_count}")
        self.log(f"  Files without tempo: {no_tempo_count}")
        self.log(f"  Errors: {error_count}")
        self.log(f"\nBPM Range Distribution:")
        
        # Sort ranges for display
        sorted_ranges = sorted(bpm_ranges.items(), key=lambda x: (
            x[0] if x[0] == "Unknown_BPM" else int(x[0].split('-')[0])
        ))
        
        for range_name, count in sorted_ranges:
            self.log(f"  {range_name}: {count} files")
        
        self.log(f"\n✓ Output folder: {output_base}")
        self.log("="*60)
        self.log("✅ Done!\n")

def main():
    root = tk.Tk()
    app = MIDIBPMSorter(root)
    root.mainloop()

if __name__ == "__main__":
    main()
