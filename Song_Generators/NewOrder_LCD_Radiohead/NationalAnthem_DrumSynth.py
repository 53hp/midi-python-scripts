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
        'Dm': 62,    # D minor - original key
        'Em': 64,    # E minor
        'Cm': 60,    # C minor
        'Fm': 65,    # F minor
        'Gm': 67     # G minor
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
    
    # National Anthem progression - repetitive bassline-driven
    chord_progression = [
        (-3, -3, -3, -3),  # Dm
        (-3, -3, -3, -3),  # Dm
        (-3, -3, -3, -3),  # Dm
        (-3, -3, -3, -3)   # Dm
    ] * 4
    
    root_note = random.choice(list(Keys.NOTES.values()))
    
    # Track 1: Atmospheric Pads
    time = 0
    max_time = bars * 4.0
    
    while time < max_time:
        bar = int(time / 4)
        if bar < len(chord_progression):
            base_note = root_note + chord_progression[bar][0]
            velocity = clamp_velocity(random.randint(70, 85))
            
            # Dense minor chord voicing
            intervals = (0, 3, 7, 10, 14)  # minor 9th
            for interval in intervals:
                midi.addNote(0, 0, base_note + interval, time, 3.8, velocity)
        time += 4

    # Track 2: Iconic Bass Riff
    time = 0
    bass_pattern = [0, 3, 5, 3, 0, -2, 0, 3]  # The distinctive bassline
    
    while time < max_time:
        bar = int(time / 4)
        if bar < len(chord_progression):
            eighth_pos = int((time % 4.0) * 2)
            root = chord_progression[bar][0]
            note = (root_note - 24) + bass_pattern[eighth_pos] + root
            velocity = clamp_velocity(random.randint(100, 115))
            midi.addNote(1, 1, note, time, 0.45, velocity)
        time += 0.5

    # Track 3: Synth Line
    time = 0
    synth_pattern = [0, 7, 3, 10, 7, 3, 12, 7]
    
    while time < max_time:
        bar = int(time / 4)
        if bar < len(chord_progression):
            eighth_pos = int((time % 4.0) * 2)
            root = chord_progression[bar][0]
            if random.random() < 0.8:  # Add some randomness
                note = (root_note - 12) + synth_pattern[eighth_pos] + root
                velocity = clamp_velocity(random.randint(75, 90))
                midi.addNote(2, 2, note, time, 0.4, velocity)
        time += 0.5

    # Track 4: Drums
    time = 0
    while time < max_time:
        beat = int(time % 4)
        
        # Kick on 1 and 3
        if beat in [0, 2]:
            midi.addNote(3, 9, DrumConfig.KICK, time, 0.5, 110)
        
        # Snare on 2 and 4
        if beat in [1, 3]:
            midi.addNote(3, 9, DrumConfig.SNARE, time, 0.5, 100)
        
        # Busy hi-hat pattern
        for sixteenth in range(4):
            hat_time = time + (sixteenth * 0.25)
            hat_vel = clamp_velocity(random.randint(70, 85))
            if sixteenth % 2 == 0:
                hat_vel += 10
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
    output_dir = "output/nationalanthem"
    os.makedirs(output_dir, exist_ok=True)
    
    for i in range(num_patterns):
        now = datetime.now()
        filename = os.path.join(output_dir, 
            f"nationalanthem_{i+1:03d}_{now.strftime('%m%d_%H%M')}.mid")
        create_pattern(filename)

if __name__ == "__main__":
    generate_patterns()