import os
import tkinter as tk
from tkinter import filedialog, scrolledtext
import mido
from mido import MidiFile
import threading
from collections import defaultdict

class CCAnalyzer:
    def __init__(self, root):
        self.root = root
        self.root.title("MIDI CC Message Analyzer")
        self.root.geometry("800x650")
        
        self.input_folder = ""
        
        # Common CC names
        self.cc_names = {
            0: "Bank Select",
            1: "Mod Wheel",
            2: "Breath Controller",
            4: "Foot Controller",
            5: "Portamento Time",
            6: "Data Entry MSB",
            7: "Volume",
            8: "Balance",
            10: "Pan",
            11: "Expression",
            12: "Effect Control 1",
            13: "Effect Control 2",
            64: "Sustain Pedal",
            65: "Portamento On/Off",
            66: "Sostenuto",
            67: "Soft Pedal",
            68: "Legato Footswitch",
            69: "Hold 2",
            70: "Sound Controller 1 (Variation)",
            71: "Sound Controller 2 (Timbre)",
            72: "Sound Controller 3 (Release Time)",
            73: "Sound Controller 4 (Attack Time)",
            74: "Sound Controller 5 (Brightness)",
            75: "Sound Controller 6",
            76: "Sound Controller 7",
            77: "Sound Controller 8",
            78: "Sound Controller 9",
            79: "Sound Controller 10",
            84: "Portamento Control",
            91: "Effects 1 Depth (Reverb)",
            92: "Effects 2 Depth (Tremolo)",
            93: "Effects 3 Depth (Chorus)",
            94: "Effects 4 Depth (Detune)",
            95: "Effects 5 Depth (Phaser)",
            96: "Data Increment",
            97: "Data Decrement",
            98: "NRPN LSB",
            99: "NRPN MSB",
            100: "RPN LSB",
            101: "RPN MSB",
            120: "All Sound Off",
            121: "Reset All Controllers",
            122: "Local Control",
            123: "All Notes Off",
            124: "Omni Mode Off",
            125: "Omni Mode On",
            126: "Mono Mode On",
            127: "Poly Mode On"
        }
        
        self.create_widgets()
    
    def create_widgets(self):
        # Title
        title_label = tk.Label(self.root, text="MIDI CC Message Analyzer", 
                              font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Description
        desc_text = """
        Analyzes MIDI files to show what CC messages they contain.
        Shows CC number, name, and count for each file.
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
        
        # Analyze button
        self.analyze_btn = tk.Button(self.root, text="Analyze CC Messages", 
                                     command=self.analyze_files,
                                     bg="#2196F3", fg="white", font=("Arial", 12, "bold"),
                                     padx=20, pady=10)
        self.analyze_btn.pack(pady=15)
        
        # Log output
        log_frame = tk.LabelFrame(self.root, text="Analysis Results", padx=10, pady=10)
        log_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=20, width=90,
                                                  font=("Courier", 9))
        self.log_text.pack(fill="both", expand=True)
        
        # Initial log message
        self.log("Ready to analyze MIDI files!")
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
    
    def get_cc_name(self, cc_num):
        """Get the name of a CC message"""
        if cc_num in self.cc_names:
            return self.cc_names[cc_num]
        else:
            return f"CC {cc_num} (Unknown/Custom)"
    
    def analyze_midi_file(self, filepath):
        """
        Analyze a single MIDI file for CC messages
        """
        try:
            midi = MidiFile(filepath)
            
            # Count CC messages by number
            cc_counts = defaultdict(int)
            
            for track in midi.tracks:
                for msg in track:
                    if msg.type == 'control_change':
                        cc_counts[msg.control] += 1
            
            return {
                'success': True,
                'cc_counts': dict(cc_counts),
                'total_cc': sum(cc_counts.values())
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def analyze_files_thread(self):
        """Analyze all MIDI files (runs in separate thread)"""
        try:
            # Get all MIDI files
            midi_files = [f for f in os.listdir(self.input_folder) 
                         if f.lower().endswith(('.mid', '.midi'))]
            
            if not midi_files:
                self.log("No MIDI files found in input folder!")
                return
            
            self.log(f"Found {len(midi_files)} MIDI file(s)")
            self.log("")
            self.log("Analyzing...")
            self.log("")
            
            total_files = 0
            files_with_cc = 0
            
            # Analyze each file
            for filename in midi_files:
                filepath = os.path.join(self.input_folder, filename)
                
                result = self.analyze_midi_file(filepath)
                
                if result['success']:
                    total_files += 1
                    
                    if result['total_cc'] > 0:
                        files_with_cc += 1
                        self.log(f"✓ {filename}")
                        self.log(f"  Total CC messages: {result['total_cc']}")
                        
                        # Sort by CC number
                        for cc_num in sorted(result['cc_counts'].keys()):
                            count = result['cc_counts'][cc_num]
                            cc_name = self.get_cc_name(cc_num)
                            self.log(f"  • CC {cc_num:3d}: {cc_name:30s} ({count:4d} times)")
                        
                        self.log("")  # Blank line between files
                    else:
                        self.log(f"✓ {filename}")
                        self.log(f"  No CC messages")
                        self.log("")
                else:
                    self.log(f"✗ {filename}")
                    self.log(f"  ERROR: {result['error']}")
                    self.log("")
            
            self.log("="*70)
            self.log(f"COMPLETE!")
            self.log(f"Analyzed: {total_files} files")
            self.log(f"Files with CC messages: {files_with_cc}")
            self.log(f"Files without CC messages: {total_files - files_with_cc}")
            self.log("="*70)
            
        except Exception as e:
            self.log(f"ERROR: {str(e)}")
        
        finally:
            self.analyze_btn.config(state='normal')
    
    def analyze_files(self):
        """Start analysis in a separate thread"""
        if not self.input_folder:
            self.log("ERROR: Please select an input folder")
            return
        
        self.log("\n" + "="*70)
        self.log("ANALYZING CC MESSAGES...")
        self.log("="*70)
        
        # Disable button during processing
        self.analyze_btn.config(state='disabled')
        
        # Start analysis in separate thread
        thread = threading.Thread(target=self.analyze_files_thread)
        thread.daemon = True
        thread.start()


def main():
    root = tk.Tk()
    app = CCAnalyzer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
