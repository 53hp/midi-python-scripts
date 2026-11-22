import tkinter as tk
from tkinter import filedialog, messagebox
import os
import tempfile
import shutil
from mido import MidiFile, MidiTrack, Message, MetaMessage, bpm2tempo
import time

# Ableton integration imports
try:
    import live
    PYLIVE_AVAILABLE = True
except ImportError:
    PYLIVE_AVAILABLE = False

def merge_drum_tracks(track5_msgs, track6_msgs):
    """
    Merge two drum tracks, giving priority to track6 when notes overlap.
    """
    # Convert messages to list with absolute time for easier comparison
    def get_abs_times(messages):
        abs_time = 0
        abs_msgs = []
        for msg in messages:
            abs_time += msg.time
            abs_msgs.append((abs_time, msg.copy(time=0)))
        return abs_msgs
    
    track5_abs = get_abs_times(track5_msgs)
    track6_abs = get_abs_times(track6_msgs)
    
    # Find overlapping notes in track5 that should be removed
    track6_note_times = {}
    for abs_time, msg in track6_abs:
        if msg.type == 'note_on' and msg.velocity > 0:
            key = (abs_time, msg.note)
            track6_note_times[key] = True
    
    # Filter track5 to remove overlapping notes
    filtered_track5 = []
    for abs_time, msg in track5_abs:
        if msg.type == 'note_on' and msg.velocity > 0:
            key = (abs_time, msg.note)
            if key not in track6_note_times:
                filtered_track5.append((abs_time, msg))
        else:
            filtered_track5.append((abs_time, msg))
    
    # Combine both tracks
    combined = filtered_track5 + track6_abs
    
    # Sort by absolute time
    combined.sort(key=lambda x: x[0])
    
    # Convert back to delta times
    result = []
    last_time = 0
    for abs_time, msg in combined:
        delta = abs_time - last_time
        msg.time = delta
        result.append(msg)
        last_time = abs_time
    
    return result

def combine_midi_files(folder_path, bpm, delete_individual=False):
    """
    Combine 6 MIDI files into one Type 1 MIDI file.
    """
    # First, read one of the source files to get the ticks_per_beat
    first_file = MidiFile(os.path.join(folder_path, "1.mid"))
    ticks_per_beat = first_file.ticks_per_beat
    
    # Create new MIDI file (Type 1) with same timing resolution
    output_midi = MidiFile(type=1, ticks_per_beat=ticks_per_beat)
    
    # Create tempo track (Track 0)
    tempo_track = MidiTrack()
    output_midi.tracks.append(tempo_track)
    
    # Set tempo (BPM)
    tempo = bpm2tempo(bpm)
    tempo_track.append(MetaMessage('set_tempo', tempo=tempo, time=0))
    tempo_track.append(MetaMessage('end_of_track', time=0))
    
    # Keep track of files to delete
    files_to_delete = []
    
    # Load and process files 1-4 (Channels 1-4)
    for i in range(1, 5):
        filename = os.path.join(folder_path, f"{i}.mid")
        if not os.path.exists(filename):
            raise FileNotFoundError(f"File {i}.mid not found in folder")
        
        files_to_delete.append(filename)
        midi_file = MidiFile(filename)
        new_track = MidiTrack()
        output_midi.tracks.append(new_track)
        
        # Copy all messages and set to appropriate channel
        for track in midi_file.tracks:
            for msg in track:
                if msg.is_meta:
                    if msg.type != 'end_of_track' and msg.type != 'set_tempo':
                        new_track.append(msg.copy())
                else:
                    # Set channel (0-indexed, so channel 1 = 0)
                    new_msg = msg.copy(channel=i-1)
                    new_track.append(new_msg)
        
        new_track.append(MetaMessage('end_of_track', time=0))
    
    # Load files 5 and 6 (both Channel 10 - drums)
    track5_msgs = []
    track6_msgs = []
    
    for i, msg_list in [(5, track5_msgs), (6, track6_msgs)]:
        filename = os.path.join(folder_path, f"{i}.mid")
        if not os.path.exists(filename):
            raise FileNotFoundError(f"File {i}.mid not found in folder")
        
        files_to_delete.append(filename)
        midi_file = MidiFile(filename)
        for track in midi_file.tracks:
            for msg in track:
                if not msg.is_meta or (msg.type != 'end_of_track' and msg.type != 'set_tempo'):
                    if msg.is_meta:
                        msg_list.append(msg.copy())
                    else:
                        # Set to channel 10 (9 in 0-indexed)
                        msg_list.append(msg.copy(channel=9))
    
    # Merge drum tracks with priority to track 6
    merged_drums = merge_drum_tracks(track5_msgs, track6_msgs)
    
    # Create the merged drum track
    drum_track = MidiTrack()
    output_midi.tracks.append(drum_track)
    for msg in merged_drums:
        drum_track.append(msg)
    drum_track.append(MetaMessage('end_of_track', time=0))
    
    # Delete individual files if requested
    if delete_individual:
        for file_path in files_to_delete:
            try:
                os.remove(file_path)
            except Exception as e:
                print(f"Warning: Could not delete {file_path}: {e}")
    
    return output_midi

class AbletonExporter:
    """Handle exporting MIDI clips from Ableton Live"""
    
    def __init__(self):
        self.set = None
        
    def connect(self):
        """Connect to Ableton Live"""
        if not PYLIVE_AVAILABLE:
            raise ImportError("pylive is not installed. Install with: pip install pylive")
        
        try:
            self.set = live.Set()
            return True
        except Exception as e:
            raise ConnectionError(f"Could not connect to Ableton Live: {e}")
    
    def export_scene_clips(self, scene_index, output_folder):
        """
        Export all MIDI clips from a specific scene to numbered files.
        Returns list of exported file paths.
        """
        if not self.set:
            self.connect()
        
        # Get all tracks
        tracks = self.set.tracks
        
        exported_files = []
        track_number = 1
        
        for track in tracks:
            # Check if track has clips
            if not hasattr(track, 'clips') or len(track.clips) <= scene_index:
                continue
            
            clip = track.clips[scene_index]
            
            # Check if it's a MIDI clip and has content
            if hasattr(clip, 'export_midi'):
                output_path = os.path.join(output_folder, f"{track_number}.mid")
                
                try:
                    # Export the MIDI clip
                    clip.export_midi(output_path)
                    exported_files.append(output_path)
                    track_number += 1
                except Exception as e:
                    print(f"Warning: Could not export track {track.name}: {e}")
        
        return exported_files

class MidiCombinerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Ableton Scene MIDI Exporter & Combiner")
        self.root.geometry("550x400")
        
        # Initialize Ableton exporter
        self.ableton_exporter = AbletonExporter() if PYLIVE_AVAILABLE else None
        
        # Setup main interface
        self.setup_interface()
        
    def setup_interface(self):
        """Setup the main interface"""
        if not PYLIVE_AVAILABLE:
            tk.Label(self.root, 
                    text="pylive is not installed.\n\nInstall with: pip install pylive\n\nThen restart the application.",
                    fg="red", font=("Arial", 12)).pack(pady=50)
            return
        
        tk.Label(self.root, 
                text="Export MIDI clips from an Ableton Live scene",
                font=("Arial", 12, "bold")).pack(pady=15)
        
        # Output folder selection
        folder_frame = tk.Frame(self.root)
        folder_frame.pack(pady=10)
        
        tk.Label(folder_frame, text="Output Folder:").pack(side=tk.LEFT, padx=5)
        self.output_folder = tk.StringVar()
        tk.Entry(folder_frame, textvariable=self.output_folder, width=30).pack(side=tk.LEFT, padx=5)
        tk.Button(folder_frame, text="Browse", command=self.browse_folder).pack(side=tk.LEFT)
        
        # Scene selection
        scene_frame = tk.Frame(self.root)
        scene_frame.pack(pady=10)
        
        tk.Label(scene_frame, text="Scene Number:").pack(side=tk.LEFT, padx=5)
        self.scene_var = tk.StringVar(value="1")
        tk.Spinbox(scene_frame, from_=1, to=999, textvariable=self.scene_var, width=10).pack(side=tk.LEFT)
        
        # Connection status
        self.connection_label = tk.Label(self.root, text="Not connected to Ableton", fg="red")
        self.connection_label.pack(pady=5)
        
        tk.Button(self.root, text="Test Connection", 
                 command=self.test_ableton_connection).pack(pady=5)
        
        # Name input
        name_frame = tk.Frame(self.root)
        name_frame.pack(pady=10)
        
        tk.Label(name_frame, text="File Name (8 char):").pack(side=tk.LEFT, padx=5)
        self.name_var = tk.StringVar()
        
        name_entry = tk.Entry(name_frame, textvariable=self.name_var, width=10)
        name_entry.pack(side=tk.LEFT)
        
        # Add character limit
        def limit_chars(*args):
            value = self.name_var.get()
            if len(value) > 8:
                self.name_var.set(value[:8])
        self.name_var.trace('w', limit_chars)
        
        # BPM input
        bpm_frame = tk.Frame(self.root)
        bpm_frame.pack(pady=10)
        
        tk.Label(bpm_frame, text="BPM:").pack(side=tk.LEFT, padx=5)
        self.bpm_var = tk.StringVar(value="120")
        tk.Entry(bpm_frame, textvariable=self.bpm_var, width=10).pack(side=tk.LEFT)
        
        # Delete individual files checkbox
        self.delete_var = tk.BooleanVar(value=True)
        tk.Checkbutton(self.root, text="Delete individual files after combining", 
                      variable=self.delete_var).pack(pady=5)
        
        # Export and combine button
        tk.Button(self.root, text="Export Scene & Combine", 
                 command=self.export_and_combine,
                 bg="#2196F3", fg="white", font=("Arial", 12, "bold")).pack(pady=20)
    
    def browse_folder(self):
        """Browse for output folder"""
        folder = filedialog.askdirectory(title="Select Output Folder")
        if folder:
            self.output_folder.set(folder)
    
    def test_ableton_connection(self):
        """Test connection to Ableton Live"""
        try:
            self.ableton_exporter.connect()
            self.connection_label.config(text="✓ Connected to Ableton Live", fg="green")
            messagebox.showinfo("Success", "Successfully connected to Ableton Live!")
        except Exception as e:
            self.connection_label.config(text="✗ Connection failed", fg="red")
            messagebox.showerror("Connection Error", str(e))
    
    def export_and_combine(self):
        """Export MIDI clips from Ableton scene and combine them"""
        # Check output folder
        output_folder = self.output_folder.get().strip()
        if not output_folder:
            messagebox.showerror("Error", "Please select an output folder")
            return
        
        if not os.path.exists(output_folder):
            messagebox.showerror("Error", "Output folder does not exist")
            return
        
        try:
            scene_num = int(self.scene_var.get())
            if scene_num < 1:
                raise ValueError("Scene number must be 1 or greater")
            scene_index = scene_num - 1  # Convert to 0-indexed
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid scene number: {e}")
            return
        
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("Error", "Please enter a file name")
            return
        
        name = "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip()
        
        try:
            bpm = float(self.bpm_var.get())
            if bpm <= 0:
                raise ValueError("BPM must be positive")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid BPM")
            return
        
        # Create temporary directory for exports
        temp_dir = tempfile.mkdtemp(prefix="ableton_midi_")
        
        try:
            # Export clips from Ableton
            self.connection_label.config(text="Exporting from Ableton...", fg="blue")
            self.root.update()
            
            exported_files = self.ableton_exporter.export_scene_clips(scene_index, temp_dir)
            
            if not exported_files:
                messagebox.showerror("Error", 
                                    f"No MIDI clips found in scene {scene_num}")
                return
            
            if len(exported_files) != 6:
                response = messagebox.askyesno("Warning", 
                    f"Found {len(exported_files)} MIDI clips, but expected 6.\n"
                    f"Do you want to continue anyway?")
                if not response:
                    return
            
            # Combine the files
            self.connection_label.config(text="Combining MIDI files...", fg="blue")
            self.root.update()
            
            output_midi = combine_midi_files(temp_dir, bpm, 
                                            delete_individual=self.delete_var.get())
            
            # Save output file to selected folder
            bpm_int = int(bpm)
            output_filename = f"{name}_{bpm_int}.mid"
            output_path = os.path.join(output_folder, output_filename)
            
            output_midi.save(output_path)
            self.connection_label.config(text="✓ Export complete!", fg="green")
            
            messagebox.showinfo("Success", 
                f"Scene {scene_num} exported and combined successfully!\n"
                f"Saved as: {output_filename}\n"
                f"Location: {output_folder}\n\n"
                f"Tracks exported: {len(exported_files)}\n"
                f"BPM: {bpm}")
            
        except Exception as e:
            self.connection_label.config(text="✗ Export failed", fg="red")
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
        
        finally:
            # Clean up temporary directory
            try:
                shutil.rmtree(temp_dir)
            except Exception as e:
                print(f"Warning: Could not remove temp directory: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MidiCombinerGUI(root)
    root.mainloop()
