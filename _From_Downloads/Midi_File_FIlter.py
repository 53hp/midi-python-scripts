#!/usr/bin/env python3
"""
MIDI Filter - Top 5 Tracks by Event Count (Thonny Version)
- Type 0: Converts to Type 1 by separating channels, then keeps top 5
- Type 1: Keeps top 5 tracks with most events
- Standardizes all tracks to use channels 0,1,2,3,9
- Detects bass (notes below C3) and moves to channel 1 (device ch 2)
- Removes empty/sparse tracks automatically
- Saves to separate folders based on original type
"""

import os
import tkinter as tk
from tkinter import filedialog, scrolledtext
from pathlib import Path
import mido

class MIDIFilterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("MIDI Filter - Type 0 & Type 1 - Top 5 Tracks")
        self.root.geometry("700x600")
        self.root.configure(bg='#2b2b2b')
        
        # Settings
        self.max_tracks = 5
        self.min_events = 50
        
        # Main container
        main_frame = tk.Frame(root, bg='#2b2b2b')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title = tk.Label(main_frame, 
                        text="MIDI Filter - Top 5 Tracks",
                        font=('Helvetica', 18, 'bold'),
                        bg='#2b2b2b',
                        fg='#ffffff')
        title.pack(pady=(0, 10))
        
        subtitle = tk.Label(main_frame,
                           text="Type 0: Converts by channel | Type 1: Keeps top 5 tracks",
                           font=('Helvetica', 12),
                           bg='#2b2b2b',
                           fg='#cccccc')
        subtitle.pack(pady=(0, 20))
        
        # Info box
        info_frame = tk.Frame(main_frame, 
                             bg='#3d3d3d',
                             relief=tk.SUNKEN,
                             borderwidth=3)
        info_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        info_label = tk.Label(info_frame,
                             text="📁 Select MIDI Files or Folder\n\n"
                                  "Use buttons below to get started",
                             font=('Helvetica', 16),
                             bg='#3d3d3d',
                             fg='#ffffff',
                             pady=50)
        info_label.pack(fill=tk.BOTH, expand=True)
        
        # Buttons frame
        button_frame = tk.Frame(main_frame, bg='#2b2b2b')
        button_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Select folder button
        self.folder_btn = tk.Button(button_frame,
                                    text="📂 Select Folder",
                                    command=self.select_folder,
                                    font=('Helvetica', 12),
                                    bg='#4a90e2',
                                    fg='white',
                                    activebackground='#357abd',
                                    activeforeground='white',
                                    relief=tk.FLAT,
                                    padx=20,
                                    pady=10,
                                    cursor='hand2')
        self.folder_btn.pack(side=tk.LEFT, padx=5)
        
        # Select files button
        self.files_btn = tk.Button(button_frame,
                                   text="📄 Select Files",
                                   command=self.select_files,
                                   font=('Helvetica', 12),
                                   bg='#4a90e2',
                                   fg='white',
                                   activebackground='#357abd',
                                   activeforeground='white',
                                   relief=tk.FLAT,
                                   padx=20,
                                   pady=10,
                                   cursor='hand2')
        self.files_btn.pack(side=tk.LEFT, padx=5)
        
        # Clear button
        self.clear_btn = tk.Button(button_frame,
                                   text="🗑️ Clear",
                                   command=self.clear_output,
                                   font=('Helvetica', 12),
                                   bg='#666666',
                                   fg='white',
                                   activebackground='#555555',
                                   activeforeground='white',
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
                                                     height=10,
                                                     font=('Courier', 10),
                                                     bg='#1e1e1e',
                                                     fg='#00ff00',
                                                     insertbackground='white',
                                                     relief=tk.FLAT,
                                                     borderwidth=2)
        self.output_text.pack(fill=tk.BOTH, expand=True)
        
        self.log("Ready! Select MIDI files or a folder to begin.")
    
    def log(self, message):
        """Add message to output text area"""
        self.output_text.insert(tk.END, message + "\n")
        self.output_text.see(tk.END)
        self.root.update()
    
    def clear_output(self):
        """Clear the output text area"""
        self.output_text.delete(1.0, tk.END)
        self.log("Ready! Select MIDI files or a folder to begin.")
    
    def select_folder(self):
        """Open folder selection dialog"""
        folder = filedialog.askdirectory(title="Select Folder Containing MIDI Files")
        if folder:
            self.process_folder(folder)
    
    def select_files(self):
        """Open file selection dialog"""
        files = filedialog.askopenfilenames(
            title="Select MIDI Files",
            filetypes=[("MIDI Files", "*.mid *.midi"), ("All Files", "*.*")]
        )
        if files:
            self.process_files(list(files))
    
    def process_folder(self, folder_path):
        """Process all MIDI files in a folder"""
        self.log("\n" + "="*60)
        self.log(f"Processing folder: {folder_path}")
        
        path = Path(folder_path)
        midi_files = list(path.glob("*.mid")) + list(path.glob("*.midi"))
        
        if midi_files:
            self.process_files(midi_files)
        else:
            self.log("❌ No MIDI files found in folder!")
    
    def count_track_events(self, track):
        """Count the number of MIDI events in a track (excluding meta messages)"""
        count = 0
        for msg in track:
            # Count note events and control changes, skip meta messages
            if not msg.is_meta:
                count += 1
        return count
    
    def get_track_channel(self, track):
        """Get the primary channel number for a track (for sorting)"""
        # Find the first message with a channel
        for msg in track:
            if hasattr(msg, 'channel'):
                return msg.channel
        return 999  # Meta tracks or tracks without channels go last
    
    def remap_track_channel(self, track, new_channel):
        """Change all messages in a track to use a new channel"""
        new_track = mido.MidiTrack()
        for msg in track:
            if hasattr(msg, 'channel'):
                # Copy message and change channel
                new_msg = msg.copy(channel=new_channel)
                new_track.append(new_msg)
            else:
                # Keep meta messages as-is
                new_track.append(msg.copy())
        return new_track
    
    def standardize_channels(self, top_tracks):
        """Remap tracks to use standardized channels 0,1,2,3,9"""
        target_channels = {0, 1, 2, 3, 9}
        
        # Find which target channels are already in use
        used_channels = set()
        for t in top_tracks:
            ch = t['channel']
            if ch in target_channels:
                used_channels.add(ch)
        
        # Find which channels are missing
        missing_channels = sorted(target_channels - used_channels)
        
        # Remap tracks that need it
        missing_idx = 0
        for t in top_tracks:
            ch = t['channel']
            if ch not in target_channels and ch != 999:
                # This track needs remapping
                if missing_idx < len(missing_channels):
                    new_channel = missing_channels[missing_idx]
                    t['track'] = self.remap_track_channel(t['track'], new_channel)
                    t['old_channel'] = ch
                    t['channel'] = new_channel
                    missing_idx += 1
        
        return top_tracks
    
    def detect_bass_track(self, top_tracks):
        """Detect bass track (all notes below C3) and move to MIDI channel 1"""
        bass_candidates = []
        
        # Look at tracks on channels 0-3 only (not drums on channel 9)
        for t in top_tracks:
            ch = t['channel']
            if ch in [0, 1, 2, 3]:
                # Check if all notes are below C3 (MIDI note 48)
                all_notes_low = True
                has_notes = False
                
                for msg in t['track']:
                    if msg.type == 'note_on' and msg.velocity > 0:
                        has_notes = True
                        if msg.note >= 48:  # C3 = MIDI note 48
                            all_notes_low = False
                            break
                
                # If all notes are below C3 and track has notes, it's a bass candidate
                if all_notes_low and has_notes:
                    bass_candidates.append(t)
        
        # If we found bass track(s)
        if bass_candidates:
            # Pick the one with most events
            bass_track = max(bass_candidates, key=lambda x: x['events'])
            current_bass_channel = bass_track['channel']
            
            # If bass is NOT already on channel 1, move it there
            if current_bass_channel != 1:
                # Find what's currently on channel 1
                track_on_ch1 = None
                for t in top_tracks:
                    if t['channel'] == 1:
                        track_on_ch1 = t
                        break
                
                # Swap channels
                if track_on_ch1:
                    # Move channel 1 track to where bass currently is
                    track_on_ch1['track'] = self.remap_track_channel(track_on_ch1['track'], current_bass_channel)
                    if 'bass_swap' not in track_on_ch1:
                        track_on_ch1['swapped_from'] = 1
                    track_on_ch1['channel'] = current_bass_channel
                
                # Move bass to channel 1
                bass_track['track'] = self.remap_track_channel(bass_track['track'], 1)
                if 'old_channel' not in bass_track:
                    bass_track['moved_from'] = current_bass_channel
                bass_track['channel'] = 1
                bass_track['is_bass'] = True
        
        return top_tracks
    
    def convert_type0_to_type1(self, mid):
        """Convert Type 0 MIDI to Type 1 by separating channels"""
        if mid.type != 0:
            return mid
        
        # Create new Type 1 MIDI file
        new_mid = mido.MidiFile(type=1)
        new_mid.ticks_per_beat = mid.ticks_per_beat
        
        # Track absolute time for each message and organize by channel
        channel_messages = {i: [] for i in range(16)}
        meta_messages = []
        
        # Calculate absolute time for each message
        current_time = 0
        for msg in mid.tracks[0]:
            current_time += msg.time
            
            if msg.is_meta:
                # Store meta messages with absolute time
                meta_messages.append((current_time, msg.copy(time=0)))
            else:
                # Store channel messages with absolute time
                if hasattr(msg, 'channel'):
                    channel_messages[msg.channel].append((current_time, msg.copy(time=0)))
        
        # Create meta track (tempo, time signature, etc.)
        if meta_messages:
            meta_track = mido.MidiTrack()
            last_time = 0
            for abs_time, msg in meta_messages:
                # Convert back to delta time
                msg.time = abs_time - last_time
                meta_track.append(msg)
                last_time = abs_time
            new_mid.tracks.append(meta_track)
        
        # Create a track for each channel that has messages
        for channel in range(16):
            if channel_messages[channel]:
                track = mido.MidiTrack()
                last_time = 0
                
                # Sort by time (should already be sorted, but just in case)
                channel_messages[channel].sort(key=lambda x: x[0])
                
                for abs_time, msg in channel_messages[channel]:
                    # Convert absolute time back to delta time
                    msg.time = abs_time - last_time
                    track.append(msg)
                    last_time = abs_time
                
                # Add end of track
                track.append(mido.MetaMessage('end_of_track', time=0))
                new_mid.tracks.append(track)
        
        return new_mid
    
    def process_files(self, midi_files):
        """Process list of MIDI files"""
        self.log(f"Found {len(midi_files)} MIDI file(s)")
        
        # Create output folders in same location as first file
        first_file = Path(midi_files[0])
        output_folder_type0 = first_file.parent / "Type0_Converted"
        output_folder_type1 = first_file.parent / "Type1_Top5"
        output_folder_type0.mkdir(exist_ok=True)
        output_folder_type1.mkdir(exist_ok=True)
        
        self.log(f"Type 0 output: {output_folder_type0}")
        self.log(f"Type 1 output: {output_folder_type1}")
        self.log(f"Settings: Keep top {self.max_tracks} tracks, "
                f"minimum {self.min_events} events\n")
        
        # Stats
        type0_count = 0
        type1_count = 0
        trimmed_count = 0
        skipped_count = 0
        removed_empty_count = 0
        
        for midi_file in midi_files:
            try:
                mid = mido.MidiFile(midi_file)
                
                # Handle Type 0 - convert to Type 1 first
                if mid.type == 0:
                    type0_count += 1
                    self.log(f"📝 {midi_file.name}: Converting Type 0 to Type 1...")
                    mid = self.convert_type0_to_type1(mid)
                    output_folder = output_folder_type0
                    
                elif mid.type == 1:
                    type1_count += 1
                    output_folder = output_folder_type1
                    
                else:
                    skipped_count += 1
                    self.log(f"○ {midi_file.name}: Skipped (Type {mid.type})")
                    continue
                
                # Now process as Type 1 (whether converted or original)
                original_tracks = len(mid.tracks)
                
                # Count events for each track
                track_info = []
                for i, track in enumerate(mid.tracks):
                    event_count = self.count_track_events(track)
                    track_info.append({
                        'index': i,
                        'track': track,
                        'events': event_count
                    })
                
                # Filter out tracks with too few events
                substantial_tracks = [t for t in track_info 
                                    if t['events'] >= self.min_events]
                
                removed_empty = len(track_info) - len(substantial_tracks)
                if removed_empty > 0:
                    removed_empty_count += removed_empty
                
                # Sort by event count (descending) and keep top N
                substantial_tracks.sort(key=lambda x: x['events'], reverse=True)
                top_tracks = substantial_tracks[:self.max_tracks]
                
                # Get channel for each track
                for t in top_tracks:
                    t['channel'] = self.get_track_channel(t['track'])
                
                # Standardize channels to 0,1,2,3,9
                top_tracks = self.standardize_channels(top_tracks)
                
                # Detect bass and move to channel 1
                top_tracks = self.detect_bass_track(top_tracks)
                
                # Now sort the top tracks by channel number for organized display
                top_tracks.sort(key=lambda x: x['channel'])
                
                # Log track information
                # Check if any remapping occurred
                any_remapped = any('old_channel' in t for t in top_tracks)
                bass_detected = any('is_bass' in t for t in top_tracks)
                
                if len(top_tracks) < original_tracks or any_remapped or bass_detected:
                    self.log(f"✓ {midi_file.name}:")
                    if len(top_tracks) < original_tracks:
                        self.log(f"   Original: {original_tracks} tracks → Kept: {len(top_tracks)}")
                    else:
                        self.log(f"   Tracks: {len(top_tracks)} (no trimming needed)")
                    if removed_empty > 0:
                        self.log(f"   Removed {removed_empty} tracks with < {self.min_events} events")
                    if bass_detected:
                        self.log(f"   🎸 Bass detected and moved to channel 1 (device ch 2)")
                    self.log(f"   Channel assignment (standardized to 0,1,2,3,9):")
                    for i, t in enumerate(top_tracks, 1):
                        ch = t['channel'] if t['channel'] != 999 else 'Meta'
                        label = ""
                        if 'is_bass' in t:
                            label = " [BASS]"
                        elif 'old_channel' in t:
                            label = f" [remapped from {t['old_channel']}]"
                        elif 'moved_from' in t:
                            label = f" [moved from channel {t['moved_from']}]"
                        elif 'swapped_from' in t:
                            label = f" [swapped from channel {t['swapped_from']}]"
                        self.log(f"      #{i}: Channel {ch} ({t['events']} events){label}")
                    if len(top_tracks) < original_tracks:
                        trimmed_count += 1
                else:
                    self.log(f"✓ {midi_file.name}: "
                            f"{len(top_tracks)} tracks, already using standard channels")
                
                # Create new MIDI file with only top tracks
                new_mid = mido.MidiFile(type=1)
                new_mid.ticks_per_beat = mid.ticks_per_beat
                
                # Add the top tracks in order of event count
                for t in top_tracks:
                    new_mid.tracks.append(t['track'])
                
                # Save to appropriate folder
                output_file = output_folder / midi_file.name
                new_mid.save(output_file)
                    
            except Exception as e:
                self.log(f"✗ {midi_file.name}: Error - {e}")
                skipped_count += 1
        
        # Summary
        self.log("\n" + "="*60)
        self.log("SUMMARY:")
        self.log(f"  Total files: {len(midi_files)}")
        self.log(f"  Type 0 converted: {type0_count}")
        self.log(f"  Type 1 processed: {type1_count}")
        self.log(f"  Files trimmed: {trimmed_count}")
        self.log(f"  Empty tracks removed: {removed_empty_count}")
        self.log(f"  Skipped: {skipped_count}")
        self.log(f"  Type 0 output: {output_folder_type0}")
        self.log(f"  Type 1 output: {output_folder_type1}")
        self.log("="*60)
        self.log("✅ Done!\n")

def main():
    root = tk.Tk()
    app = MIDIFilterGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
