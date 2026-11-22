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
    TAMBOURINE: int = 54
    CRASH: int = 49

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
    tempo = 128  # Typical new wave tempo
    
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Chord progressions inspired by Depeche Mode, New Order, The Cure
    chord_progressions = [
        [(0, 5, 3, 4), (0, 3, 5, 4)],      # Just Can't Get Enough
        [(0, 4, 5, 3), (0, 4, 3, 5)],      # Blue Monday
        [(0, 3, 7, 5), (0, 3, 5, 7)],      # A Forest
        [(0, 3, 0, 4), (0, 3, 5, 4)],      # Everything Counts
        [(0, 5, 6, 4), (0, 5, 3, 4)],      # True Faith
        [(0, 4, 0, 5), (0, 4, 5, 3)],      # Boys Don't Cry
        [(0, 3, 4, 5), (0, 3, 5, 4)],      # Personal Jesus
        [(0, 5, 3, 6), (0, 5, 4, 6)],      # Bizarre Love Triangle
        [(0, 4, 7, 3), (0, 4, 3, 7)],      # Close to Me
        [(0, 2, 5, 3), (0, 2, 3, 5)]       # Love Will Tear Us Apart
    ]
    
    # Chord voicings - more minor and suspended chords
    chord_intervals = [
        (0, 3, 7, 10),    # Minor 7th
        (0, 4, 7, 10),    # Dominant 7th
        (0, 4, 7, 11),    # Major 7th
        (0, 3, 7, 14),    # Minor 9th
        (0, 4, 7, 14),    # Major 9th
    ]
    
    root_note = random.choice(list(Keys.NOTES.values()))
    current_progression = random.choice(chord_progressions)
    current_voicing = random.choice(chord_intervals)
    
    # Track 1: Synth Chords (Channel 1)
    time = 0
    max_time = bars * 4.0
    
    while time < max_time:
        bar = int(time / 4)
        prog_idx = (bar // 8) % len(current_progression)
        chord_sequence = current_progression[prog_idx]
        chord_pos = bar % 4
        base_note = root_note + chord_sequence[chord_pos]
        
        # New Wave style chord rhythm (more staccato)
        for beat in range(4):
            if random.random() < 0.8:  # Sometimes skip for rhythm
                velocity = clamp_velocity(random.randint(70, 85))
                for interval in current_voicing:
                    midi.addNote(0, 0, base_note + interval, time + beat, 0.3, velocity)
        time += 4

    # Track 2: Bassline (Channel 2) - prominent in new wave
    time = 0
    bass_patterns = [
        [0, 0, 3, 0, 7, 0, 3, 0],      # New Order style
        [0, 3, 0, 3, 0, 3, 0, 3],      # Depeche Mode style
        [0, 0, 7, 7, 3, 3, 0, 0],      # The Cure style
        [0, 7, 3, 7, 0, 7, 3, 0],      # Blue Monday style
        [0, 3, 5, 7, 5, 3, 0, 3]       # Post-punk walking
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
        velocity = clamp_velocity(random.randint(100, 115))  # Louder bass
        midi.addNote(1, 1, note, time, 0.45, velocity)
        time += 0.5

    # Track 3: Arpeggiated Synth Line (Channel 3)
    time = 0
    arp_patterns = [
        [0, 7, 3, 7, 12, 7, 3, 0],     # Classic new wave arp
        [0, 3, 7, 10, 7, 3, 0, 3],     # Depeche Mode style
        [12, 7, 3, 0, 3, 7, 12, 7],    # Descending/ascending
        [0, 12, 7, 3, 0, 3, 7, 12],    # New Order style
        [3, 7, 10, 7, 3, 0, 3, 7]      # The Cure style
    ]
    
    current_arp = random.choice(arp_patterns)
    
    while time < max_time:
        bar = int(time / 4)
        prog_idx = (bar // 8) % len(current_progression)
        chord_sequence = current_progression[prog_idx]
        chord_pos = bar % 4
        root = chord_sequence[chord_pos]
        
        eighth_pos = int((time % 4.0) * 2)
        if random.random() < 0.9:  # High probability for constant arps
            note = (root_note - 12) + current_arp[eighth_pos] + root
            velocity = clamp_velocity(random.randint(70, 85))
            midi.addNote(2, 2, note, time, 0.2, velocity)  # Short notes for arpeggio
        time += 0.5

    # Track 4: Drums (Channel 10) - mechanical new wave style
    time = 0
    while time < max_time:
        beat = int(time % 4)
        
        # Kick on 1 and 3
        if beat in [0, 2]:
            midi.addNote(3, 9, DrumConfig.KICK, time, 0.5, 110)
        
        # Snare on 2 and 4
        if beat in [1, 3]:
            midi.addNote(3, 9, DrumConfig.SNARE, time, 0.5, 100)
            if random.random() < 0.4:  # Less claps
                midi.addNote(3, 9, DrumConfig.CLAP, time, 0.5, 85)
        
        # 16th note hi-hats
        for sixteenth in range(4):
            hat_time = time + (sixteenth * 0.25)
            hat_vel = clamp_velocity(random.randint(60, 75))
            # More mechanical, consistent hi-hat pattern
            midi.addNote(3, 9, DrumConfig.HIHAT1, hat_time, 0.25, hat_vel)
        
        # Crash on phrase changes
        if time % 32 == 0:  # Every 8 bars
            midi.addNote(3, 9, DrumConfig.CRASH, time, 1.0, 90)
        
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
    output_dir = "output/newwave80s"
    os.makedirs(output_dir, exist_ok=True)
    
    for i in range(num_patterns):
        now = datetime.now()
        filename = os.path.join(output_dir, 
            f"newwave80s_{i+1:03d}_{now.strftime('%m%d_%H%M')}.mid")
        create_pattern(filename)

if __name__ == "__main__":
    generate_patterns()