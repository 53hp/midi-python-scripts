from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_beat_connection_style(output_file: str, length_minutes: float = 9.0, root_note: int = 48):
    midi = MIDIFile(4)  # 4 tracks
    tempo = 128
    midi.addTempo(0, 0, tempo)
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # Set instruments with correct device channel mapping
    midi.addProgramChange(0, 0, 0, 81)    # Arp: Code ch 0 = Device ch 1
    midi.addProgramChange(1, 1, 0, 80)    # Bass: Code ch 1 = Device ch 2
    midi.addProgramChange(2, 2, 0, 91)    # Pads: Code ch 2 = Device ch 3
    # Drums: Code ch 9 = Device ch 10
    
    # Beat Connection's bouncy arp pattern
    arp_pattern = [
        0, 4, 7, 4, 7, 12, 7, 4,
        0, 4, 7, 4, 7, 12, 7, 4
    ]
    
    # Driving disco bass pattern
    bass_pattern = [
        0, 0, -5, 0, 0, 0, -7, -5,
        0, 0, -5, 0, 0, -7, -5, -7
    ]
    
    # Classic disco hi-hat pattern
    hihat2_pattern = [
        1.0, 0.5, 0.8, 0.5, 1.0, 0.5, 0.8, 0.5,
        1.0, 0.5, 0.8, 0.5, 1.0, 0.5, 0.8, 0.5
    ]
    
    def get_vol(pos, start=0, end=127):
        return int(start + (pos * (end - start)))
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # Drums from the start (Channel 9 = Device 10)
            if step % 4 == 0:  # Kick
                vol = get_vol(position, 100, 120)
                midi.addNote(3, 9, 36, beat_time, 0.2, vol)
            
            # Main hi-hat
            midi.addNote(3, 9, 42, beat_time, 0.2, 80 + (step % 2) * 20)
            
            # Second hi-hat
            if hihat2_pattern[step] > 0:
                vol = int(hihat2_pattern[step] * 90)
                midi.addNote(3, 9, 44, beat_time + 0.02, 0.2, vol)
            
            # Snare with ghost notes
            if step in [4, 12]:
                midi.addNote(3, 9, 38, beat_time, 0.2, 90)
            elif step in [7, 15]:  # Ghost notes
                midi.addNote(3, 9, 38, beat_time, 0.2, 60)
            
            # Bass on Channel 1 (Device 2)
            if position > 0.05:
                vol = get_vol(position, 90, 115)
                midi.addNote(1, 1, root_note + bass_pattern[step], beat_time, 0.2, vol)
            
            # Arp on Channel 0 (Device 1)
            if position > 0.1 and not (0.4 < position < 0.45):
                if not (0.7 < position < 0.8):
                    vol = get_vol(position, 70, 100)
                    midi.addNote(0, 0, root_note + arp_pattern[step], beat_time, 0.2, vol)
            
            # Filtered sections
            if 0.4 < position < 0.45 or 0.7 < position < 0.8:
                if step % 4 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.2, 70)
                if hihat2_pattern[step] > 0:
                    midi.addNote(3, 9, 44, beat_time, 0.2, 50)
            
            # Pads on Channel 2 (Device 3)
            if (0.3 < position < 0.4 or 0.6 < position < 0.7) and bar % 4 == 0 and step == 0:
                for note in [0, 4, 7, 11]:
                    midi.addNote(2, 2, root_note + note + 24, beat_time, 4.0, 70)
            
            # Final section
            if position > 0.8:
                if step % 16 < 14:
                    vol = get_vol(position, 100, 127)
                    midi.addNote(0, 0, root_note + arp_pattern[step], beat_time, 0.2, vol)
                    midi.addNote(1, 1, root_note + bass_pattern[step], beat_time, 0.2, vol)
    
    os.makedirs("output/disco", exist_ok=True)
    with open(output_file, "wb") as f:
        midi.writeFile(f)

def generate_tracks(num_tracks: int = 3):
    root_note_options = [48, 50, 51, 53, 55, 56, 58, 60]
    
    note_names = {
        48: 'C3', 50: 'D3', 51: 'Ds3', 53: 'F3',
        55: 'G3', 56: 'Gs3', 58: 'As3', 60: 'C4'
    }
    
    for i in range(num_tracks):
        root = random.choice(root_note_options)
        key_name = note_names[root]
        now = datetime.now()
        filename = f"output/disco/BEAT_CONNECTION_{i+1:03d}_BPM128_{key_name}_{now.month:02d}{now.day:02d}.mid"
        create_beat_connection_style(filename, length_minutes=9.0, root_note=root)
        print(f"Created Beat Connection style track {i+1} in {key_name}")

if __name__ == "__main__":
    generate_tracks(3)