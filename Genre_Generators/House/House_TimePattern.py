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
    
    # Time After Time exact progression:
    # | C  F  | Am G  | F  G  | C  G/B |
    # | C  F  | Am G  | F  G  | C  C   |
    # | F  G  | Em Am | F  G  | C  G/B |
    # | F  G  | Em Am | F  G  | C  C   |
    chord_progression = [
        (0, 5, -3, 7),   # C F Am G
        (5, 7, 0, 7),    # F G C G/B
        (0, 5, -3, 7),   # C F Am G
        (5, 7, 0, 0),    # F G C C
        (5, 7, 4, -3),   # F G Em Am
        (5, 7, 0, 7),    # F G C G/B
        (5, 7, 4, -3),   # F G Em Am
        (5, 7, 0, 0),    # F G C C
    ]
    
    root_note = random.choice(list(Keys.NOTES.values()))
    
    # Track 1: Main Synth Chords
    time = 0
    max_time = bars * 4.0
    
    while time < max_time:
        bar = int(time / 4)
        section = bar // 2
        chord_pos = (bar % 2) * 2
        
        for beat in range(2):
            if section < len(chord_progression):
                base_note = root_note + chord_progression[section][chord_pos + beat]
                velocity = clamp_velocity(random.randint(75, 90))
                
                if chord_progression[section][chord_pos + beat] == -3:  # Minor
                    intervals = (0, 3, 7, 10)
                else:  # Major
                    intervals = (0, 4, 7, 11)
                    
                for interval in intervals:
                    midi.addNote(0, 0, base_note + interval, time + beat * 2, 1.8, velocity)
        time += 4

    # Track 2: Bass Line - characteristic walking pattern
    time = 0
    while time < max_time:
        bar = int(time / 4)
        section = bar // 2
        prog_pos = bar % 2 * 2
        
        for beat in range(2):
            root = chord_progression[section][prog_pos + beat]
            note = (root_note - 24) + root
            velocity = clamp_velocity(random.randint(85, 100))
            
            # Time After Time bass rhythm pattern
            midi.addNote(1, 1, note, time + beat * 2, 0.9, velocity)
            if beat == 0:  # Add characteristic fill
                midi.addNote(1, 1, note + 7, time + 1.5, 0.4, velocity - 10)
            
        time += 4

    # Track 3: Classic Time After Time arpeggio
    time = 0
    arp_pattern = [0, 7, 11, 7]  # Characteristic pattern
    
    while time < max_time:
        bar = int(time / 4)
        section = bar // 2
        prog_pos = bar % 2 * 2
        
        for beat in range(2):
            root = chord_progression[section][prog_pos + beat]
            for i, interval in enumerate(arp_pattern):
                note = (root_note - 12) + interval + root
                velocity = clamp_velocity(random.randint(70, 85))
                midi.addNote(2, 2, note, time + beat * 2 + i * 0.5, 0.4, velocity)
        time += 4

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
        
        # 16th note hi-hats with accent pattern
        for sixteenth in range(4):
            hat_time = time + (sixteenth * 0.25)
            hat_vel = clamp_velocity(random.randint(60, 75))
            if sixteenth == 0:  # Accent downbeats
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
    output_dir = "output/timeaftertime"
    os.makedirs(output_dir, exist_ok=True)
    
    for i in range(num_patterns):
        now = datetime.now()
        filename = os.path.join(output_dir, 
            f"timeaftertime_{i+1:03d}_{now.strftime('%m%d_%H%M')}.mid")
        create_pattern(filename)

if __name__ == "__main__":
    generate_patterns()