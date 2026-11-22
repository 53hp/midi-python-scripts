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
        • Preserves original TPQN (no timing changes)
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
    
    def process_midi_file(self, input_path, output_path):
        """
        Process a single MIDI file for Disting NT
        Reorganizes into exactly 5 tracks by channel
        """
        try:
            midi = MidiFile(input_path)
            tpqn = midi.ticks_per_beat  # Keep original TPQN
            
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
            
            # Analyze input tracks - show what channels are in each track
            track_analysis = []
            for i, track in enumerate(midi.tracks):
                channels_in_track = set()
                for msg in track:
                    if hasattr(msg, 'channel'):
                        channels_in_track.add(msg.channel)
                track_analysis.append({
                    'track_num': i + 1,
                    'channels': sorted(channels_in_track)
                })
            
            # Create 5 new tracks organized by channel
            # Track 1 = Channel 0 (device channel 1)
            # Track 2 = Channel 1 (device channel 2)
            # Track 3 = Channel 2 (device channel 3)
            # Track 4 = Channel 3 (device channel 4)
            # Track 5 = Channel 9 (device channel 10 - drums)
            channel_tracks = {
                0: MidiTrack(),  # Device channel 1
                1: MidiTrack(),  # Device channel 2
                2: MidiTrack(),  # Device channel 3
                3: MidiTrack(),  # Device channel 4
                9: MidiTrack()   # Device channel 10 (drums)
            }
            
            # Process first track for tempo event
            tempo_found = False
            if len(midi.tracks) > 0:
                for msg in midi.tracks[0]:
                    if msg.is_meta and msg.type == 'set_tempo' and not tempo_found:
                        # Add tempo to first channel track (channel 0)
                        channel_tracks[0].append(msg.copy(time=msg.time))
                        tempo_found = True
                        break
            
            # Collect all events from all tracks, organized by absolute time
            all_events = []
            for track in midi.tracks:
                absolute_time = 0
                for msg in track:
                    absolute_time += msg.time
                    all_events.append({
                        'abs_time': absolute_time,
                        'message': msg
                    })
            
            # Sort by absolute time
            all_events.sort(key=lambda x: x['abs_time'])
            
            # Track last absolute time per channel to calculate delta times
            last_time = {ch: 0 for ch in self.keep_channels}
            
            # Distribute events to appropriate channel tracks
            for event in all_events:
                msg = event['message']
                abs_time = event['abs_time']
                
                # Skip meta messages (except tempo which we already handled)
                if msg.is_meta:
                    if msg.type == 'set_tempo' and not tempo_found:
                        stats['tempo_changes'] += 1
                    elif msg.type == 'track_name':
                        stats['track_names'] += 1
                    elif msg.type == 'text':
                        stats['text_events'] += 1
                    elif msg.type == 'time_signature':
                        stats['time_signatures'] += 1
                    elif msg.type in ['copyright', 'marker', 'lyrics', 'cue_marker']:
                        stats['other_meta'] += 1
                    continue
                
                # Only process messages with channels
                if not hasattr(msg, 'channel'):
                    continue
                
                channel = msg.channel
                
                # Filter to only kept channels
                if channel not in self.keep_channels:
                    if msg.type in ['note_on', 'note_off']:
                        stats['filtered_channels'] += 1
                    continue
                
                # Count and skip unwanted message types
                if msg.type == 'control_change':
                    stats['cc_messages'] += 1
                    continue
                elif msg.type == 'program_change':
                    stats['program_changes'] += 1
                    continue
                elif msg.type == 'pitchwheel':
                    stats['pitch_bend'] += 1
                    continue
                elif msg.type == 'aftertouch':
                    stats['aftertouch'] += 1
                    continue
                elif msg.type == 'polytouch':
                    stats['polytouch'] += 1
                    continue
                
                # Process note messages
                if msg.type == 'note_on':
                    # Calculate delta time for this channel
                    delta = abs_time - last_time[channel]
                    last_time[channel] = abs_time
                    
                    # Convert velocity-0 to Note Off
                    if msg.velocity == 0:
                        stats['vel0_conversions'] += 1
                        new_msg = Message('note_off',
                                        note=msg.note,
                                        velocity=64,
                                        time=delta,
                                        channel=channel)
                        channel_tracks[channel].append(new_msg)
                    else:
                        channel_tracks[channel].append(msg.copy(time=delta))
                
                elif msg.type == 'note_off':
                    # Calculate delta time for this channel
                    delta = abs_time - last_time[channel]
                    last_time[channel] = abs_time
                    
                    channel_tracks[channel].append(msg.copy(time=delta))
            
            # Add end_of_track to each channel track
            for channel in self.keep_channels:
                channel_tracks[channel].append(MetaMessage('end_of_track', time=0))
            
            # Create new MIDI file with exactly 5 tracks in order
            new_midi = MidiFile(type=1, ticks_per_beat=tpqn)  # Preserve original TPQN
            new_midi.tracks.append(channel_tracks[0])  # Track 1 = Channel 1
            new_midi.tracks.append(channel_tracks[1])  # Track 2 = Channel 2
            new_midi.tracks.append(channel_tracks[2])  # Track 3 = Channel 3
            new_midi.tracks.append(channel_tracks[3])  # Track 4 = Channel 4
            new_midi.tracks.append(channel_tracks[9])  # Track 5 = Channel 10
            
            # Save the file
            new_midi.save(output_path)
            
            # Return statistics
            return {
                'success': True,
                'tpqn': tpqn,  # Original TPQN preserved
                'num_tracks': 5,  # Always 5 tracks
                'track_analysis': track_analysis,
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
                    
                    self.log(f"✓ {filename}")
                    self.log(f"  TPQN: {result['tpqn']} (preserved)")
                    
                    # Show input track analysis
                    self.log(f"  Input track analysis:")
                    for track_info in result['track_analysis']:
                        if track_info['channels']:
                            channels_str = ', '.join([str(ch+1) if ch < 9 else '10' 
                                                    for ch in track_info['channels']])
                            self.log(f"    Track {track_info['track_num']}: Channels {channels_str}")
                        else:
                            self.log(f"    Track {track_info['track_num']}: No channel data (metadata only)")
                    
                    self.log(f"  Output: 5 tracks (Ch 1, Ch 2, Ch 3, Ch 4, Ch 10)")
                    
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
