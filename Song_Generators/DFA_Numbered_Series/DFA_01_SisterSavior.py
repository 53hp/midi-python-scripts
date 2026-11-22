from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_sister_savior_style(output_file: str, length_minutes: float = 9.0, root_note: int = 48):
    midi = MIDIFile(4)
    tempo = 128
    midi.addTempo(0, 0, tempo)
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # Set instruments
    midi.addProgramChange(0, 0, 0, 81)  # Lead: Square wave
    midi.addProgramChange(1, 1, 0, 80)  # Bass: Sine wave
    midi.addProgramChange(2, 2, 0, 91)  # Pads
    
    # Sister Savior style patterns
    arp_pattern = [
        0, 7, -999, 7, 0, 7, -999, 7,
        0, 7, -999, 7, 0, 7, -999, 7
    ]
    
    bass_pattern = [
        0, -999, 0, -5, 0, -999, -7, -5,
        0, -999, 0, -5, 0, -7, -5, -7
    ]
    
    hihat2_pattern = [
        0.9, 0, 0.7, 0, 0.9, 0, 0.7, 0,
        0.9, 0, 0.7, 0, 0.9, 0, 0.7, 0
    ]
    
    def get_vol(pos, start=0, end=127):
        return int(start + (pos * (end - start)))
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # Drums from the very start
            # Kick
            if step % 4 == 0:
                vol = get_vol(position, 90, 110)
                midi.addNote(3, 9, 36, beat_time, 0.2, vol)
            
            # Main hi-hat
            midi.addNote(3, 9, 42, beat_time, 0.2, 70 + (step % 2) * 20)
            
            # Second hi-hat immediate
            if hihat2_pattern[step] > 0:
                vol = int(hihat2_pattern[step] * 90)
                midi.addNote(3, 9, 44, beat_time + 0.02, 0.2, vol)
            
            # Snare builds up gradually
            if step in [4, 12] and position > 0.1:
                vol = get_vol(position, 70, 90)
                midi.addNote(3, 9, 38, beat_time, 0.2, vol)
            
            # Bass comes in early
            if position > 0.05:
                if bass_pattern[step] != -999:
                    vol = get_vol(position, 90, 120)
                    midi.addNote(1, 1, root_note + bass_pattern[step], beat_time, 0.2, vol)
            
            # Arp comes in and out
            if (0.20 < position < 0.5) or (0.6 < position < 0.85):
                if arp_pattern[step] != -999:
                    vol = get_vol(position, 60, 90)
                    midi.addNote(0, 0, root_note + arp_pattern[step], beat_time, 0.2, vol)
            
            # Atmospheric pads
            if ((0.4 < position < 0.5) or (0.75 < position < 0.85)) and bar % 8 == 0 and step == 0:
                for note in [0, 7, 12]:
                    midi.addNote(2, 2, root_note + note + 12, beat_time, 8.0, 60)
            
            # Breakdown section
            if 0.5 < position < 0.7:
                if bass_pattern[step] != -999:
                    vol = get_vol(position, 70, 90)
                    midi.addNote(1, 1, root_note + bass_pattern[step], beat_time, 0.2, vol)
            
            # Final build
            if position > 0.85:
                if bass_pattern[step] != -999:
                    vol = get_vol(position, 100, 127)
                    midi.addNote(1, 1, root_note + bass_pattern[step], beat_time, 0.2, vol)
                if arp_pattern[step] != -999:
                    vol = get_vol(position, 70, 100)
                    midi.addNote(0, 0, root_note + arp_pattern[step], beat_time, 0.2, vol)
    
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
        filename = f"output/disco/SISTER_SAVIOR_{i+1:03d}_BPM128_{key_name}_{now.month:02d}{now.day:02d}.mid"
        create_sister_savior_style(filename, length_minutes=9.0, root_note=root)
        print(f"Created Sister Savior style track {i+1} in {key_name}")

if __name__ == "__main__":
    generate_tracks(3)