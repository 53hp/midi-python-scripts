from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_electronic_disco_style(output_file: str, length_minutes: float = 8.0, root_note: int = 48):
    midi = MIDIFile(4)
    tempo = 125
    midi.addTempo(0, 0, tempo)
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # Channel mapping
    midi.addProgramChange(0, 0, 0, 81)    # Arp: Code ch 0 = Device ch 1
    midi.addProgramChange(1, 1, 0, 80)    # Bass: Code ch 1 = Device ch 2
    midi.addProgramChange(2, 2, 0, 91)    # Pads: Code ch 2 = Device ch 3
    
    # Main synth pattern 
    arp_pattern = [
        0, 4, 7, 4, 0, 4, 7, 4,
        -2, 2, 5, 2, -2, 2, 5, 2
    ]
    
    # Strong electronic bassline
    bass_pattern = [
        0, -999, 0, 0, -5, -999, -5, -5,
        -7, -999, -7, -7, -12, -5, -7, 0
    ]
    
    # New pad progressions - more electronic/dramatic
    pad_progressions = [
        [0, 4, 7, 11],     # maj7
        [-2, 2, 5, 9],     # min7
        [-5, -1, 2, 7],    # suspended tension
        [0, 4, 7, 14]      # extended major
    ]
    
    # Hi-hat pattern
    hihat2_pattern = [
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7,
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7
    ]
    
    def get_vol(pos, start=0, end=127):
        return int(start + (pos * (end - start)))
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        
        # Pads come in later with progression
        if position > 0.6 and bar % 4 == 0:  # Starts at 60% through
            progression_index = int((position * 8)) % len(pad_progressions)
            current_pad = pad_progressions[progression_index]
            
            # Fade in the pads
            vol = get_vol(position - 0.6, 40, 75)  # Smoother volume range
            
            # Add slight timing variations for more organic feel
            for note in current_pad:
                offset = random.uniform(0, 0.1)
                midi.addNote(2, 2, root_note + note + 24, time + offset, 6.0, vol)
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # Drums from the start
            if step % 4 == 0:  # Kick
                vol = get_vol(position, 100, 120)
                midi.addNote(3, 9, 36, beat_time, 0.2, vol)
            
            # Hi-hats
            midi.addNote(3, 9, 42, beat_time, 0.2, 80 + (step % 2) * 20)
            
            if hihat2_pattern[step] > 0:
                vol = int(hihat2_pattern[step] * 90)
                midi.addNote(3, 9, 44, beat_time + 0.02, 0.2, vol)
            
            # Snare on 2 and 4
            if step in [4, 12]:
                midi.addNote(3, 9, 38, beat_time, 0.2, 90)
            
            # Bass starts immediately
            if position > 0.0:
                if bass_pattern[step] != -999:
                    vol = get_vol(position, 90, 115)
                    midi.addNote(1, 1, root_note + bass_pattern[step], beat_time, 0.2, vol)
            
            # Main synth pattern
            if position > 0.1:
                vol = get_vol(position, 70, 100)
                midi.addNote(0, 0, root_note + arp_pattern[step], beat_time, 0.2, vol)
            
            # Filter sweep sections
            if 0.4 < position < 0.5:
                vol = int(40 + abs(math.sin(beat_time * 0.5)) * 60)
                if arp_pattern[step] != -999:
                    midi.addNote(0, 0, root_note + arp_pattern[step], beat_time, 0.2, vol)
            
            # Breakdown section with sparse elements
            if 0.5 < position < 0.6:
                if step % 8 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.2, 70)
                if bass_pattern[step] != -999:
                    midi.addNote(1, 1, root_note + bass_pattern[step], beat_time, 0.2, 80)
            
            # Full intensity finale
            if position > 0.8:
                if arp_pattern[step] != -999:
                    vol = get_vol(position, 100, 127)
                    midi.addNote(0, 0, root_note + arp_pattern[step], beat_time, 0.2, vol)
                    if step % 4 == 0:  # Octave variations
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
        filename = f"output/disco/ELECTRONIC_DISCO_{i+1:03d}_BPM125_{key_name}_{now.month:02d}{now.day:02d}.mid"
        create_electronic_disco_style(filename, length_minutes=8.0, root_note=root)
        print(f"Created electronic disco style track {i+1} in {key_name}")

if __name__ == "__main__":
    generate_tracks(3)