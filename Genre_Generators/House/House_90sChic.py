from midiutil import MIDIFile
import random
from datetime import datetime
import os
from dataclasses import dataclass

@dataclass
class DrumConfig:
    KICK: int = 36
    SNARE: int = 38
    CLAP: int = 39
    HIHAT1: int = 42
    HIHAT2: int = 46
    CRASH: int = 49
    RIDE: int = 51

class Keys:
    NOTES = {
        'C': 60, 'G': 67, 'Em': 64, 'D': 62,
        'F#': 66, 'Ab': 68, 'Bb': 70
    }

def clamp_velocity(velocity: int) -> int:
    return max(0, min(127, velocity))

def create_pattern(output_file: str, bars: int = 16):
    print(f"Creating pattern: {output_file}")
    midi = MIDIFile(4)
    tempo = 128
    
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # House progressions (filtered pad style)
    chord_progressions = [
        [(0, 5, 7, 0), (0, 5, 7, 0)],      # Da Funk style
        [(0, 3, 7, 3), (0, 3, 7, 3)],      # Born Slippy style
        [(0, 7, 12, 7), (0, 7, 12, 7)],    # One More Time style
        [(0, 4, 7, 4), (0, 4, 7, 4)],      # Red Alert style
        [(0, 3, 5, 3), (0, 3, 5, 3)],      # Harder Better style
        [(0, 5, 8, 5), (0, 5, 8, 5)],      # Digital Love style
        [(0, 4, 12, 4), (0, 4, 12, 4)],    # Around the World style
        [(0, 7, 5, 7), (0, 7, 5, 7)],      # Music Sounds Better style
        [(0, 3, 8, 3), (0, 3, 8, 3)],      # Revolution 909 style
        [(0, 5, 10, 5), (0, 5, 10, 5)]     # Alive style
    ]
    
    # Extended dance music voicings
    chord_intervals = [
        (0, 4, 7, 12),     # Major with octave
        (0, 3, 7, 12),     # Minor with octave
        (0, 4, 7, 11),     # Major 7th
        (0, 4, 7, 10)      # Dominant 7th
    ]
    
    root_note = random.choice(list(Keys.NOTES.values()))
    current_progression = random.choice(chord_progressions)
    current_voicing = random.choice(chord_intervals)
    
    # Track 1: Filtered Pad Chords (Channel 1)
    time = 0
    max_time = bars * 4.0
    
    while time < max_time:
        bar = int(time / 4)
        prog_idx = (bar // 8) % len(current_progression)
        chord_sequence = current_progression[prog_idx]
        chord_pos = bar % 4
        base_note = root_note + chord_sequence[chord_pos]
        
        # Long sustained filtered chords
        for interval in current_voicing:
            velocity = clamp_velocity(random.randint(70, 85))
            midi.addNote(0, 0, base_note + interval, time, 3.8, velocity)
        time += 4

    # Track 2: Acid Bass (Channel 2)
    time = 0
    bass_patterns = [
        [0, 0, 3, 0, 7, 0, 3, 0],      # Classic acid pattern
        [0, 0, 0, 3, 7, 3, 0, 0],      # Filter bass
        [0, 3, 7, 3, 0, 3, 7, 3],      # Resonant sequence
        [0, 0, 12, 0, 7, 0, 3, 0],     # Wide range pattern
        [0, 3, 0, 3, 7, 3, 0, 3]       # TB-303 style
    ]
    
    current_pattern = random.choice(bass_patterns)
    
    while time < max_time:
        bar = int(time / 4)
        prog_idx = (bar // 8) % len(current_progression)
        chord_sequence = current_progression[prog_idx]
        chord_pos = bar % 4
        root = chord_sequence[chord_pos]
        
        eighth_pos = int((time % 4.0) * 2)
        note = (root_note - 24) + current_pattern[eighth_pos] + root
        
        # Accent certain notes for acid feel
        velocity = 115 if eighth_pos in [0, 3, 4, 7] else 95
        midi.addNote(1, 1, note, time, 0.4, velocity)
        time += 0.5

    # Track 3: Filtered Stabs/Arps (Channel 3)
    time = 0
    stab_patterns = [
        [1, 0, 0, 1, 0, 1, 0, 0],      # Classic house stab
        [0, 1, 0, 0, 1, 0, 0, 1],      # Dance stab
        [1, 0, 1, 0, 0, 0, 1, 0],      # Techno stab
    ]

    arp_patterns = [
        [0, 4, 7, 12, 7, 4, 0, 4],     # Filtered sweep up/down
        [12, 7, 4, 0, 4, 7, 12, 7],    # Resonant arp
        [0, 7, 12, 7, 0, 7, 12, 0],    # House arp
    ]
    
    use_stabs = random.random() < 0.5
    current_pattern = random.choice(stab_patterns if use_stabs else arp_patterns)
    
    while time < max_time:
        bar = int(time / 4)
        prog_idx = (bar // 8) % len(current_progression)
        chord_sequence = current_progression[prog_idx]
        chord_pos = bar % 4
        root = chord_sequence[chord_pos]
        eighth_pos = int((time % 4.0) * 2)
        
        if use_stabs:
            if current_pattern[eighth_pos]:
                velocity = clamp_velocity(random.randint(90, 105))
                for interval in current_voicing:
                    note = (root_note - 12) + interval + root
                    midi.addNote(2, 2, note, time, 0.3, velocity)
        else:
            if random.random() < 0.9:
                note = (root_note - 12) + current_pattern[eighth_pos] + root
                velocity = clamp_velocity(random.randint(85, 100))
                midi.addNote(2, 2, note, time, 0.2, velocity)
        time += 0.5

    # Track 4: House Drums (Channel 10)
    time = 0
    while time < max_time:
        beat = int(time % 4)
        
        # Kick on 1 and 3
        if beat in [0, 2]:
            midi.addNote(3, 9, DrumConfig.KICK, time, 0.5, 110)
        
        # Snare/Clap on 2 and 4
        if beat in [1, 3]:
            midi.addNote(3, 9, DrumConfig.SNARE, time, 0.5, 100)
            midi.addNote(3, 9, DrumConfig.CLAP, time, 0.5, 90)
        
        # House hi-hat pattern (16ths)
        for sixteenth in range(4):
            hat_time = time + (sixteenth * 0.25)
            hat_vel = clamp_velocity(random.randint(60, 75))
            if random.random() < 0.9:
                midi.addNote(3, 9, DrumConfig.HIHAT1, hat_time, 0.25, hat_vel)
        
        # Open hi-hat accents
        if beat % 2 == 1:
            midi.addNote(3, 9, DrumConfig.HIHAT2, time + 0.5, 0.25, 65)
        
        time += 1.0

    try:
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        print(f"Successfully created: {output_file}")
        return True
    except Exception as e:
        print(f"Error writing file: {str(e)}")
        return False

def generate_patterns(num_patterns: int = 5):
    print(f"Generating {num_patterns} patterns...")
    output_dir = "output/house90s"
    os.makedirs(output_dir, exist_ok=True)
    
    for i in range(num_patterns):
        now = datetime.now()
        filename = os.path.join(output_dir, 
            f"house90s_{i+1:03d}_{now.strftime('%m%d_%H%M')}.mid")
        create_pattern(filename)

if __name__ == "__main__":
    generate_patterns()