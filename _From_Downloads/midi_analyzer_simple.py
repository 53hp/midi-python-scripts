import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog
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
        main_frame.rowconfigure(2, weight=1)
        
        # Title
        title_label = ttk.Label(
            main_frame, 
            text="MIDI File Analyzer",
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, pady=(0, 10))
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=1, column=0, pady=10)
        
        # Browse button
        self.browse_button = ttk.Button(
            button_frame,
            text="Select MIDI File",
            command=self.browse_file,
            width=20
        )
        self.browse_button.pack(side=tk.LEFT, padx=5)
        
        # Clear button
        self.clear_button = ttk.Button(
            button_frame,
            text="Clear Results",
            command=self.clear_results,
            width=15
        )
        self.clear_button.pack(side=tk.LEFT, padx=5)
        
        # Current file label
        self.file_label = ttk.Label(
            main_frame,
            text="No file loaded",
            foreground="gray"
        )
        self.file_label.grid(row=2, column=0, pady=(0, 5))
        
        # Results text area
        self.results_text = scrolledtext.ScrolledText(
            main_frame,
            width=80,
            height=30,
            wrap=tk.WORD,
            font=("Courier", 10)
        )
        self.results_text.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Add some initial help text
        self.show_help()
        
    def show_help(self):
        help_text = """Welcome to MIDI File Analyzer!

Click 'Select MIDI File' to choose a MIDI file to analyze.

This tool will show you:
• MIDI file type and format information
• BPM/Tempo
• All channels used in the file
• Number of events per channel
• Note ranges for each channel
• Automatic identification of drums and bass channels
• Instrument/program information

Ready to analyze a MIDI file!"""
        self.results_text.insert(tk.END, help_text)
    
    def clear_results(self):
        self.results_text.delete(1.0, tk.END)
        self.file_label.config(text="No file loaded")
        self.show_help()
    
    def browse_file(self):
        filename = filedialog.askopenfilename(
            title="Select MIDI file",
            filetypes=[
                ("MIDI files", "*.mid *.midi"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.analyze_midi(filename)
    
    def analyze_midi(self, filepath):
        """Analyze the MIDI file and display results"""
        self.results_text.delete(1.0, tk.END)
        self.file_label.config(text=f"Analyzing: {os.path.basename(filepath)}")
        self.root.update()
        
        try:
            # Load MIDI file
            mid = mido.MidiFile(filepath)
            
            # Display basic info
            self.print_result(f"{'='*60}")
            self.print_result(f"MIDI FILE ANALYSIS")
            self.print_result(f"{'='*60}")
            self.print_result(f"File: {os.path.basename(filepath)}")
            self.print_result(f"Full Path: {filepath}")
            self.print_result(f"MIDI Type: {mid.type}")
            self.print_result(f"Number of Tracks: {len(mid.tracks)}")
            self.print_result(f"Ticks per Beat: {mid.ticks_per_beat}")
            
            # Calculate BPM
            bpm = self.find_bpm(mid)
            if bpm:
                self.print_result(f"BPM (Tempo): {bpm:.2f}")
            else:
                self.print_result("BPM: Not found in file (default would be 120)")
            
            # Calculate length
            length = mid.length
            self.print_result(f"Length: {length:.2f} seconds ({length/60:.2f} minutes)")
            
            self.print_result(f"\n{'='*60}")
            self.print_result("CHANNEL ANALYSIS")
            self.print_result(f"{'='*60}\n")
            
            # Analyze channels
            channel_data = self.analyze_channels(mid)
            
            # Display channel information
            drum_channel = None
            bass_channel = None
            
            for channel, data in sorted(channel_data.items()):
                self.print_result(f"Channel {channel} (MIDI Channel {channel + 1}):")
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
                        self.print_result(f"  >>> DRUMS (Standard MIDI Channel 10) <<<")
                    
                    # Identify bass channel (low notes, typically < 60)
                    elif avg_note < 55 and not bass_channel and data['note_events'] > 10:
                        bass_channel = channel
                        self.print_result(f"  >>> Likely BASS (low note range) <<<")
                
                if data['program'] is not None:
                    program_name = self.get_program_name(data['program'])
                    self.print_result(f"  Program Change: {data['program']} ({program_name})")
                
                if data['control_changes']:
                    self.print_result(f"  Control Changes: {data['control_changes']}")
                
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
            total_events = sum(data['total_events'] for data in channel_data.values())
            total_notes = sum(data['note_events'] for data in channel_data.values())
            self.print_result(f"Total Events Across All Channels: {total_events}")
            self.print_result(f"Total Note Events: {total_notes}")
            
            self.file_label.config(text=f"Loaded: {os.path.basename(filepath)}")
            
        except Exception as e:
            self.print_result(f"Error analyzing MIDI file: {str(e)}")
            import traceback
            self.print_result(f"\nDetails:\n{traceback.format_exc()}")
            self.file_label.config(text="Error loading file")
    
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
            'program': None,
            'control_changes': 0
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
                    
                    elif msg.type == 'control_change':
                        channel_data[channel]['control_changes'] += 1
        
        return channel_data
    
    def get_program_name(self, program):
        """Get the General MIDI program name"""
        gm_programs = [
            "Acoustic Grand Piano", "Bright Acoustic Piano", "Electric Grand Piano", "Honky-tonk Piano",
            "Electric Piano 1", "Electric Piano 2", "Harpsichord", "Clavi",
            "Celesta", "Glockenspiel", "Music Box", "Vibraphone",
            "Marimba", "Xylophone", "Tubular Bells", "Dulcimer",
            "Drawbar Organ", "Percussive Organ", "Rock Organ", "Church Organ",
            "Reed Organ", "Accordion", "Harmonica", "Tango Accordion",
            "Acoustic Guitar (nylon)", "Acoustic Guitar (steel)", "Electric Guitar (jazz)", "Electric Guitar (clean)",
            "Electric Guitar (muted)", "Overdriven Guitar", "Distortion Guitar", "Guitar harmonics",
            "Acoustic Bass", "Electric Bass (finger)", "Electric Bass (pick)", "Fretless Bass",
            "Slap Bass 1", "Slap Bass 2", "Synth Bass 1", "Synth Bass 2",
            "Violin", "Viola", "Cello", "Contrabass",
            "Tremolo Strings", "Pizzicato Strings", "Orchestral Harp", "Timpani",
            "String Ensemble 1", "String Ensemble 2", "SynthStrings 1", "SynthStrings 2",
            "Choir Aahs", "Voice Oohs", "Synth Voice", "Orchestra Hit",
            "Trumpet", "Trombone", "Tuba", "Muted Trumpet",
            "French Horn", "Brass Section", "SynthBrass 1", "SynthBrass 2",
            "Soprano Sax", "Alto Sax", "Tenor Sax", "Baritone Sax",
            "Oboe", "English Horn", "Bassoon", "Clarinet",
            "Piccolo", "Flute", "Recorder", "Pan Flute",
            "Blown Bottle", "Shakuhachi", "Whistle", "Ocarina",
            "Lead 1 (square)", "Lead 2 (sawtooth)", "Lead 3 (calliope)", "Lead 4 (chiff)",
            "Lead 5 (charang)", "Lead 6 (voice)", "Lead 7 (fifths)", "Lead 8 (bass + lead)",
            "Pad 1 (new age)", "Pad 2 (warm)", "Pad 3 (polysynth)", "Pad 4 (choir)",
            "Pad 5 (bowed)", "Pad 6 (metallic)", "Pad 7 (halo)", "Pad 8 (sweep)",
            "FX 1 (rain)", "FX 2 (soundtrack)", "FX 3 (crystal)", "FX 4 (atmosphere)",
            "FX 5 (brightness)", "FX 6 (goblins)", "FX 7 (echoes)", "FX 8 (sci-fi)",
            "Sitar", "Banjo", "Shamisen", "Koto",
            "Kalimba", "Bag pipe", "Fiddle", "Shanai",
            "Tinkle Bell", "Agogo", "Steel Drums", "Woodblock",
            "Taiko Drum", "Melodic Tom", "Synth Drum", "Reverse Cymbal",
            "Guitar Fret Noise", "Breath Noise", "Seashore", "Bird Tweet",
            "Telephone Ring", "Helicopter", "Applause", "Gunshot"
        ]
        
        if 0 <= program < len(gm_programs):
            return gm_programs[program]
        return "Unknown"
    
    def print_result(self, text):
        """Print text to the results area"""
        self.results_text.insert(tk.END, text + "\n")
        self.results_text.see(tk.END)

def main():
    root = tk.Tk()
    app = MIDIAnalyzerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
