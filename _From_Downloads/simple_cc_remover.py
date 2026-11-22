import os
import tkinter as tk
from tkinter import filedialog, scrolledtext
import mido
from mido import MidiFile
import threading

class SimpleCCRemover:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple CC Message Remover")
        self.root.geometry("700x500")
        
        self.input_folder = ""
        
        self.create_widgets()
    
    def create_widgets(self):
        # Title
        title_label = tk.Label(self.root, text="Simple CC Message Remover", 
                              font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Description
        desc_text = """
        Removes ONLY CC (Control Change) messages from MIDI files.
        Everything else is preserved exactly as-is:
        • All tracks preserved
        • All channels preserved
        • Original TPQN preserved
        • All timing preserved
        • All other messages preserved (notes, pitch bend, etc.)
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
                              text="Output: Creates 'CC_Removed' folder in input directory",
                              font=("Arial", 9), fg="gray")
        output_info.pack(pady=5)
        
        # Process button
        self.process_btn = tk.Button(self.root, text="Remove CC Messages", 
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
        self.log("Ready to remove CC messages!")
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
        Remove ONLY CC messages from MIDI file
        Everything else preserved exactly as-is
        """
        try:
            midi = MidiFile(input_path)
            
            # Create new MIDI file with same settings
            new_midi = MidiFile(type=midi.type, ticks_per_beat=midi.ticks_per_beat)
            
            cc_count = 0
            
            # Process each track
            for track in midi.tracks:
                new_track = mido.MidiTrack()
                
                for msg in track:
                    # Remove only CC messages
                    if msg.type == 'control_change':
                        cc_count += 1
                        # Don't add to new track
                    else:
                        # Keep everything else exactly as-is
                        new_track.append(msg.copy())
                
                new_midi.tracks.append(new_track)
            
            # Save the file
            new_midi.save(output_path)
            
            return {
                'success': True,
                'cc_removed': cc_count,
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
            output_folder_name = "CC_Removed"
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
            
            # Process each file
            for filename in midi_files:
                input_path = os.path.join(self.input_folder, filename)
                output_path = os.path.join(output_folder, filename)
                
                result = self.process_midi_file(input_path, output_path)
                
                if result['success']:
                    total_processed += 1
                    total_cc_removed += result['cc_removed']
                    
                    if result['cc_removed'] > 0:
                        self.log(f"✓ {filename} - Removed {result['cc_removed']} CC messages")
                    else:
                        self.log(f"✓ {filename} - No CC messages (already clean)")
                else:
                    self.log(f"✗ {filename} - ERROR: {result['error']}")
                
            self.log("")
            self.log("="*60)
            self.log(f"COMPLETE!")
            self.log(f"Successfully processed: {total_processed}/{len(midi_files)} files")
            self.log(f"Total CC messages removed: {total_cc_removed}")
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
        self.log("REMOVING CC MESSAGES...")
        self.log("="*60)
        
        # Disable button during processing
        self.process_btn.config(state='disabled')
        
        # Start processing in separate thread
        thread = threading.Thread(target=self.process_files_thread)
        thread.daemon = True
        thread.start()


def main():
    root = tk.Tk()
    app = SimpleCCRemover(root)
    root.mainloop()


if __name__ == "__main__":
    main()
