from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math  # Added this import for math.sin()

def create_terje_style(output_file: str, length_minutes: float = 9.0, root_note: int = 48):
    midi = MIDIFile(4)
    tempo = 120  # Proper Terje cosmic disco tempo
    midi.addTempo(0, 0, tempo)
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # Channel mapping stays the same
    midi.addProgramChange(0, 0, 0, 81)    # Arp: Code ch 0 = Device ch 1
    midi.addProgramChange(1, 1, 0, 80)    # Bass: Code ch 1 = Device ch 2
    midi.addProgramChange(2, 2, 0, 91)    # Pads: Code ch 2 = Device ch 3
    
    # Hypnotic arp pattern
    arp_pattern = [
        0, 4, 7, 12, 7, 4, 0, -5,
        4, 7, 12, 7, 4, 0, -5, 4
    ]
    
    # Terje-style bassline
    bass_pattern = [
        0, -999, 0, -5, -7, -999, -5, 0,
        0, -999, 0, -5, -7, -5, -7, 0
    ]
    
    # Pad chord progressions - more varied for atmospheric effect
    pad_progressions = [
        [0, 4, 7, 11],    # Major 7th
        [0, 3, 7, 10],    # Minor 7th
        [-2, 2, 5, 9],    # Suspended variation
        [0, 4, 7, 14]     # Extended major
    ]
    
    def get_vol(pos, start=0, end=127):
        return int(start + (pos * (end - start)))
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        
        # Pad swells - more organic placement
        if bar % 8 == 0 and position > 0.2:  # Start pads after intro
            # Choose pad progression based on position in track
            pad_index = int((position * 4)) % len(pad_progressions)
            pad_chord = pad_progressions[pad_index]
            
            # Longer notes with varying velocities for movement
            base_vol = 50 + int(position * 30)
            for note in pad_chord:
                # Slight timing offsets for more organic feel
                offset = random.uniform(0, 0.1)
                midi.addNote(2, 2, root_note + note + 24, time + offset, 8.0, base_vol + random.randint(-10, 10))
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # Drums
            if step % 4 == 0:  # Kick
                vol = get_vol(position, 100, 120)
                midi.addNote(3, 9, 36, beat_time, 0.2, vol)
            
            # Hi-hats
            if step % 2 == 0:  # Main hat
                midi.addNote(3, 9, 42, beat_time, 0.2, 75 + (step % 2) * 15)
            
            if step % 4 != 0:  # Off-beat hats
                midi.addNote(3, 9, 44, beat_time + 0.03, 0.2, 70)
            
            # Bass comes in early
            if position > 0.05:
                if bass_pattern[step] != -999:
                    vol = get_vol(position, 85, 110)
                    midi.addNote(1, 1, root_note + bass_pattern[step], beat_time, 0.2, vol)
            
            # Arp with cosmic sweeps
            if position > 0.15:
                # Filter sweep effect sections
                if 0.3 < position < 0.4 or 0.6 < position < 0.7:
                    vol = int(40 + abs(math.sin(beat_time * 0.5)) * 60)
                else:
                    vol = get_vol(position, 70, 100)
                midi.addNote(0, 0, root_note + arp_pattern[step], beat_time, 0.2, vol)
            
            # Breakdown section
            if 0.5 < position < 0.6:
                if step % 8 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.2, 70)
                if step % 4 == 0 and bass_pattern[step] != -999:
                    midi.addNote(1, 1, root_note + bass_pattern[step], beat_time, 0.2, 80)
            
            # Cosmic buildup
            if position > 0.8:
                if arp_pattern[step] != -999:
                    vol = get_vol(position, 90, 127)
                    midi.addNote(0, 0, root_note + arp_pattern[step], beat_time, 0.2, vol)
                    if step % 4 == 0:
                        midi.addNote(0, 0, root_note + arp_pattern[step] + 12, beat_time, 0.2, vol - 20)
    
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
        filename = f"output/disco/ANOTHER_STATION_{i+1:03d}_BPM120_{key_name}_{now.month:02d}{now.day:02d}.mid"
        create_terje_style(filename, length_minutes=9.0, root_note=root)
        print(f"Created Another Station (Terje style) track {i+1} in {key_name}")

if __name__ == "__main__":
    generate_tracks(3)