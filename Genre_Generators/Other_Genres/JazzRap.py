from midiutil import MIDIFile
import random
from datetime import datetime
import os
from dataclasses import dataclass
from typing import List, Tuple

@dataclass
class DrumConfig:
    KICK: int = 36
    SNARE: int = 38
    CLAP: int = 39
    HIHAT1: int = 43    # Closed
    HIHAT2: int = 42    # Open
    RIDE: int = 51
    CRASH: int = 49

class BassStyle:
    TRIBE = [
        [0, 2, 3, 5, 7, 5, 3, 2],      # Low End Theory style
        [0, 3, 5, 7, 8, 7, 5, 3],      # Midnight Marauders style
        [0, 2, 3, 2, 0, -2, 0, 2],     # Award Tour style
    ]
    
    DIGABLE = [
        [0, 2, 4, 5, 4, 2, 0, -2],     # Rebirth of Slick style
        [0, 2, 4, 2, 0, -2, 0, 2],     # Where I'm From style
        [0, 3, 5, 3, 0, -2, 0, 3],     # Nickel Bags style
    ]
    
    JAZZ_WALK = [
        [0, 2, 3, 5, 7, 8, 10, 12],    # Walking jazz bass up
        [12, 10, 8, 7, 5, 3, 2, 0],    # Walking jazz bass down
    ]

class ChordStyle:
    TRIBE = [
        [(0, 4, 7), (0, 3, 7), (-2, 2, 5), (3, 7, 10)],     # Electric Relaxation voicings
        [(0, 4, 7), (2, 5, 9), (3, 7, 10), (5, 9, 12)],     # Excursions voicings
    ]
    
    DIGABLE = [
        [(0, 4, 7, 11), (2, 5, 9, 12), (-2, 2, 5, 9)],      # Cool Like Dat voicings
        [(0, 3, 7, 10), (-2, 2, 5, 9), (3, 7, 10, 14)],     # 9th Light voicings
    ]

def clamp_velocity(velocity: int) -> int:
    return max(0, min(127, velocity))

def create_jazzrap_pattern(output_file: str, bars: int = 8) -> bool:
    print(f"Creating pattern: {output_file}")
    midi = MIDIFile(4, file_format=1)
    
    tempo = 90  # Classic jazz rap tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Choose style variations
    bass_style = random.choice([BassStyle.TRIBE, BassStyle.DIGABLE, BassStyle.JAZZ_WALK])
    chord_style = random.choice([ChordStyle.TRIBE, ChordStyle.DIGABLE])
    
    current_progression = random.choice(chord_style)
    root_note = 60  # Middle C
    
    # Track 0: Jazz Chords (Channel 1)
    time = 0
    swing_factor = 0.08  # Add swing feel
    
    for bar in range(bars):
        chord_idx = bar % len(current_progression)
        intervals = current_progression[chord_idx]
        
        for beat in range(4):
            velocity = clamp_velocity(random.randint(60, 75))
            # Add jazz swing timing
            actual_time = time + beat + (swing_factor if beat % 2 else 0)
            
            if random.random() < 0.7:  # Don't play every chord (more jazzy)
                for interval in intervals:
                    midi.addNote(0, 0, root_note + interval, actual_time, 0.5, velocity)
                    # Add 9ths and 13ths occasionally
                    if random.random() < 0.3:
                        midi.addNote(0, 0, root_note + interval + 14, actual_time, 0.5, velocity - 20)
        
        time += 4.0

    # Track 1: Upright Bass (Channel 2)
    time = 0
    time = 0
    max_time = bars * 4.0  # 8 bars * 4 beats per bar
    
    current_pattern = random.choice(bass_style)
    
    while time < max_time:  # Only generate up to 8 bars
        note = (root_note - 24) + current_pattern[int((time % 4.0) * 2)]  # Map time to pattern index
        velocity = clamp_velocity(random.randint(85, 100))
        
        # Add slight variation to velocity for human feel
        if (time * 2) % 1:  # Offbeat notes slightly softer
            velocity = clamp_velocity(velocity - random.randint(5, 10))
        
        actual_time = time + (swing_factor if (time * 2) % 1 else 0)
        midi.addNote(1, 1, note, actual_time, 0.45, velocity)
        time += 0.5

    # Track 2: Jazz Sample Hits (Channel 3)
    time = 0
    # Trumpet/sax stab pattern (inspired by ATCQ's horn stabs)
    stab_pattern = random.choice([
        [1, 0, 0, 1, 0, 1, 0, 0],
        [1, 0, 1, 0, 0, 1, 0, 1],
        [0, 0, 1, 0, 1, 0, 0, 1]
    ])
    
    for bar in range(bars):
        chord_idx = bar % len(current_progression)
        intervals = current_progression[chord_idx]
        
        for eighth in range(8):
            if stab_pattern[eighth]:
                velocity = clamp_velocity(random.randint(75, 90))
                actual_time = time + (swing_factor if eighth % 2 else 0)
                
                # Add jazz horn stabs
                for interval in intervals[:2]:  # Use first two notes of chord
                    midi.addNote(2, 2, root_note + interval + 12, actual_time, 0.3, velocity)
            
            time += 0.5

    # Track 3: Drums (Channel 10)
    # Track 3: Drums (Channel 10)
    time = 0
    max_time = bars * 4.0  # 8 bars * 4 beats per bar
    
    # Classic boom bap patterns
    kick_pattern = random.choice([
        [1, 0, 0, 0, 1, 0, 0, 0],  # Classic
        [1, 0, 1, 0, 1, 0, 0, 0],  # Busy
        [1, 0, 0, 0, 1, 1, 0, 0]   # Syncopated
    ])
    
    snare_pattern = [0, 0, 1, 0, 0, 0, 1, 0]  # Classic boom bap snare
    
    while time < max_time:  # Only generate up to 8 bars
        eighth_position = int((time % 4.0) * 2)  # Calculate position within the bar
        actual_time = time + (swing_factor if eighth_position % 2 else 0)
        
        # Kick
        if kick_pattern[eighth_position]:
            velocity = clamp_velocity(random.randint(100, 115))
            midi.addNote(3, 9, DrumConfig.KICK, actual_time, 0.25, velocity)
        
        # Snare
        if snare_pattern[eighth_position]:
            velocity = clamp_velocity(random.randint(90, 105))
            midi.addNote(3, 9, DrumConfig.SNARE, actual_time, 0.25, velocity)
            if random.random() < 0.3:  # Occasional clap layered
                midi.addNote(3, 9, DrumConfig.CLAP, actual_time, 0.25, velocity - 15)
        
        # Hi-hat pattern with swing
        hat_vel = clamp_velocity(random.randint(60, 75))
        if eighth_position % 2 == 0:  # Downbeat
            midi.addNote(3, 9, DrumConfig.HIHAT1, actual_time, 0.25, hat_vel)
        else:  # Upbeat (swung)
            if random.random() < 0.8:  # Don't play every upbeat
                midi.addNote(3, 9, DrumConfig.HIHAT2, actual_time, 0.25, hat_vel - 10)
        
        # Occasional ride cymbal
        if random.random() < 0.2:
            midi.addNote(3, 9, DrumConfig.RIDE, actual_time, 0.5, 70)
        
        time += 0.5

    try:
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        return True
    except Exception as e:
        print(f"Error writing file: {str(e)}")
        return False

def generate_jazzrap_patterns(num_patterns: int = 5):
    print(f"Generating {num_patterns} jazz rap patterns...")
    output_dir = "output/jazzrap"
    os.makedirs(output_dir, exist_ok=True)
    
    for i in range(num_patterns):
        now = datetime.now()
        filename = os.path.join(output_dir, 
            f"JAZZ_{i+1:03d}_{now.strftime('%m%d_%H%M')}.mid")
        create_jazzrap_pattern(filename)

if __name__ == "__main__":
    generate_jazzrap_patterns()