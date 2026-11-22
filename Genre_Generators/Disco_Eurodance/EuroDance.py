from midiutil import MIDIFile
import random
from datetime import datetime
import os
from dataclasses import dataclass
from typing import List, Tuple

@dataclass
class DrumConfig:
    """Drum MIDI note numbers and defaults"""
    KICK: int = 36      # C1
    SNARE: int = 38     # D1
    CLAP: int = 39      # D#1
    HIHAT1: int = 43    # G1 (closed)
    HIHAT2: int = 42    # A#1 (open)
    CRASH: int = 49     # C#2
    RIDE: int = 51      # D#2

class BassStyle:
    CLASSIC = [
        [0, 0, 3, 0, 7, 7, 3, 0],      # Classic Eurodance
        [0, 0, 0, 3, 7, 3, 0, 0],      # Simple octave jump
        [0, 3, 7, 3, 0, 3, 7, 3],      # Bouncy pattern
    ]
    
    CORONA = [
        [0, 0, 0, 3, 7, 7, 3, 0],      # The Rhythm of the Night style
        [0, 0, 3, 7, 7, 3, 0, 0],      # Another Corona variant
    ]
    
    CAPTAIN_JACK = [
        [0, 3, 7, 10, 7, 3, 0, 0],     # Captain Jack style
        [0, 3, 7, 3, 7, 10, 7, 3],     # Complex walking pattern
    ]
    
    VENGABOYS = [
        [0, 0, 7, 7, 3, 3, 0, 0],      # We Like to Party style
        [0, 7, 3, 0, 0, 7, 3, 0],      # Boom Boom Boom style
    ]
    
    DR_ALBAN = [
        [0, 3, 5, 7, 5, 3, 0, 0],      # It's My Life style
        [0, 0, 3, 5, 7, 5, 3, 0],      # Progressive walking bass
    ]

class StabStyle:
    CLASSIC = [
        [1, 0, 1, 0, 1, 0, 1, 1],      # Classic stab pattern
        [1, 0, 0, 1, 0, 1, 0, 1],      # Syncopated variation
    ]
    
    HADDAWAY = [
        [1, 1, 0, 1, 0, 1, 1, 0],      # What is Love style
        [1, 0, 1, 1, 0, 1, 0, 1],      # Alternative Haddaway
    ]
    
    ACE_OF_BASE = [
        [1, 0, 0, 1, 1, 0, 0, 1],      # All That She Wants style
        [1, 1, 0, 0, 1, 0, 1, 0],      # The Sign style
    ]
    
    LA_BOUCHE = [
        [1, 0, 1, 1, 0, 1, 1, 0],      # Be My Lover style
        [1, 1, 0, 1, 1, 0, 1, 0],      # Sweet Dreams style
    ]
    
    CULTURE_BEAT = [
        [1, 0, 1, 0, 1, 1, 0, 1],      # Mr. Vain style
        [1, 1, 1, 0, 1, 0, 1, 0],      # Got to Get It style
    ]

def clamp_velocity(velocity: int) -> int:
    """Keep velocity in valid MIDI range"""
    return max(0, min(127, velocity))

def create_eurodance_pattern(output_file: str, bars: int = 8) -> bool:
    """Create a multi-track MIDI file with Eurodance style"""
    print(f"Creating pattern: {output_file}")
    midi = MIDIFile(4, file_format=1)
    
    # Set tempo for all tracks
    tempo = 128  # Standard Eurodance tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Choose style variations for this pattern
    bass_style = random.choice([BassStyle.CLASSIC, BassStyle.CORONA, BassStyle.CAPTAIN_JACK, 
                              BassStyle.VENGABOYS, BassStyle.DR_ALBAN])
    stab_style = random.choice([StabStyle.CLASSIC, StabStyle.HADDAWAY, StabStyle.ACE_OF_BASE,
                              StabStyle.LA_BOUCHE, StabStyle.CULTURE_BEAT])
    
    # Classic Eurodance chord progressions
    chord_progressions = [
        [(0, 5, 3, 4), "What is Love"],      # Haddaway
        [(0, 3, 5, 4), "Blue"],              # Eiffel 65
        [(0, 4, 5, 3), "Mr. Vain"],          # Culture Beat
        [(0, 5, 7, 3), "Rhythm is a Dancer"], # Snap!
        [(0, 3, 4, 5), "Get Up"],            # Technotronic
        [(0, 4, 7, 3), "Run Away"],          # Real McCoy
    ]
    
    # Eurodance chord voicings
    chord_intervals = [
        (4, 7, 11),     # Major 7
        (4, 7, 10),     # Dominant 7
        (3, 7, 10),     # Minor 7
        (4, 7, 12),     # Major add9
    ]
    
    current_progression, progression_name = random.choice(chord_progressions)
    print(f"Using progression inspired by: {progression_name}")
    root_note = 60  # Middle C
    current_chord = random.choice(chord_intervals)
    
    # Track 0: Synth Chords (Channel 1)
    time = 0
    for bar in range(bars):
        chord_root = current_progression[bar % len(current_progression)]
        base_note = root_note + chord_root
        
        for beat in range(4):
            velocity = clamp_velocity(random.randint(85, 100))
            if beat in [1, 3]:  # Accent on offbeats
                velocity += 15
            
            for interval in current_chord:
                midi.addNote(0, 0, base_note + interval, time + beat, 0.5, velocity)
                midi.addNote(0, 0, base_note + interval + 12, time + beat, 0.5, velocity - 20)
        
        time += 4.0

    # Track 1: Bass (Channel 2)
    time = 0
    current_pattern = random.choice(bass_style)
    
    for bar in range(bars):
        chord_root = current_progression[bar % len(current_progression)]
        
        for eighth in range(8):
            note = (root_note - 24) + current_pattern[eighth] + chord_root
            velocity = clamp_velocity(random.randint(100, 115))
            
            if eighth % 4 == 0 and random.random() < 0.3:
                midi.addNote(1, 1, note - 1, time, 0.1, velocity)
                midi.addNote(1, 1, note, time + 0.1, 0.4, velocity)
            else:
                midi.addNote(1, 1, note, time, 0.45, velocity)
            
            time += 0.5

    # Track 2: Stab/Lead (Channel 3)
    time = 0
    stab_pattern = random.choice(stab_style)
    
    for bar in range(bars):
        chord_root = current_progression[bar % len(current_progression)]
        base_note = root_note + chord_root + 12
        
        for eighth in range(8):
            if stab_pattern[eighth]:
                velocity = clamp_velocity(random.randint(90, 105))
                for interval in [0, 4, 7]:
                    midi.addNote(2, 2, base_note + interval, time, 0.2, velocity)
            time += 0.5

    # Track 3: Drums (Channel 10)
    time = 0
    for bar in range(bars):
        for beat in range(4):
            # Kick drum
            kick_vel = clamp_velocity(random.randint(115, 127))
            midi.addNote(3, 9, DrumConfig.KICK, time + beat, 0.5, kick_vel)
            
            # Clap and snare combination on 2 and 4
            if beat in [1, 3]:
                clap_vel = clamp_velocity(random.randint(100, 115))
                midi.addNote(3, 9, DrumConfig.CLAP, time + beat, 0.5, clap_vel)
                midi.addNote(3, 9, DrumConfig.SNARE, time + beat, 0.5, clap_vel - 10)
            
            # Hi-hat pattern (16th notes)
            for sixteenth in range(4):
                hat_time = time + beat + (sixteenth * 0.25)
                hat_vel = clamp_velocity(random.randint(60, 75))
                
                if sixteenth == 2:
                    midi.addNote(3, 9, DrumConfig.HIHAT2, hat_time, 0.2, hat_vel - 10)
                else:
                    midi.addNote(3, 9, DrumConfig.HIHAT1, hat_time, 0.2, hat_vel)
            
            if random.random() < 0.2:
                midi.addNote(3, 9, DrumConfig.RIDE, time + beat + 0.5, 0.5, 70)
        
        time += 4.0

    try:
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        return True
    except Exception as e:
        print(f"Error writing file: {str(e)}")
        return False

def generate_eurodance_patterns(num_patterns: int = 5):
    """Generate multiple Eurodance patterns"""
    print(f"Generating {num_patterns} Eurodance patterns...")
    output_dir = "output/eurodance"
    os.makedirs(output_dir, exist_ok=True)
    
    for i in range(num_patterns):
        now = datetime.now()
        filename = os.path.join(output_dir, 
            f"EURO_{i+1:03d}_{now.strftime('%m%d_%H%M')}.mid")
        create_eurodance_pattern(filename)

if __name__ == "__main__":
    generate_eurodance_patterns()