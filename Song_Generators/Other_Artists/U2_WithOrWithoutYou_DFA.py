from midiutil import MIDIFile
import random
from datetime import datetime
import os
from dataclasses import dataclass

@dataclass
class DrumConfig:
    KICK: int = 36
    SNARE: int = 38
    HIHAT1: int = 42
    HIHAT2: int = 46
    CRASH: int = 49

class Keys:
    NOTES = {
        'C': 60, 'G': 67, 'Em': 64, 'D': 62,
        'F#': 66, 'Ab': 68, 'Bb': 70
    }

def clamp_velocity(velocity: int) -> int:
    return max(0, min(127, velocity))

def debug_print(message: str):
    now = datetime.now()
    timestamp = now.strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")

def create_pattern(output_file: str, bars: int = 16):
    debug_print(f"Creating pattern: {output_file}")
    midi = MIDIFile(4, file_format=1)
    tempo = 128
    
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # D major progression like the original
    chord_progression = [(2, 9, 4, 7)]  # D, A, Em, G
    
    # Extended major/minor voicings
    chord_intervals = [
        (0, 4, 7),      # Basic triad
        (0, 4, 7, 11),  # Major 7th
    ]
    
    root_note = random.choice(list(Keys.NOTES.values()))
    current_voicing = random.choice(chord_intervals)
    
    # Track 1: Ambient Pad Chords
    time = 0
    max_time = bars * 4.0
    
    while time < max_time:
        bar = int(time / 4)
        chord_pos = bar % 4
        base_note = root_note + chord_progression[0][chord_pos]
        
        # Long sustained chords
        for interval in current_voicing:
            velocity = clamp_velocity(random.randint(70, 85))
            midi.addNote(0, 0, base_note + interval, time, 3.8, velocity)
        time += 4

    # Track 2: Simple Bass Line
    time = 0
    bass_pattern = [0, -1, 0, -1, 0, -1, 0, -1]  # Simple pulse bass
    
    while time < max_time:
        bar = int(time / 4)
        chord_pos = bar % 4
        root = chord_progression[0][chord_pos]
        
        eighth_pos = int((time % 4.0) * 2)
        if bass_pattern[eighth_pos] >= 0:
            note = (root_note - 24) + bass_pattern[eighth_pos] + root
            velocity = clamp_velocity(random.randint(90, 105))
            midi.addNote(1, 1, note, time, 0.9, velocity)
        time += 0.5

    # Track 3: Arpeggiated Guitar
    time = 0
    arp_pattern = [0, 7, 12, 7, 0, 7, 12, 7]  # Edge's guitar pattern
    
    while time < max_time:
        bar = int(time / 4)
        chord_pos = bar % 4
        root = chord_progression[0][chord_pos]
        
        eighth_pos = int((time % 4.0) * 2)
        note = (root_note - 12) + arp_pattern[eighth_pos] + root
        velocity = clamp_velocity(random.randint(75, 90))
        midi.addNote(2, 2, note, time, 0.4, velocity)
        time += 0.5

    # Track 4: Drums (Channel 10)
    time = 0
    while time < max_time:
        beat = int(time % 4)
        
        # Kick on 1 and 3
        if beat in [0, 2]:
            midi.addNote(3, 9, DrumConfig.KICK, time, 0.5, 110)
        
        # Snare on 2 and 4
        if beat in [1, 3]:
            midi.addNote(3, 9, DrumConfig.SNARE, time, 0.5, 100)
        
        # Steady 8th note hi-hats
        for eighth in range(2):
            hat_time = time + (eighth * 0.5)
            hat_vel = clamp_velocity(random.randint(60, 75))
            midi.addNote(3, 9, DrumConfig.HIHAT1, hat_time, 0.25, hat_vel)
        
        time += 1.0

    try:
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        debug_print(f"Successfully created: {output_file}")
        return True
    except Exception as e:
        debug_print(f"Error writing file: {str(e)}")
        return False

def generate_patterns(num_patterns: int = 5):
    debug_print(f"Generating {num_patterns} patterns...")
    output_dir = "output/withorwithout"
    os.makedirs(output_dir, exist_ok=True)
    
    for i in range(num_patterns):
        now = datetime.now()
        filename = os.path.join(output_dir, 
            f"withorwithout_{i+1:03d}_{now.strftime('%m%d_%H%M')}.mid")
        create_pattern(filename)

if __name__ == "__main__":
    generate_patterns()