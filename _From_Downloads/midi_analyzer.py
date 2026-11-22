import tkinter as tk
from tkinter import ttk, scrolledtext
from tkinterdnd2 import DND_FILES, TkinterDnD
import mido
from collections import defaultdict
import os

class MIDIAnalyzerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("MIDI File Analyzer")
        self.root.geometry("800x600")
        
        # Create main frame
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Drop zone
        self.drop_label = ttk.Label(
            main_frame, 
            text="Drop MIDI file here\nor click to browse",
            relief="solid",
            padding=20,
            anchor="center",
            font=("Arial", 12)
        )
        self.drop_label.grid(row=0, column=0, pady=10, sticky=(tk.W, tk.E))
        
        # Register drop target
        self.drop_label.drop_target_register(DND_FILES)
        self.drop_label.dnd_bind('<<Drop>>', self.drop)
        self.drop_label.bind('<Button-1>', self.browse_file)
        
        # Results text area
        self.results_text = scrolledtext.ScrolledText(
            main_frame,
            width=80,
            height=30,
            wrap=tk.WORD,
            font=("Courier", 10)
        )
        self.results_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
    def browse_file(self, event=None):
        from tkinter import filedialog
        filename = filedialog.askopenfilename(
            title="Select MIDI file",
            filetypes=[("MIDI files", "*.mid *.midi"), ("All files", "*.*")]
        )
        if filename:
            self.analyze_midi(filename)
    
    def drop(self, event):
        # Get the dropped file path
        files = self.root.tk.splitlist(event.data)
        if files:
            filename = files[0].strip('{}')  # Remove curly braces if present
            self.analyze_midi(filename)
    
    def analyze_midi(self, filepath):
        """Analyze the MIDI file and display results"""
        self.results_text.delete(1.0, tk.END)
        
        try:
            # Load MIDI file
            mid = mido.MidiFile(filepath)
            
            # Display basic info
            self.print_result(f"{'='*60}")
            self.print_result(f"MIDI FILE ANALYSIS")
            self.print_result(f"{'='*60}")
            self.print_result(f"File: {os.path.basename(filepath)}")
            self.print_result(f"MIDI Type: {mid.type}")
            self.print_result(f"Number of Tracks: {len(mid.tracks)}")
            self.print_result(f"Ticks per Beat: {mid.ticks_per_beat}")
            
            # Calculate BPM
            bpm = self.find_bpm(mid)
            if bpm:
                self.print_result(f"BPM (Tempo): {bpm:.2f}")
            else:
                self.print_result("BPM: Not found (using default 120)")
            
            self.print_result(f"\n{'='*60}")
            self.print_result("CHANNEL ANALYSIS")
            self.print_result(f"{'='*60}\n")
            
            # Analyze channels
            channel_data = self.analyze_channels(mid)
            
            # Display channel information
            drum_channel = None
            bass_channel = None
            
            for channel, data in sorted(channel_data.items()):
                self.print_result(f"Channel {channel}:")
                self.print_result(f"  Total Events: {data['total_events']}")
                self.print_result(f"  Note Events: {data['note_events']}")
                
                if data['notes']:
                    avg_note = sum(data['notes']) / len(data['notes'])
                    min_note = min(data['notes'])
                    max_note = max(data['notes'])
                    self.print_result(f"  Note Range: {min_note} - {max_note} (avg: {avg_note:.1f})")
                    
                    # Identify drum channel (channel 9/10 in MIDI or very percussive)
                    if channel == 9:  # MIDI channel 10 (0-indexed as 9)
                        drum_channel = channel
                        self.print_result(f"  >>> DRUMS (Channel 10) <<<")
                    
                    # Identify bass channel (low notes, typically < 60)
                    elif avg_note < 55 and not bass_channel:
                        bass_channel = channel
                        self.print_result(f"  >>> Likely BASS <<<")
                
                if data['program']:
                    self.print_result(f"  Program/Instrument: {data['program']}")
                
                self.print_result("")
            
            # Summary
            self.print_result(f"{'='*60}")
            self.print_result("SUMMARY")
            self.print_result(f"{'='*60}")
            if drum_channel is not None:
                self.print_result(f"Drums detected on: Channel {drum_channel} (MIDI Channel {drum_channel + 1})")
            else:
                self.print_result("Drums: Not clearly identified")
            
            if bass_channel is not None:
                self.print_result(f"Bass detected on: Channel {bass_channel} (MIDI Channel {bass_channel + 1})")
            else:
                self.print_result("Bass: Not clearly identified")
            
            self.print_result(f"\nTotal Channels Used: {len(channel_data)}")
            
        except Exception as e:
            self.print_result(f"Error analyzing MIDI file: {str(e)}")
    
    def find_bpm(self, mid):
        """Find the BPM/tempo from the MIDI file"""
        for track in mid.tracks:
            for msg in track:
                if msg.type == 'set_tempo':
                    # Convert microseconds per beat to BPM
                    return mido.tempo2bpm(msg.tempo)
        return None
    
    def analyze_channels(self, mid):
        """Analyze each channel in the MIDI file"""
        channel_data = defaultdict(lambda: {
            'total_events': 0,
            'note_events': 0,
            'notes': [],
            'program': None
        })
        
        for track in mid.tracks:
            for msg in track:
                if hasattr(msg, 'channel'):
                    channel = msg.channel
                    channel_data[channel]['total_events'] += 1
                    
                    if msg.type == 'note_on' and msg.velocity > 0:
                        channel_data[channel]['note_events'] += 1
                        channel_data[channel]['notes'].append(msg.note)
                    
                    elif msg.type == 'program_change':
                        channel_data[channel]['program'] = msg.program
        
        return channel_data
    
    def print_result(self, text):
        """Print text to the results area"""
        self.results_text.insert(tk.END, text + "\n")
        self.results_text.see(tk.END)

def main():
    root = TkinterDnD.Tk()
    app = MIDIAnalyzerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
