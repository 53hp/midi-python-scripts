import os
import tkinter as tk
from tkinter import filedialog, scrolledtext
import mido
from mido import MidiFile, MidiTrack, Message, MetaMessage
import threading

class DistingNTMidiStripper:
    def __init__(self, root):
        self.root = root
        self.root.title("Disting NT MIDI Stripper")
        self.root.geometry("700x600")
        
        # Channels to keep (MIDI device channels 1-4 and 10)
        # In MIDI file code (0-indexed): 0, 1, 2, 3, 9
        self.keep_channels = [0, 1, 2, 3, 9]
        
        self.input_folder = ""
        
        self.create_widgets()
    
    def create_widgets(self):
        # Title
        title_label = tk.Label(self.root, text="Disting NT MIDI Stripper", 
                              font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Description
        desc_text = """
        Strips MIDI files for Disting NT playback:
        • Keeps Type 1 format (5 separate tracks)
        • Channels 1-4 and 10 only (code: 0-3, 9)
        • Strips CC, pitch bend, aftertouch, program changes
        • Strips metadata, tempo changes (keeps first tempo)
        • Converts velocity-0 Note Ons to proper Note Offs
        • Standardizes to 96 TPQN
        • Preserves groove (no quantization)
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
                              text="Output: Creates 'DistingNT_Stripped' folder in input directory",
                              font=("Arial", 9), fg="gray")
        output_info.pack(pady=5)
        
        # Process button
        self.process_btn = tk.Button(self.root, text="Strip MIDI Files", 
                                     command=self.process_files,
                                     bg="#2196F3", fg="white", font=("Arial", 12, "bold"),
                                     padx=20, pady=10)
        self.process_btn.pack(pady=15)
        
        # Log output
        log_frame = tk.LabelFrame(self.root, text="Processing Log", padx=10, pady=10)
        log_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, width=70,
                                                  font=("Courier", 9))
        self.log_text.pack(fill="both", expand=True)
        
        # Initial log message
        self.log("Ready to strip MIDI files for Disting NT!")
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
    
    def scale_ticks(self, ticks, old_tpqn, new_tpqn=96):
        """Scale delta time from old TPQN to new TPQN"""
        return int(round(ticks * new_tpqn / old_tpqn))
    
    def should_keep_message(self, msg):
        """Determine if a message should be kept"""
        # Always keep meta messages (we'll filter them separately)
        if msg.is_meta:
            return True
        
        # Filter by channel - keep only 0-3 and 9 (device channels 1-4 and 10)
        if hasattr(msg, 'channel'):
            return msg.channel in self.keep_channels
        
        return True
    
    def clean_track(self, track, old_tpqn, new_tpqn, is_first_track, stats):
        """
        Clean a single track:
        - Scale delta times to new TPQN
        - Convert velocity-0 Note Ons to Note Offs
        - Remove unwanted message types
        - Keep first tempo only (for first track)
        """
        new_track = MidiTrack()
        tempo_found = False
        
        for msg in track:
            # Scale the delta time
            new_time = self.scale_ticks(msg.time, old_tpqn, new_tpqn)
            
            # Handle different message types
            if msg.is_meta:
                # For first track, keep first tempo event
                if is_first_track and msg.type == 'set_tempo' and not tempo_found:
                    new_track.append(msg.copy(time=new_time))
                    tempo_found = True
                elif is_first_track and msg.type == 'set_tempo' and tempo_found:
                    stats['tempo_changes'] += 1
                # Keep end_of_track
                elif msg.type == 'end_of_track':
                    new_track.append(msg.copy(time=new_time))
                # Count stripped meta messages
                elif msg.type == 'track_name':
                    stats['track_names'] += 1
                elif msg.type == 'text':
                    stats['text_events'] += 1
                elif msg.type == 'time_signature':
                    stats['time_signatures'] += 1
                elif msg.type in ['copyright', 'marker', 'lyrics', 'cue_marker']:
                    stats['other_meta'] += 1
                
            elif msg.type == 'note_on':
                # Count filtered channels
                if msg.channel not in self.keep_channels:
                    stats['filtered_channels'] += 1
                else:
                    # Convert velocity-0 Note On to proper Note Off
                    if msg.velocity == 0:
                        stats['vel0_conversions'] += 1
                        new_msg = Message('note_off', 
                                        note=msg.note,
                                        velocity=64,  # Standard release velocity
                                        time=new_time,
                                        channel=msg.channel)
                        new_track.append(new_msg)
                    else:
                        new_track.append(msg.copy(time=new_time))
            
            elif msg.type == 'note_off':
                # Count filtered channels
                if msg.channel not in self.keep_channels:
                    stats['filtered_channels'] += 1
                else:
                    new_track.append(msg.copy(time=new_time))
            
            # Count stripped messages
            elif msg.type == 'control_change':
                stats['cc_messages'] += 1
            elif msg.type == 'program_change':
                stats['program_changes'] += 1
            elif msg.type == 'pitchwheel':
                stats['pitch_bend'] += 1
            elif msg.type == 'aftertouch':
                stats['aftertouch'] += 1
            elif msg.type == 'polytouch':
                stats['polytouch'] += 1
        
        return new_track
    
    def process_midi_file(self, input_path, output_path):
        """
        Process a single MIDI file for Disting NT
        """
        try:
            midi = MidiFile(input_path)
            old_tpqn = midi.ticks_per_beat
            new_tpqn = 96
            
            # Create new MIDI file (Type 1 for separate tracks)
            new_midi = MidiFile(type=1, ticks_per_beat=new_tpqn)
            
            # Track statistics
            stats = {
                'cc_messages': 0,
                'pitch_bend': 0,
                'aftertouch': 0,
                'polytouch': 0,
                'program_changes': 0,
                'tempo_changes': 0,
                'time_signatures': 0,
                'track_names': 0,
                'text_events': 0,
                'other_meta': 0,
                'filtered_channels': 0,
                'vel0_conversions': 0
            }
            
            # Track which channels we actually found
            channels_found = set()
            
            # Clean each track
            for i, track in enumerate(midi.tracks):
                # Check which channels are in this track
                for msg in track:
                    if hasattr(msg, 'channel') and msg.channel in self.keep_channels:
                        channels_found.add(msg.channel)
                
                # Clean the track
                is_first_track = (i == 0)
                cleaned_track = self.clean_track(track, old_tpqn, new_tpqn, is_first_track, stats)
                
                # Only add track if it has content (not just end_of_track)
                if len(cleaned_track) > 1:  # More than just end_of_track
                    new_midi.tracks.append(cleaned_track)
            
            # Ensure we have at least one track
            if len(new_midi.tracks) == 0:
                # Create empty track with just end_of_track
                empty_track = MidiTrack()
                empty_track.append(MetaMessage('end_of_track', time=0))
                new_midi.tracks.append(empty_track)
            
            # Save the file
            new_midi.save(output_path)
            
            # Return statistics
            return {
                'success': True,
                'old_tpqn': old_tpqn,
                'new_tpqn': new_tpqn,
                'channels_found': sorted(channels_found),
                'num_tracks': len(new_midi.tracks),
                'stats': stats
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
            output_folder_name = "DistingNT_Stripped"
            output_folder = os.path.join(self.input_folder, output_folder_name)
            
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)
                self.log(f"Created output folder: {output_folder_name}")
            else:
                self.log(f"Using existing folder: {output_folder_name}")
            
            self.log(f"Found {len(midi_files)} MIDI file(s)")
            self.log("")
            self.log("Processing...")
            self.log("")
            
            total_processed = 0
            total_errors = 0
            
            # Process each file
            for filename in midi_files:
                input_path = os.path.join(self.input_folder, filename)
                output_path = os.path.join(output_folder, filename)
                
                result = self.process_midi_file(input_path, output_path)
                
                if result['success']:
                    total_processed += 1
                    stats = result['stats']
                    channels_str = ', '.join([str(ch+1) if ch < 9 else '10' 
                                            for ch in result['channels_found']])
                    
                    self.log(f"✓ {filename}")
                    self.log(f"  TPQN: {result['old_tpqn']} → {result['new_tpqn']}")
                    self.log(f"  Channels: {channels_str}")
                    self.log(f"  Tracks: {result['num_tracks']}")
                    
                    # Show what was stripped - each on its own line
                    stripped_count = 0
                    if stats['cc_messages'] > 0:
                        self.log(f"  • CC Messages: {stats['cc_messages']}")
                        stripped_count += 1
                    if stats['pitch_bend'] > 0:
                        self.log(f"  • Pitch Bend: {stats['pitch_bend']}")
                        stripped_count += 1
                    if stats['aftertouch'] > 0:
                        self.log(f"  • Aftertouch: {stats['aftertouch']}")
                        stripped_count += 1
                    if stats['polytouch'] > 0:
                        self.log(f"  • Poly Aftertouch: {stats['polytouch']}")
                        stripped_count += 1
                    if stats['program_changes'] > 0:
                        self.log(f"  • Program Changes: {stats['program_changes']}")
                        stripped_count += 1
                    if stats['tempo_changes'] > 0:
                        self.log(f"  • Tempo Changes: {stats['tempo_changes']}")
                        stripped_count += 1
                    if stats['time_signatures'] > 0:
                        self.log(f"  • Time Signatures: {stats['time_signatures']}")
                        stripped_count += 1
                    if stats['track_names'] > 0:
                        self.log(f"  • Track Names: {stats['track_names']}")
                        stripped_count += 1
                    if stats['text_events'] > 0:
                        self.log(f"  • Text Events: {stats['text_events']}")
                        stripped_count += 1
                    if stats['other_meta'] > 0:
                        self.log(f"  • Other Meta: {stats['other_meta']}")
                        stripped_count += 1
                    if stats['filtered_channels'] > 0:
                        self.log(f"  • Filtered Channels: {stats['filtered_channels']}")
                        stripped_count += 1
                    if stats['vel0_conversions'] > 0:
                        self.log(f"  • Vel-0 Conversions: {stats['vel0_conversions']}")
                        stripped_count += 1
                    
                    if stripped_count == 0:
                        self.log(f"  • Nothing stripped (file was already clean!)")
                else:
                    total_errors += 1
                    self.log(f"✗ {filename}")
                    self.log(f"  ERROR: {result['error']}")
                
                self.log("")
            
            self.log("="*60)
            self.log(f"COMPLETE!")
            self.log(f"Successfully processed: {total_processed}/{len(midi_files)} files")
            if total_errors > 0:
                self.log(f"Errors: {total_errors}")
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
        self.log("STARTING MIDI STRIPPING FOR DISTING NT...")
        self.log("="*60)
        
        # Disable button during processing
        self.process_btn.config(state='disabled')
        
        # Start processing in separate thread
        thread = threading.Thread(target=self.process_files_thread)
        thread.daemon = True
        thread.start()


def main():
    root = tk.Tk()
    app = DistingNTMidiStripper(root)
    root.mainloop()


if __name__ == "__main__":
    main()
