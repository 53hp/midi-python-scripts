import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import mido
from mido import MidiFile, MidiTrack, Message, MetaMessage
import os

class MIDIChannelCombinerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("MIDI Channel Combiner")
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
            text="MIDI Channel Combiner & Processor",
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, pady=(0, 10))
        
        # Info label
        info_text = """Rules:
• Channels 2 & 4 → New Channel 2 (lowest priority: first note wins, no notes above C3)
• Channels 1, 3 & 5 → New Channel 1 (lowest priority: first note wins, no notes above C3)
• Channels 6, 7 & 8 → New Channel 3 (lowest priority: first note wins, no notes above C3)
• Channel 10 → Channel 10 (drums, B0→C1, exclude E1 & C#2)
• Output: Type 1 MIDI with channels 1, 2, 3, and 10 (all same length)"""
        
        info_label = ttk.Label(
            main_frame,
            text=info_text,
            justify=tk.LEFT,
            relief="solid",
            padding=10
        )
        info_label.grid(row=1, column=0, pady=(0, 10), sticky=(tk.W, tk.E))
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, pady=10)
        
        # Browse button
        self.browse_button = ttk.Button(
            button_frame,
            text="Select Input MIDI File",
            command=self.browse_file,
            width=25
        )
        self.browse_button.pack(side=tk.LEFT, padx=5)
        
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
        help_text = """MIDI Channel Combiner - Ready!

This tool will:
1. Combine channels 2 & 4 into new channel 2 (lowest priority, no notes > C3)
2. Combine channels 1, 3 & 5 into new channel 1 (lowest priority, no notes > C3)
3. Combine channels 6, 7 & 8 into new channel 3 (lowest priority, no notes > C3)
4. Keep channel 10 (drums), moving B0→C1, excluding E1 and C#2
5. Create a Type 1 MIDI file with channels 1, 2, 3, and 10
6. Ensure all 4 channels are the same length

Click 'Select Input MIDI File' to begin..."""
        self.log(help_text)
    
    def clear_log(self):
        self.log_text.delete(1.0, tk.END)
        self.show_help()
    
    def get_track_length(self, track):
        """Calculate the total length of a track in ticks"""
        total_ticks = 0
        for msg in track:
            total_ticks += msg.time
        return total_ticks
    
    def equalize_track_lengths(self, tracks):
        """Ensure all tracks have the same length by padding with silence"""
        # Find the maximum length
        max_length = max(self.get_track_length(track) for track in tracks)
        
        self.log(f"\nEqualizing track lengths to {max_length} ticks...")
        
        for i, track in enumerate(tracks):
            current_length = self.get_track_length(track)
            
            if current_length < max_length:
                # Need to pad this track
                padding_needed = max_length - current_length
                
                # Remove the end_of_track message temporarily
                if track and track[-1].type == 'end_of_track':
                    end_msg = track.pop()
                    # Adjust the end_of_track time to add the padding
                    end_msg.time += padding_needed
                    track.append(end_msg)
                    self.log(f"  Track {i+1}: Padded {padding_needed} ticks (was {current_length}, now {max_length})")
                else:
                    self.log(f"  Track {i+1}: Already {current_length} ticks")
            else:
                self.log(f"  Track {i+1}: {current_length} ticks (maximum length)")
        
        return max_length
    
    def log(self, text):
        """Add text to the log"""
        self.log_text.insert(tk.END, text + "\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def browse_file(self):
        filename = filedialog.askopenfilename(
            title="Select MIDI file to process",
            filetypes=[
                ("MIDI files", "*.mid *.midi"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.process_midi(filename)
    
    def process_midi(self, filepath):
        """Process the MIDI file according to the rules"""
        self.log_text.delete(1.0, tk.END)
        self.log(f"{'='*70}")
        self.log(f"Processing: {os.path.basename(filepath)}")
        self.log(f"{'='*70}\n")
        
        try:
            # Load input file
            mid = MidiFile(filepath)
            self.log(f"Input MIDI Type: {mid.type}")
            self.log(f"Tracks: {len(mid.tracks)}")
            self.log(f"Ticks per beat: {mid.ticks_per_beat}\n")
            
            # Create new MIDI file (Type 1)
            new_mid = MidiFile(type=1, ticks_per_beat=mid.ticks_per_beat)
            
            # Create tracks for channels 1, 2, 3, and 10
            track_ch1 = MidiTrack()
            track_ch2 = MidiTrack()
            track_ch3 = MidiTrack()
            track_ch10 = MidiTrack()
            
            # Add track names
            track_ch1.append(MetaMessage('track_name', name='Channel 1 (1+3+5)', time=0))
            track_ch2.append(MetaMessage('track_name', name='Channel 2 (2+4)', time=0))
            track_ch3.append(MetaMessage('track_name', name='Channel 3 (6+7+8)', time=0))
            track_ch10.append(MetaMessage('track_name', name='Channel 10 (Drums)', time=0))
            
            # Copy tempo and other meta messages from the first track
            for msg in mid.tracks[0]:
                if msg.is_meta and msg.type in ['set_tempo', 'time_signature', 'key_signature']:
                    track_ch1.append(msg.copy())
            
            # Track active notes for priority handling
            # For all channels (lowest priority): we'll only play if slot is free
            active_notes_ch1 = {}  # {note: abs_time}
            active_notes_ch2 = {}  # {note: abs_time}
            active_notes_ch3 = {}  # {note: abs_time}
            
            # Statistics
            stats = {
                'ch1_from_1': 0, 'ch1_from_3': 0, 'ch1_from_5': 0, 'ch1_filtered': 0, 'ch1_rejected': 0,
                'ch2_from_2': 0, 'ch2_from_4': 0, 'ch2_filtered': 0, 'ch2_rejected': 0,
                'ch3_from_6': 0, 'ch3_from_7': 0, 'ch3_from_8': 0, 'ch3_filtered': 0, 'ch3_rejected': 0,
                'ch10_total': 0, 'ch10_b0_moved': 0, 'ch10_e1_excluded': 0, 'ch10_cs2_excluded': 0
            }
            
            self.log("Processing channels...")
            
            # Process all tracks
            for track_idx, track in enumerate(mid.tracks):
                abs_time = 0
                
                for msg in track:
                    abs_time += msg.time
                    
                    if not hasattr(msg, 'channel'):
                        continue
                    
                    channel = msg.channel
                    
                    # Process channels 1, 3, and 5 -> new channel 1 (lowest priority, filter > C3)
                    if channel in [0, 2, 4]:  # Channels 1, 3, and 5 (0-indexed)
                        if msg.type == 'note_on' and msg.velocity > 0:
                            # Filter notes above C3 (MIDI note 48)
                            if msg.note > 48:
                                stats['ch1_filtered'] += 1
                                continue
                            
                            # Lowest priority: only accept if note is not already playing
                            if msg.note not in active_notes_ch1:
                                active_notes_ch1[msg.note] = abs_time
                                new_msg = msg.copy(channel=0)  # Channel 1
                                track_ch1.append(new_msg)
                                
                                if channel == 0:
                                    stats['ch1_from_1'] += 1
                                elif channel == 2:
                                    stats['ch1_from_3'] += 1
                                else:  # channel == 4
                                    stats['ch1_from_5'] += 1
                            else:
                                stats['ch1_rejected'] += 1
                        
                        elif msg.type in ['note_off'] or (msg.type == 'note_on' and msg.velocity == 0):
                            # Filter notes above C3
                            if msg.note > 48:
                                continue
                            # Release the note
                            if msg.note in active_notes_ch1:
                                del active_notes_ch1[msg.note]
                            new_msg = msg.copy(channel=0)
                            track_ch1.append(new_msg)
                        
                        elif msg.type == 'program_change':
                            new_msg = msg.copy(channel=0)
                            track_ch1.append(new_msg)
                        
                        elif msg.type == 'control_change':
                            new_msg = msg.copy(channel=0)
                            track_ch1.append(new_msg)
                    
                    # Process channels 6, 7, and 8 -> new channel 3 (lowest priority, filter > C3)
                    elif channel in [5, 6, 7]:  # Channels 6, 7, and 8 (0-indexed)
                        if msg.type == 'note_on' and msg.velocity > 0:
                            # Filter notes above C3 (MIDI note 48)
                            if msg.note > 48:
                                stats['ch3_filtered'] += 1
                                continue
                            
                            # Lowest priority: only accept if note is not already playing
                            if msg.note not in active_notes_ch3:
                                active_notes_ch3[msg.note] = abs_time
                                new_msg = msg.copy(channel=2)  # Channel 3
                                track_ch3.append(new_msg)
                                
                                if channel == 5:
                                    stats['ch3_from_6'] += 1
                                elif channel == 6:
                                    stats['ch3_from_7'] += 1
                                else:  # channel == 7
                                    stats['ch3_from_8'] += 1
                            else:
                                stats['ch3_rejected'] += 1
                        
                        elif msg.type in ['note_off'] or (msg.type == 'note_on' and msg.velocity == 0):
                            # Filter notes above C3
                            if msg.note > 48:
                                continue
                            # Release the note
                            if msg.note in active_notes_ch3:
                                del active_notes_ch3[msg.note]
                            new_msg = msg.copy(channel=2)
                            track_ch3.append(new_msg)
                        
                        elif msg.type == 'program_change':
                            new_msg = msg.copy(channel=2)
                            track_ch3.append(new_msg)
                        
                        elif msg.type == 'control_change':
                            new_msg = msg.copy(channel=2)
                            track_ch3.append(new_msg)
                    
                    # Process channels 2 and 4 -> new channel 2 (lowest priority: first note wins)
                    elif channel in [1, 3]:  # Channels 2 and 4 (0-indexed)
                        if msg.type == 'note_on' and msg.velocity > 0:
                            # Filter notes above C3 (MIDI note 48)
                            if msg.note > 48:
                                stats['ch2_filtered'] += 1
                                continue
                            
                            # Lowest priority: only accept if note is not already playing
                            if msg.note not in active_notes_ch2:
                                active_notes_ch2[msg.note] = abs_time
                                new_msg = msg.copy(channel=1)  # Channel 2
                                track_ch2.append(new_msg)
                                
                                if channel == 1:
                                    stats['ch2_from_2'] += 1
                                else:
                                    stats['ch2_from_4'] += 1
                            else:
                                stats['ch2_rejected'] += 1
                        
                        elif msg.type in ['note_off'] or (msg.type == 'note_on' and msg.velocity == 0):
                            # Filter notes above C3
                            if msg.note > 48:
                                continue
                            # Release the note
                            if msg.note in active_notes_ch2:
                                del active_notes_ch2[msg.note]
                            new_msg = msg.copy(channel=1)
                            track_ch2.append(new_msg)
                        
                        elif msg.type == 'program_change':
                            new_msg = msg.copy(channel=1)
                            track_ch2.append(new_msg)
                        
                        elif msg.type == 'control_change':
                            new_msg = msg.copy(channel=1)
                            track_ch2.append(new_msg)
                    
                    # Process channel 10 (drums) - move B0 to C1, exclude E1 and C#2
                    elif channel == 9:  # Channel 10 (0-indexed as 9)
                        if msg.type in ['note_on', 'note_off']:
                            # E1 is MIDI note 28, C#2 is MIDI note 37
                            if msg.note == 28:  # E1
                                stats['ch10_e1_excluded'] += 1
                                continue
                            elif msg.note == 37:  # C#2
                                stats['ch10_cs2_excluded'] += 1
                                continue
                            
                            new_msg = msg.copy()
                            # B0 is MIDI note 23, C1 is MIDI note 24
                            if msg.note == 23:
                                new_msg.note = 24
                                stats['ch10_b0_moved'] += 1
                            
                            track_ch10.append(new_msg)
                            
                            if msg.type == 'note_on' and msg.velocity > 0:
                                stats['ch10_total'] += 1
                        else:
                            # Copy all other messages (program change, control change, etc.)
                            new_msg = msg.copy()
                            track_ch10.append(new_msg)
            
            # Add end of track messages
            track_ch1.append(MetaMessage('end_of_track', time=1))
            track_ch2.append(MetaMessage('end_of_track', time=1))
            track_ch3.append(MetaMessage('end_of_track', time=1))
            track_ch10.append(MetaMessage('end_of_track', time=1))
            
            # Add tracks to new MIDI file
            new_mid.tracks.append(track_ch1)
            new_mid.tracks.append(track_ch2)
            new_mid.tracks.append(track_ch3)
            new_mid.tracks.append(track_ch10)
            
            # Equalize all track lengths
            final_length = self.equalize_track_lengths(new_mid.tracks)
            
            # Save the output file
            base_name = os.path.splitext(os.path.basename(filepath))[0]
            output_path = filedialog.asksaveasfilename(
                title="Save processed MIDI file",
                defaultextension=".mid",
                initialfile=f"{base_name}_processed.mid",
                filetypes=[("MIDI files", "*.mid"), ("All files", "*.*")]
            )
            
            if output_path:
                new_mid.save(output_path)
                
                self.log("\n" + "="*70)
                self.log("PROCESSING COMPLETE!")
                self.log("="*70)
                self.log(f"\nOutput file: {os.path.basename(output_path)}")
                self.log(f"Output MIDI Type: {new_mid.type}")
                self.log(f"Output Tracks: {len(new_mid.tracks)}")
                
                self.log("\n--- Statistics ---")
                self.log(f"\nChannel 1 (combined from channels 1, 3 & 5):")
                self.log(f"  Notes from original channel 1: {stats['ch1_from_1']}")
                self.log(f"  Notes from original channel 3: {stats['ch1_from_3']}")
                self.log(f"  Notes from original channel 5: {stats['ch1_from_5']}")
                self.log(f"  Notes filtered (> C3): {stats['ch1_filtered']}")
                self.log(f"  Notes rejected (lowest priority): {stats['ch1_rejected']}")
                self.log(f"  Total notes in output: {stats['ch1_from_1'] + stats['ch1_from_3'] + stats['ch1_from_5']}")
                
                self.log(f"\nChannel 2 (combined from channels 2 & 4):")
                self.log(f"  Notes from original channel 2: {stats['ch2_from_2']}")
                self.log(f"  Notes from original channel 4: {stats['ch2_from_4']}")
                self.log(f"  Notes filtered (> C3): {stats['ch2_filtered']}")
                self.log(f"  Notes rejected (lowest priority): {stats['ch2_rejected']}")
                self.log(f"  Total notes in output: {stats['ch2_from_2'] + stats['ch2_from_4']}")
                
                self.log(f"\nChannel 3 (combined from channels 6, 7 & 8):")
                self.log(f"  Notes from original channel 6: {stats['ch3_from_6']}")
                self.log(f"  Notes from original channel 7: {stats['ch3_from_7']}")
                self.log(f"  Notes from original channel 8: {stats['ch3_from_8']}")
                self.log(f"  Notes filtered (> C3): {stats['ch3_filtered']}")
                self.log(f"  Notes rejected (lowest priority): {stats['ch3_rejected']}")
                self.log(f"  Total notes in output: {stats['ch3_from_6'] + stats['ch3_from_7'] + stats['ch3_from_8']}")
                
                self.log(f"\nChannel 10 (drums):")
                self.log(f"  Total drum notes: {stats['ch10_total']}")
                self.log(f"  B0 notes moved to C1: {stats['ch10_b0_moved']}")
                self.log(f"  E1 notes excluded: {stats['ch10_e1_excluded']}")
                self.log(f"  C#2 notes excluded: {stats['ch10_cs2_excluded']}")
                
                self.log(f"\nTrack Length: {final_length} ticks (all tracks equalized)")
                
                messagebox.showinfo("Success", f"MIDI file processed successfully!\n\nSaved to:\n{output_path}")
            else:
                self.log("\nSave cancelled.")
                
        except Exception as e:
            self.log(f"\nERROR: {str(e)}")
            import traceback
            self.log(f"\nDetails:\n{traceback.format_exc()}")
            messagebox.showerror("Error", f"Failed to process MIDI file:\n{str(e)}")

def main():
    root = tk.Tk()
    app = MIDIChannelCombinerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
