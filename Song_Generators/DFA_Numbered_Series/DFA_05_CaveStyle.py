from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_cavern_style(output_file: str, length_minutes: float = 8.0, root_note: int = 48):
    # Initialize with exactly 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = 116
    
    # Initialize all 4 tracks properly
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with proper program changes
    midi.addProgramChange(0, 0, 0, 81)    # Track 0: Arp (Device ch 1)
    midi.addProgramChange(1, 1, 0, 80)    # Track 1: Bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 91)    # Track 2: Pads (Device ch 3)
    # Track 3: Drums (Device ch 10)
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # The iconic bassline
    bass_pattern = [
        0, 0, -5, 0, 0, -5, 0, -5,
        0, 0, -5, 0, 0, -5, -7, -5
    ]
    
    # Complementary arp pattern
    arp_pattern = [
        7, 0, 4, 0, 7, 4, 0, 4,
        7, 0, 4, 0, 7, 4, 0, 4
    ]
    
    # Percussion patterns
    hihat_pattern = [1] * 16
    cowbell_pattern = [1 if i % 4 == 0 else 0 for i in range(16)]
    
    def get_vol(pos, start=0, end=127):
        return int(start + (pos * (end - start)))
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # Bass (always present)
            midi.addNote(1, 1, root_note + bass_pattern[step], beat_time, 0.3, 100)
            
            # Basic drums
            if step % 4 == 0:  # Kick
                midi.addNote(3, 9, 36, beat_time, 0.2, 100)
            
            # Hi-hats
            midi.addNote(3, 9, 42, beat_time, 0.2, 80)
            
            # Snare on 2 and 4
            if step in [4, 12]:
                midi.addNote(3, 9, 38, beat_time, 0.2, 90)
            
            # Arp (after intro)
            if position > 0.2:
                midi.addNote(0, 0, root_note + arp_pattern[step], beat_time, 0.2, 85)
            
            # Cowbell pattern
            if cowbell_pattern[step] and position > 0.1:
                midi.addNote(3, 9, 56, beat_time, 0.2, 90)
            
            # Add some pad chords
            if position > 0.4 and step == 0 and bar % 4 == 0:
                for note in [0, 4, 7]:
                    midi.addNote(2, 2, root_note + note + 24, time, 4.0, 70)
    
    # Write file
    try:
        os.makedirs("output/disco", exist_ok=True)
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        print(f"Successfully created: {output_file}")
    except Exception as e:
        print(f"Error writing file: {str(e)}")

def generate_tracks(num_tracks: int = 3):
    root_note_options = [36, 38, 40, 41]  # Lower octave for Cavern style
    
    note_names = {
        36: 'C2', 
        38: 'D2',
        40: 'E2',
        41: 'F2'
    }
    
    for i in range(num_tracks):
        root = random.choice(root_note_options)
        key_name = note_names[root]
        now = datetime.now()
        filename = f"output/disco/CAVERN_STYLE_{i+1:03d}_BPM116_{key_name}_{now.month:02d}{now.day:02d}.mid"
        create_cavern_style(filename, length_minutes=8.0, root_note=root)

if __name__ == "__main__":
    generate_tracks(3)