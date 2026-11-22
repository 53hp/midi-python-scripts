import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import mido
from mido import MidiFile, MidiTrack, Message, MetaMessage, bpm2tempo
import os
from collections import defaultdict

class ESP32MIDIOptimizerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ESP32 MIDI File Optimizer")
        self.root.geometry("900x700")
        
        # Create main frame
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Title
        title_label = ttk.Label(
            main_frame, 
            text="ESP32 MIDI File Optimizer",
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, pady=(0, 10))
        
        # Info label
        info_text = """Optimization Rules:
• Convert to Type 0 (single track)
• Force TPQN to 96
• Keep only channels 1, 2, 3, 4, and 10
• Convert velocity-0 Note Ons → proper Note Offs
• Keep first tempo event only
• Strip ALL: CC messages, metadata, tempo changes, time signatures, pitch bend, aftertouch, program changes"""
        
        info_label = ttk.Label(
            main_frame,
            text=info_text,
            justify=tk.LEFT,
            relief="solid",
            padding=10,
            font=("Arial", 9)
        )
        info_label.grid(row=1, column=0, pady=(0, 10), sticky=(tk.W, tk.E))
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, pady=10)
        
        # Browse button for single file
        self.browse_single_button = ttk.Button(
            button_frame,
            text="Select Single File",
            command=self.browse_single_file,
            width=20
        )
        self.browse_single_button.pack(side=tk.LEFT, padx=5)
        
        # Browse button for folder
        self.browse_folder_button = ttk.Button(
            button_frame,
            text="Select Folder (Batch)",
            command=self.browse_folder,
            width=20
        )
        self.browse_folder_button.pack(side=tk.LEFT, padx=5)
        
        # Clear button
        self.clear_button = ttk.Button(
            button_frame,
            text="Clear Log",
            command=self.clear_log,
            width=15
        )
        self.clear_button.pack(side=tk.LEFT, padx=5)
        
        # Results text area
        self.log_text = scrolledtext.ScrolledText(
            main_frame,
            width=100,
            height=35,
            wrap=tk.WORD,
            font=("Courier", 9)
        )
        self.log_text.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Show initial help
        self.show_help()
        
    def show_help(self):
        help_text = """ESP32 MIDI Optimizer - Ready!

This tool optimizes MIDI files for simple ESP32 playback:
1. Converts to Type 0 (single merged track)
2. Standardizes timing to 96 TPQN
3. Keeps only Note On/Off for channels 1-4 and 10
4. Strips everything else (CC, metadata, pitch bend, etc.)

Click "Select Single File" to process one file
Click "Select Folder (Batch)" to process all .mid files in a folder

Output files will be saved with "_esp32" suffix in the same location.
"""
        self.log(help_text)
    
    def log(self, message):
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def clear_log(self):
        self.log_text.delete(1.0, tk.END)
        self.show_help()
    
    def browse_single_file(self):
        filename = filedialog.askopenfilename(
            title="Select MIDI file",
            filetypes=[("MIDI files", "*.mid *.midi"), ("All files", "*.*")]
        )
        if filename:
            self.process_file(filename)
    
    def browse_folder(self):
        folder = filedialog.askdirectory(title="Select folder containing MIDI files")
        if folder:
            midi_files = [f for f in os.listdir(folder) if f.lower().endswith(('.mid', '.midi'))]
            if not midi_files:
                messagebox.showwarning("No Files", "No MIDI files found in selected folder")
                return
            
            self.log(f"\n{'='*80}")
            self.log(f"Processing {len(midi_files)} files from: {folder}")
            self.log(f"{'='*80}\n")
            
            for filename in sorted(midi_files):
                filepath = os.path.join(folder, filename)
                self.process_file(filepath)
                self.log("")  # Blank line between files
    
    def analyze_file(self, mid):
        """Analyze what will be stripped from the file"""
        stats = {
            'total_events': 0,
            'note_on': 0,
            'note_off': 0,
            'vel_zero_note_on': 0,
            'cc': 0,
            'program_change': 0,
            'pitch_bend': 0,
            'aftertouch': 0,
            'tempo_events': 0,
            'time_sig_events': 0,
            'text_events': 0,
            'other_meta': 0,
            'channels_used': set(),
            'channels_kept': set(),
            'type': mid.type
        }
        
        for track in mid.tracks:
            for msg in track:
                stats['total_events'] += 1
                
                if msg.type == 'note_on':
                    if hasattr(msg, 'channel'):
                        stats['channels_used'].add(msg.channel + 1)  # Convert to 1-indexed
                    if msg.velocity == 0:
                        stats['vel_zero_note_on'] += 1
                    else:
                        stats['note_on'] += 1
                        
                elif msg.type == 'note_off':
                    if hasattr(msg, 'channel'):
                        stats['channels_used'].add(msg.channel + 1)
                    stats['note_off'] += 1
                    
                elif msg.type == 'control_change':
                    stats['cc'] += 1
                    
                elif msg.type == 'program_change':
                    stats['program_change'] += 1
                    
                elif msg.type == 'pitchwheel':
                    stats['pitch_bend'] += 1
                    
                elif msg.type in ['aftertouch', 'polytouch']:
                    stats['aftertouch'] += 1
                    
                elif msg.type == 'set_tempo':
                    stats['tempo_events'] += 1
                    
                elif msg.type == 'time_signature':
                    stats['time_sig_events'] += 1
                    
                elif msg.type in ['text', 'copyright', 'track_name', 'lyrics', 'marker', 'cue_marker']:
                    stats['text_events'] += 1
                    
                elif msg.is_meta:
                    stats['other_meta'] += 1
        
        return stats
    
    def optimize_file(self, input_file):
        """Optimize MIDI file for ESP32"""
        mid = MidiFile(input_file)
        
        # Get file stats before optimization
        before_stats = self.analyze_file(mid)
        
        # Create new Type 0 file with 96 TPQN
        new_mid = MidiFile(type=0, ticks_per_beat=96)
        new_track = MidiTrack()
        new_mid.tracks.append(new_track)
        
        # Keep track of first tempo
        first_tempo_found = False
        first_tempo = None
        
        # Collect all events from all tracks with absolute timing
        all_events = []
        
        for track_idx, track in enumerate(mid.tracks):
            abs_time = 0
            for msg in track:
                abs_time += msg.time
                
                # Keep first tempo event
                if msg.type == 'set_tempo' and not first_tempo_found:
                    first_tempo = msg.copy()
                    first_tempo_found = True
                
                # Filter and process messages
                if msg.type == 'note_on' or msg.type == 'note_off':
                    if hasattr(msg, 'channel'):
                        channel = msg.channel + 1  # Convert to 1-indexed
                        
                        # Keep only channels 1-4 and 10
                        if channel in [1, 2, 3, 4, 10]:
                            # Convert velocity-0 note_on to note_off
                            if msg.type == 'note_on' and msg.velocity == 0:
                                new_msg = Message('note_off', 
                                                note=msg.note, 
                                                velocity=64, 
                                                channel=msg.channel,
                                                time=0)
                            else:
                                new_msg = msg.copy(time=0)
                            
                            # Scale time to new TPQN
                            scaled_time = int(abs_time * 96 / mid.ticks_per_beat)
                            all_events.append((scaled_time, new_msg))
        
        # Sort by time
        all_events.sort(key=lambda x: x[0])
        
        # Add first tempo if found, or default to 120 BPM
        if first_tempo:
            new_track.append(first_tempo)
        else:
            new_track.append(MetaMessage('set_tempo', tempo=bpm2tempo(120)))
        
        # Convert absolute times back to delta times
        last_time = 0
        for abs_time, msg in all_events:
            delta = abs_time - last_time
            msg.time = delta
            new_track.append(msg)
            last_time = abs_time
        
        # Add end of track
        new_track.append(MetaMessage('end_of_track', time=0))
        
        # Get stats after optimization
        after_stats = self.analyze_file(new_mid)
        
        # Determine kept channels
        for ch in before_stats['channels_used']:
            if ch in [1, 2, 3, 4, 10]:
                after_stats['channels_kept'].add(ch)
        
        return new_mid, before_stats, after_stats
    
    def process_file(self, filepath):
        try:
            filename = os.path.basename(filepath)
            self.log(f"{'─'*80}")
            self.log(f"Processing: {filename}")
            self.log(f"{'─'*80}")
            
            # Get file size before
            size_before = os.path.getsize(filepath)
            
            # Optimize
            optimized_mid, before_stats, after_stats = self.optimize_file(filepath)
            
            # Create output filename
            base_name = os.path.splitext(filepath)[0]
            output_file = f"{base_name}_esp32.mid"
            
            # Save optimized file
            optimized_mid.save(output_file)
            size_after = os.path.getsize(output_file)
            
            # Calculate reductions
            size_reduction = ((size_before - size_after) / size_before * 100) if size_before > 0 else 0
            event_reduction = ((before_stats['total_events'] - after_stats['total_events']) / before_stats['total_events'] * 100) if before_stats['total_events'] > 0 else 0
            
            # Display results
            self.log("\nBEFORE OPTIMIZATION:")
            self.log(f"  File Type: Type {before_stats['type']}")
            self.log(f"  File Size: {size_before:,} bytes")
            self.log(f"  Total Events: {before_stats['total_events']:,}")
            self.log(f"  Channels Used: {sorted(before_stats['channels_used'])}")
            
            self.log("\nEVENTS ANALYZED:")
            self.log(f"  Note On: {before_stats['note_on']:,}")
            self.log(f"  Note Off: {before_stats['note_off']:,}")
            self.log(f"  Vel-0 Note On (will convert): {before_stats['vel_zero_note_on']:,}")
            
            self.log("\nSTRIPPED EVENTS:")
            stripped_total = (before_stats['cc'] + before_stats['program_change'] + 
                            before_stats['pitch_bend'] + before_stats['aftertouch'] +
                            max(0, before_stats['tempo_events']-1) + before_stats['time_sig_events'] +
                            before_stats['text_events'] + before_stats['other_meta'])
            
            self.log(f"  Control Changes: {before_stats['cc']:,}")
            self.log(f"  Program Changes: {before_stats['program_change']:,}")
            self.log(f"  Pitch Bend: {before_stats['pitch_bend']:,}")
            self.log(f"  Aftertouch: {before_stats['aftertouch']:,}")
            self.log(f"  Tempo Changes: {max(0, before_stats['tempo_events']-1):,} (kept first)")
            self.log(f"  Time Signatures: {before_stats['time_sig_events']:,}")
            self.log(f"  Text/Metadata: {before_stats['text_events']:,}")
            self.log(f"  Other Meta Events: {before_stats['other_meta']:,}")
            self.log(f"  ───────────────────")
            self.log(f"  TOTAL STRIPPED: {stripped_total:,} events")
            
            # Calculate notes from channels that were filtered out
            channels_filtered = before_stats['channels_used'] - after_stats['channels_kept']
            if channels_filtered:
                self.log(f"\nFILTERED CHANNELS: {sorted(channels_filtered)}")
            
            self.log("\nAFTER OPTIMIZATION:")
            self.log(f"  File Type: Type 0 (merged single track)")
            self.log(f"  TPQN: 96 (standardized)")
            self.log(f"  File Size: {size_after:,} bytes ({size_reduction:.1f}% reduction)")
            self.log(f"  Total Events: {after_stats['total_events']:,} ({event_reduction:.1f}% reduction)")
            self.log(f"  Channels Kept: {sorted(after_stats['channels_kept'])}")
            self.log(f"  Note Events: {after_stats['note_on'] + after_stats['note_off']:,}")
            
            self.log(f"\n✓ Saved to: {os.path.basename(output_file)}")
            self.log(f"{'─'*80}\n")
            
        except Exception as e:
            self.log(f"\n✗ ERROR processing {filepath}:")
            self.log(f"  {str(e)}\n")
            messagebox.showerror("Error", f"Failed to process {filename}:\n{str(e)}")

def main():
    root = tk.Tk()
    app = ESP32MIDIOptimizerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
