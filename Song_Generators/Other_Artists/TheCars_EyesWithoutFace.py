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
        'Am': 69,    # Original key
        'Em': 64,    
        'Dm': 62,
        'Gm': 67,
        'Fm': 65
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
    
    # Define verse and chorus progressions
    verse_progression = [
        (-3, 4, -3, 4),   # Am, E, Am, E
        (-3, 4, -3, 4),
        (-3, 4, -3, 4),
        (-3, 4, -3, 4)
    ]
    
    chorus_progression = [
        (-3, 0, 4, 5),    # Am, C, E, F
        (-3, 0, 4, 5),
        (-3, 0, 4, 5),
        (-3, 0, 4, 5)
    ]
    
    # Choose verse or chorus progression
    current_progression = random.choice([verse_progression, chorus_progression]) * 4
    root_note = random.choice(list(Keys.NOTES.values()))
    debug_print(f"Selected {'verse' if current_progression[0] == verse_progression[0] else 'chorus'} progression")
    
    # Track 1: Atmospheric Synth Chords
    time = 0
    max_time = bars * 4.0
    
    while time < max_time:
        bar = int(time / 4)
        if bar < len(current_progression):
            for beat in range(2):
                base_note = root_note + current_progression[bar][beat * 2]
                velocity = clamp_velocity(random.randint(70, 85))
                
                # Alternating minor and major chords with 7ths
                intervals = (0, 3, 7, 10) if current_progression[bar][beat * 2] < 0 else (0, 4, 7, 11)
                for interval in intervals:
                    midi.addNote(0, 0, base_note + interval, time + beat * 2, 1.8, velocity)
        time += 4

    # Track 2: Bass Line
    time = 0
    verse_bass = [0, -1, 7, -1, 5, -1, 3, -1]
    chorus_bass = [0, 3, 5, 7, 5, 3, 0, -1]
    bass_pattern = verse_bass if current_progression[0] == verse_progression[0] else chorus_bass
    
    while time < max_time:
        bar = int(time / 4)
        if bar < len(current_progression):
            eighth_pos = int((time % 4.0) * 2)
            if bass_pattern[eighth_pos] >= 0:
                root = current_progression[bar][int(eighth_pos/2)]
                note = (root_note - 24) + bass_pattern[eighth_pos] + root
                velocity = clamp_velocity(random.randint(90, 105))
                midi.addNote(1, 1, note, time, 0.9, velocity)
        time += 0.5

    # Track 3: Arpeggiated Synth
    time = 0
    verse_arp = [0, 7, 12, 7]
    chorus_arp = [0, 3, 7, 12, 7, 3, 0, -1]
    arp_pattern = verse_arp if current_progression[0] == verse_progression[0] else chorus_arp
    
    while time < max_time:
        bar = int(time / 4)
        if bar < len(current_progression):
            for beat in range(4):
                root = current_progression[bar][int(beat/2)]
                if beat < len(arp_pattern) and arp_pattern[beat] >= 0:
                    note = (root_note - 12) + arp_pattern[beat] + root
                    velocity = clamp_velocity(random.randint(65, 80))
                    midi.addNote(2, 2, note, time + beat * 0.5, 0.4, velocity)
        time += 2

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
        
        # 16th note hi-hats
        for sixteenth in range(4):
            hat_time = time + (sixteenth * 0.25)
            hat_vel = clamp_velocity(random.randint(50, 65))
            if sixteenth == 0:
                hat_vel += 15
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
    output_dir = "output/eyeswithoutaface"
    os.makedirs(output_dir, exist_ok=True)
    
    for i in range(num_patterns):
        now = datetime.now()
        filename = os.path.join(output_dir, 
            f"eyeswithoutaface_{i+1:03d}_{now.strftime('%m%d_%H%M')}.mid")
        create_pattern(filename)

if __name__ == "__main__":
    generate_patterns()