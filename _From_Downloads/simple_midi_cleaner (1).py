import os
import tkinter as tk
from tkinter import filedialog, scrolledtext
import mido
from mido import MidiFile
import threading

class SimpleMIDICleaner:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple MIDI Cleaner")
        self.root.geometry("700x500")
        
        self.input_folder = ""
        
        self.create_widgets()
    
    def create_widgets(self):
        # Title
        title_label = tk.Label(self.root, text="Simple MIDI Cleaner", 
                              font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Description
        desc_text = """
        Cleans MIDI files for simpler playback:
        • Removes CC (Control Change) messages
        • Removes Program Changes
        • Sets time signature to 4/4 (removes changes)
        • Keeps first tempo only (removes changes)
        • Everything else preserved (notes, timing, tracks, channels)
        """
        desc_label = tk.Label(self.root, text=desc_text, font=("Arial", 9),
                             justify=tk.LEFT, fg="blue")
        desc_label.pack(pady=5)
        
        # Folder selection frame
        folder_frame = tk.LabelFrame(self.root, text="Input Folder", padx=20, pady=15)
        folder_frame.pack(padx=20, pady=10, fill="x")
        
        # Input folder
        input_frame = tk.Frame(folder_frame)
        input_frame.pack(pady=5, fill="x")
        tk.Label(input_frame, text="MIDI Files:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        self.input_label = tk.Label(input_frame, text="No folder selected", 
                                    fg="gray", anchor="w")
        self.input_label.pack(side=tk.LEFT, padx=5, fill="x", expand=True)
        tk.Button(input_frame, text="Browse", command=self.select_input_folder,
                 bg="#4CAF50", fg="white").pack(side=tk.RIGHT, padx=5)
        
        # Output info
        output_info = tk.Label(folder_frame, 
                              text="Output: Creates 'MIDI_Cleaned' folder in input directory",
                              font=("Arial", 9), fg="gray")
        output_info.pack(pady=5)
        
        # Process button
        self.process_btn = tk.Button(self.root, text="Clean MIDI Files", 
                                     command=self.process_files,
                                     bg="#2196F3", fg="white", font=("Arial", 12, "bold"),
                                     padx=20, pady=10)
        self.process_btn.pack(pady=15)
        
        # Log output
        log_frame = tk.LabelFrame(self.root, text="Processing Log", padx=10, pady=10)
        log_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=12, width=70,
                                                  font=("Courier", 9))
        self.log_text.pack(fill="both", expand=True)
        
        # Initial log message
        self.log("Ready to clean MIDI files!")
        self.log("Select input folder containing MIDI files.")
    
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
    
    def process_midi_file(self, input_path, output_path):
        """
        Clean MIDI file:
        - Remove CC messages
        - Remove Program Changes
        - Force 4/4 time signature (remove changes)
        - Keep first tempo only (remove changes)
        """
        try:
            midi = MidiFile(input_path)
            
            # Create new MIDI file with same settings
            new_midi = MidiFile(type=midi.type, ticks_per_beat=midi.ticks_per_beat)
            
            # Track statistics
            cc_count = 0
            program_change_count = 0
            tempo_change_count = 0
            time_sig_change_count = 0
            
            tempo_found = False
            time_sig_set = False
            
            # Process each track
            for track_num, track in enumerate(midi.tracks):
                new_track = mido.MidiTrack()
                is_first_track = (track_num == 0)
                
                for msg in track:
                    # Handle meta messages
                    if msg.is_meta:
                        # Tempo: keep first, remove changes
                        if msg.type == 'set_tempo':
                            if not tempo_found:
                                new_track.append(msg.copy())
                                tempo_found = True
                            else:
                                tempo_change_count += 1
                        
                        # Time signature: force 4/4 at start, remove all others
                        elif msg.type == 'time_signature':
                            if not time_sig_set:
                                # Force 4/4 time signature
                                new_msg = mido.MetaMessage('time_signature',
                                                          numerator=4,
                                                          denominator=4,
                                                          time=msg.time)
                                new_track.append(new_msg)
                                time_sig_set = True
                            else:
                                time_sig_change_count += 1
                        
                        # Keep all other meta messages
                        else:
                            new_track.append(msg.copy())
                    
                    # Remove CC messages
                    elif msg.type == 'control_change':
                        cc_count += 1
                    
                    # Remove Program Changes
                    elif msg.type == 'program_change':
                        program_change_count += 1
                    
                    # Keep everything else
                    else:
                        new_track.append(msg.copy())
                
                new_midi.tracks.append(new_track)
            
            # Save the file
            new_midi.save(output_path)
            
            return {
                'success': True,
                'cc_removed': cc_count,
                'program_changes_removed': program_change_count,
                'tempo_changes_removed': tempo_change_count,
                'time_sig_changes_removed': time_sig_change_count,
                'tpqn': midi.ticks_per_beat,
                'tracks': len(midi.tracks)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def process_files_thread(self):
        """Process all MIDI files (runs in separate thread)"""
        try:
            # Get all MIDI files
            midi_files = [f for f in os.listdir(self.input_folder) 
                         if f.lower().endswith(('.mid', '.midi'))]
            
            if not midi_files:
                self.log("No MIDI files found in input folder!")
                return
            
            # Create output folder
            output_folder_name = "MIDI_Cleaned"
            output_folder = os.path.join(self.input_folder, output_folder_name)
            
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)
                self.log(f"Created output folder: {output_folder_name}")
            else:
                self.log(f"Using existing folder: {output_folder_name}")
            
            self.log(f"Found {len(midi_files)} MIDI file(s)")
            self.log("")
            
            total_processed = 0
            total_cc_removed = 0
            total_program_changes = 0
            total_tempo_changes = 0
            total_time_sig_changes = 0
            
            # Process each file
            for filename in midi_files:
                input_path = os.path.join(self.input_folder, filename)
                output_path = os.path.join(output_folder, filename)
                
                result = self.process_midi_file(input_path, output_path)
                
                if result['success']:
                    total_processed += 1
                    total_cc_removed += result['cc_removed']
                    total_program_changes += result['program_changes_removed']
                    total_tempo_changes += result['tempo_changes_removed']
                    total_time_sig_changes += result['time_sig_changes_removed']
                    
                    self.log(f"✓ {filename}")
                    
                    # Show what was removed - each on its own line
                    cleaned_count = 0
                    if result['cc_removed'] > 0:
                        self.log(f"  • CC Messages: {result['cc_removed']}")
                        cleaned_count += 1
                    if result['program_changes_removed'] > 0:
                        self.log(f"  • Program Changes: {result['program_changes_removed']}")
                        cleaned_count += 1
                    if result['tempo_changes_removed'] > 0:
                        self.log(f"  • Tempo Changes: {result['tempo_changes_removed']}")
                        cleaned_count += 1
                    if result['time_sig_changes_removed'] > 0:
                        self.log(f"  • Time Sig Changes: {result['time_sig_changes_removed']}")
                        cleaned_count += 1
                    
                    if cleaned_count == 0:
                        self.log(f"  • Already clean")
                else:
                    self.log(f"✗ {filename} - ERROR: {result['error']}")
                
            self.log("")
            self.log("="*60)
            self.log(f"COMPLETE!")
            self.log(f"Successfully processed: {total_processed}/{len(midi_files)} files")
            self.log(f"Total removed:")
            self.log(f"  CC messages: {total_cc_removed}")
            self.log(f"  Program changes: {total_program_changes}")
            self.log(f"  Tempo changes: {total_tempo_changes}")
            self.log(f"  Time sig changes: {total_time_sig_changes}")
            self.log(f"Output folder: {output_folder_name}")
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
        self.log("CLEANING MIDI FILES...")
        self.log("="*60)
        
        # Disable button during processing
        self.process_btn.config(state='disabled')
        
        # Start processing in separate thread
        thread = threading.Thread(target=self.process_files_thread)
        thread.daemon = True
        thread.start()


def main():
    root = tk.Tk()
    app = SimpleMIDICleaner(root)
    root.mainloop()


if __name__ == "__main__":
    main()
