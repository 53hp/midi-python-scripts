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
• Tracks 1 & 2 → Channel 2 (lowest priority: first note wins)
• Tracks 3 & 4 → Channel 1 (lowest priority: first note wins)
• Track 10 → Channel 10 (drums, exclude E1 & C#2)
• Output: Type 1 MIDI with channels 1, 2, and 10"""
        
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
1. Combine tracks 1 & 2 into channel 2 (lowest priority)
2. Combine tracks 3 & 4 into channel 1 (lowest priority)
3. Keep track 10 (drums), excluding E1 and C#2
4. Create a Type 1 MIDI file with channels 1, 2, and 10

Click 'Select Input MIDI File' to begin..."""
        self.log(help_text)
    
    def clear_log(self):
        self.log_text.delete(1.0, tk.END)
        self.show_help()
    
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
            
            # Statistics
            stats = {
                'ch1_from_track3': 0, 'ch1_from_track4': 0, 'ch1_rejected': 0,
                'ch2_from_track1': 0, 'ch2_from_track2': 0, 'ch2_rejected': 0,
                'ch10_total': 0, 'ch10_e1_excluded': 0, 'ch10_cs2_excluded': 0
            }
            
            self.log("Collecting all messages with absolute timing...")
            
            # First pass: collect all messages with absolute timing from specific tracks
            all_messages = []
            
            for track_idx, track in enumerate(mid.tracks):
                abs_time = 0
                for msg in track:
                    abs_time += msg.time
                    # Track indices: 0=track1, 1=track2, 2=track3, 3=track4, etc.
                    all_messages.append((abs_time, track_idx, msg))
            
            # Sort by absolute time
            all_messages.sort(key=lambda x: x[0])
            
            self.log(f"Total messages: {len(all_messages)}")
            self.log("Processing in chronological order...\n")
            
            # Create new MIDI file (Type 1)
            new_mid = MidiFile(type=1, ticks_per_beat=mid.ticks_per_beat)
            
            # Create lists to hold messages for each output channel
            messages_ch1 = []   # Track 3 & 4
            messages_ch2 = []   # Track 1 & 2
            messages_ch10 = []  # Track 10 (drums)
            meta_messages = []  # Tempo, time signature, etc.
            
            # Track active notes for priority handling
            active_notes_ch1 = {}  # {note: abs_time}
            active_notes_ch2 = {}  # {note: abs_time}
            
            # Collect meta messages from first track
            for msg in mid.tracks[0]:
                if msg.is_meta and msg.type in ['set_tempo', 'time_signature', 'key_signature']:
                    meta_messages.append(msg.copy())
            
            # Process all messages in chronological order
            for abs_time, track_idx, msg in all_messages:
                # Process tracks 3 & 4 -> channel 1 (lowest priority)
                if track_idx in [2, 3]:  # Track 3 and 4 (0-indexed: 2 and 3)
                    if hasattr(msg, 'channel'):
                        if msg.type == 'note_on' and msg.velocity > 0:
                            # Lowest priority: only accept if note is not already playing
                            if msg.note not in active_notes_ch1:
                                active_notes_ch1[msg.note] = abs_time
                                new_msg = msg.copy(channel=0)  # Channel 1
                                messages_ch1.append((abs_time, new_msg))
                                
                                if track_idx == 2:
                                    stats['ch1_from_track3'] += 1
                                else:
                                    stats['ch1_from_track4'] += 1
                            else:
                                stats['ch1_rejected'] += 1
                        
                        elif msg.type in ['note_off'] or (msg.type == 'note_on' and msg.velocity == 0):
                            # Release the note
                            if msg.note in active_notes_ch1:
                                del active_notes_ch1[msg.note]
                            new_msg = msg.copy(channel=0)
                            messages_ch1.append((abs_time, new_msg))
                        
                        elif msg.type in ['program_change', 'control_change']:
                            new_msg = msg.copy(channel=0)
                            messages_ch1.append((abs_time, new_msg))
                
                # Process tracks 1 & 2 -> channel 2 (lowest priority)
                elif track_idx in [0, 1]:  # Track 1 and 2 (0-indexed: 0 and 1)
                    if hasattr(msg, 'channel'):
                        if msg.type == 'note_on' and msg.velocity > 0:
                            # Lowest priority: only accept if note is not already playing
                            if msg.note not in active_notes_ch2:
                                active_notes_ch2[msg.note] = abs_time
                                new_msg = msg.copy(channel=1)  # Channel 2
                                messages_ch2.append((abs_time, new_msg))
                                
                                if track_idx == 0:
                                    stats['ch2_from_track1'] += 1
                                else:
                                    stats['ch2_from_track2'] += 1
                            else:
                                stats['ch2_rejected'] += 1
                        
                        elif msg.type in ['note_off'] or (msg.type == 'note_on' and msg.velocity == 0):
                            # Release the note
                            if msg.note in active_notes_ch2:
                                del active_notes_ch2[msg.note]
                            new_msg = msg.copy(channel=1)
                            messages_ch2.append((abs_time, new_msg))
                        
                        elif msg.type in ['program_change', 'control_change']:
                            new_msg = msg.copy(channel=1)
                            messages_ch2.append((abs_time, new_msg))
                
                # Process track 10 (drums) - exclude E1 and C#2
                elif track_idx == 9:  # Track 10 (0-indexed as 9)
                    if hasattr(msg, 'channel'):
                        if msg.type in ['note_on', 'note_off']:
                            # E1 is MIDI note 28, C#2 is MIDI note 37
                            if msg.note == 28:  # E1
                                stats['ch10_e1_excluded'] += 1
                                continue
                            elif msg.note == 37:  # C#2
                                stats['ch10_cs2_excluded'] += 1
                                continue
                            
                            new_msg = msg.copy(channel=9)  # Keep as channel 10
                            messages_ch10.append((abs_time, new_msg))
                            
                            if msg.type == 'note_on' and msg.velocity > 0:
                                stats['ch10_total'] += 1
                        else:
                            # Copy all other messages (program change, control change, etc.)
                            new_msg = msg.copy(channel=9)
                            messages_ch10.append((abs_time, new_msg))
            
            self.log("Building output tracks...")
            
            # Check if we need to create a 4-on-the-floor beat
            if len(messages_ch10) == 0:
                self.log("No drum notes found - creating 4-on-the-floor beat...")
                
                # Calculate song length from other tracks
                max_time = 0
                for abs_time, msg in messages_ch1 + messages_ch2:
                    if abs_time > max_time:
                        max_time = abs_time
                
                # If we still have no length, use a default (e.g., 16 bars at 120 BPM)
                if max_time == 0:
                    # 4 beats per bar, 16 bars, at ticks_per_beat
                    max_time = mid.ticks_per_beat * 4 * 16
                
                # Create 4-on-the-floor pattern
                # Kick drum (MIDI note 36) on every beat
                ticks_per_beat = mid.ticks_per_beat
                current_time = 0
                
                while current_time < max_time:
                    # Note on
                    kick_on = Message('note_on', note=36, velocity=100, channel=9)
                    messages_ch10.append((current_time, kick_on))
                    
                    # Note off (short duration - 1/16th note)
                    kick_off = Message('note_off', note=36, velocity=0, channel=9)
                    messages_ch10.append((current_time + ticks_per_beat // 4, kick_off))
                    
                    # Move to next beat
                    current_time += ticks_per_beat
                    stats['ch10_total'] += 1
                
                self.log(f"Created 4-on-the-floor beat with {stats['ch10_total']} kicks")
            
            # Convert absolute time messages to delta time tracks
            def build_track(messages, track_name, add_meta=False):
                track = MidiTrack()
                track.append(MetaMessage('track_name', name=track_name, time=0))
                
                # Add meta messages to first track only
                if add_meta:
                    for meta_msg in meta_messages:
                        track.append(meta_msg)
                
                # Sort messages by absolute time
                messages.sort(key=lambda x: x[0])
                
                last_time = 0
                for abs_time, msg in messages:
                    delta_time = abs_time - last_time
                    msg.time = delta_time
                    track.append(msg)
                    last_time = abs_time
                
                track.append(MetaMessage('end_of_track', time=0))
                return track
            
            # Build all tracks
            track_ch1 = build_track(messages_ch1, 'Channel 1 (Tracks 3+4)', add_meta=True)
            track_ch2 = build_track(messages_ch2, 'Channel 2 (Tracks 1+2)')
            track_ch10 = build_track(messages_ch10, 'Channel 10 (Drums)')
            
            # Add tracks to MIDI file
            new_mid.tracks.append(track_ch1)
            new_mid.tracks.append(track_ch2)
            new_mid.tracks.append(track_ch10)
            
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
                self.log(f"\nChannel 1 (combined from tracks 3 & 4):")
                self.log(f"  Notes from track 3: {stats['ch1_from_track3']}")
                self.log(f"  Notes from track 4: {stats['ch1_from_track4']}")
                self.log(f"  Notes rejected (lowest priority): {stats['ch1_rejected']}")
                self.log(f"  Total notes in output: {stats['ch1_from_track3'] + stats['ch1_from_track4']}")
                
                self.log(f"\nChannel 2 (combined from tracks 1 & 2):")
                self.log(f"  Notes from track 1: {stats['ch2_from_track1']}")
                self.log(f"  Notes from track 2: {stats['ch2_from_track2']}")
                self.log(f"  Notes rejected (lowest priority): {stats['ch2_rejected']}")
                self.log(f"  Total notes in output: {stats['ch2_from_track1'] + stats['ch2_from_track2']}")
                
                self.log(f"\nChannel 10 (drums from track 10):")
                self.log(f"  Total drum notes: {stats['ch10_total']}")
                if stats['ch10_total'] > 0 and stats['ch10_e1_excluded'] == 0 and stats['ch10_cs2_excluded'] == 0 and len(messages_ch10) > 0:
                    # Check if we generated the beat
                    found_generated = False
                    for abs_time, msg in messages_ch10[:5]:  # Check first few messages
                        if msg.note == 36:  # Kick drum
                            found_generated = True
                            break
                    if found_generated and stats['ch10_e1_excluded'] == 0:
                        self.log(f"  ** 4-on-the-floor beat generated (no original drums found) **")
                self.log(f"  E1 notes excluded: {stats['ch10_e1_excluded']}")
                self.log(f"  C#2 notes excluded: {stats['ch10_cs2_excluded']}")
                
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
