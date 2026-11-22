from midiutil import MIDIFile
import random
from datetime import datetime
import os
from dataclasses import dataclass

@dataclass
class DrumConfig:
    KICK: int = 36
    SNARE: int = 38
    RIMSHOT: int = 37
    CLAP: int = 39
    HIHAT1: int = 42
    HIHAT2: int = 46
    CRASH: int = 49
    RIDE: int = 51    # More ride cymbal for jam band feel

class Keys:
    NOTES = {
        'C': 60,    # Middle C
        'G': 67,    # G
        'Em': 64,   # E
        'D': 62,    # D
        'F#': 66,   # F#
        'Ab': 68,   # Ab
        'Bb': 70    # Bb
    }

def clamp_velocity(velocity: int) -> int:
    return max(0, min(127, velocity))

def create_pattern(output_file: str, bars: int = 16):
    print(f"Creating pattern: {output_file}")
    midi = MIDIFile(4)
    tempo = 128
    
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Jam band progressions
    chord_progressions = [
        [(0, 5, 3, 4), (0, 3, 5, 4)],      # Ants Marching
        [(0, 4, 7, 3), (0, 4, 3, 7)],      # You Enjoy Myself
        [(0, 3, 6, 2), (0, 3, 2, 6)],      # Truckin'
        [(0, 2, 5, 3), (0, 2, 3, 5)],      # Satellite
        [(0, 5, 6, 4), (0, 5, 4, 6)],      # Divided Sky
        [(0, 4, 0, 5), (0, 4, 5, 3)],      # Sugar Magnolia
        [(0, 3, 4, 5), (0, 3, 5, 4)],      # Two Step
        [(0, 5, 3, 6), (0, 5, 4, 6)],      # Chalk Dust Torture
        [(0, 4, 7, 3), (0, 4, 3, 7)],      # Friend of the Devil
        [(0, 2, 7, 5), (0, 2, 5, 7)]       # Scarlet Begonias
    ]
    
    # Extended jazz chords common in jam bands
    chord_intervals = [
        (0, 4, 7, 11),    # Major 7th
        (0, 4, 7, 10),    # Dominant 7th
        (0, 3, 7, 10),    # Minor 7th
        (0, 4, 7, 11, 14),# Major 9th
        (0, 4, 7, 10, 14) # Dominant 9th
    ]
    
    root_note = random.choice(list(Keys.NOTES.values()))
    current_progression = random.choice(chord_progressions)
    current_voicing = random.choice(chord_intervals)
    
    # Track 1: Jazz Guitar Chords (Channel 1)
    time = 0
    max_time = bars * 4.0
    
    while time < max_time:
        bar = int(time / 4)
        prog_idx = (bar // 8) % len(current_progression)
        chord_sequence = current_progression[prog_idx]
        chord_pos = bar % 4
        base_note = root_note + chord_sequence[chord_pos]
        
        # Jazzy rhythm with swing feel
        for beat in range(4):
            velocity = clamp_velocity(random.randint(70, 85))
            if random.random() < 0.9:  # Occasional space
                # Each chord gets 2 beats: 1.7 play + 0.3 gap
                chord_time = time + (beat * 2)
                for interval in current_voicing:
                    midi.addNote(0, 0, base_note + interval, chord_time, 1.7, velocity)
        time += 8  # Move forward 8 beats (2 beats * 4 positions)

    # Track 2: Bass (Channel 2)
    time = 0
    bass_patterns = [
        [0, 2, 3, 5, 7, 5, 3, 2],      # Walking bass
        [0, 3, 7, 3, 0, 3, 7, 10],      # Melodic bass
        [0, 0, 7, 7, 3, 3, 0, 0],      # Root-fifth
        [0, 2, 4, 5, 7, 9, 10, 12],    # Scale run
        [0, 3, 5, 7, 5, 3, 0, 3]       # Groove pattern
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
        velocity = clamp_velocity(random.randint(85, 100))
        midi.addNote(1, 1, note, time, 0.45, velocity)
        time += 0.5

    # Track 3: Arpeggiated Rhodes/Keys (Channel 3)
    time = 0
    stab_patterns = [
        [1, 0, 0, 1, 0, 0, 1, 0],      # Jazz comp pattern
        [1, 0, 1, 0, 0, 1, 0, 0],      # Syncopated stabs
        [0, 1, 0, 0, 1, 0, 0, 1],      # Off-beat stabs
    ]

    arp_patterns = [
        [0, 4, 7, 11, 14, 11, 7, 4],   # Extended chord up/down
        [0, 7, 11, 14, 11, 7, 4, 0],   # Jazzy arp
        [14, 11, 7, 4, 0, 4, 7, 11],   # Descending/ascending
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
                velocity = clamp_velocity(random.randint(70, 85))
                for interval in current_voicing:
                    note = (root_note - 12) + interval + root
                    midi.addNote(2, 2, note, time, 0.4, velocity)
        else:
            if random.random() < 0.9:
                note = (root_note - 12) + current_pattern[eighth_pos] + root
                velocity = clamp_velocity(random.randint(70, 85))
                midi.addNote(2, 2, note, time, 0.3, velocity)
        
        time += 0.5

    # Track 4: Drums (Channel 10)
    time = 0
    while time < max_time:
        beat = int(time % 4)
        
        # Kick on 1 and 3
        if beat in [0, 2]:
            midi.addNote(3, 9, DrumConfig.KICK, time, 0.5, 100)
        
        # Snare on 2 and 4
        if beat in [1, 3]:
            midi.addNote(3, 9, DrumConfig.SNARE, time, 0.5, 95)
        
        # Ride cymbal pattern
        for eighth in range(2):
            ride_time = time + (eighth * 0.5)
            ride_vel = clamp_velocity(random.randint(60, 75))
            midi.addNote(3, 9, DrumConfig.RIDE, ride_time, 0.5, ride_vel)
        
        # Hi-hats occasionally
        if random.random() < 0.6:
            hat_vel = clamp_velocity(random.randint(50, 65))
            midi.addNote(3, 9, DrumConfig.HIHAT1, time + 0.5, 0.5, hat_vel)
        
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
    output_dir = "output/jamband90s"
    os.makedirs(output_dir, exist_ok=True)
    
    for i in range(num_patterns):
        now = datetime.now()
        filename = os.path.join(output_dir, 
            f"jamband90s_{i+1:03d}_{now.strftime('%m%d_%H%M')}.mid")
        create_pattern(filename)

if __name__ == "__main__":
    generate_patterns()