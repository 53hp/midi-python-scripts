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
    
    # Chord progressions inspired by Rancid, Blink-182, NOFX
    chord_progressions = [
        [(0, 5, 3, 4), (0, 3, 5, 4)],      # Time Bomb
        [(0, 4, 5, 3), (0, 4, 3, 5)],      # All The Small Things
        [(0, 3, 7, 5), (0, 3, 5, 7)],      # Linoleum
        [(0, 3, 0, 4), (0, 3, 5, 4)],      # Ruby Soho
        [(0, 5, 6, 4), (0, 5, 3, 4)],      # What's My Age Again
        [(0, 4, 0, 5), (0, 4, 5, 3)],      # Bob
        [(0, 3, 4, 5), (0, 3, 5, 4)],      # Maxwell Murder
        [(0, 5, 3, 6), (0, 5, 4, 6)],      # Dammit
        [(0, 4, 7, 3), (0, 4, 3, 7)],      # The Separation of Church and Skate
        [(0, 2, 5, 3), (0, 2, 3, 5)]       # Salvation
    ]
    
    # Power chord focus
    chord_intervals = [
        (0, 7),         # Power chord
        (0, 7, 12),     # Power chord with octave
        (0, 7, 10),     # Power chord with minor 7th
        (0, 7, 4),      # Power chord with 4th
    ]
    
    root_note = random.choice(list(Keys.NOTES.values()))
    current_progression = random.choice(chord_progressions)
    current_voicing = random.choice(chord_intervals)
    
    # Track 1: Power Chords (Channel 1)
    time = 0
    max_time = bars * 4.0
    
    while time < max_time:
        bar = int(time / 4)
        prog_idx = (bar // 8) % len(current_progression)
        chord_sequence = current_progression[prog_idx]
        chord_pos = bar % 4
        base_note = root_note + chord_sequence[chord_pos]
        
        # Palm muted power chords
        for beat in range(4):
            velocity = clamp_velocity(random.randint(100, 115))
            for interval in current_voicing:
                midi.addNote(0, 0, base_note + interval, time + beat, 0.4, velocity)
        time += 4

    # Track 2: Fast Bass (Channel 2)
    time = 0
    bass_patterns = [
        [0, 0, 0, 0, 7, 7, 0, 0],      # Root-fifth pattern
        [0, 0, 7, 7, 0, 0, 7, 7],      # Alternating
        [0, 3, 7, 3, 0, 3, 7, 3],      # Walking
        [0, 0, 3, 5, 7, 5, 3, 0],      # Scale run
        [0, 7, 0, 7, 0, 7, 0, 7]       # Fast alternating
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
        velocity = clamp_velocity(random.randint(95, 110))
        midi.addNote(1, 1, note, time, 0.45, velocity)
        time += 0.5

    # Track 3: Arps/Stabs (Channel 3)
    time = 0
    stab_patterns = [
        [1, 0, 1, 0, 1, 1, 0, 0],      # Punk stab rhythm
        [1, 0, 0, 1, 0, 1, 1, 0],      # Syncopated stabs
        [1, 1, 0, 0, 1, 0, 1, 0],      # Aggressive pattern
    ]

    arp_patterns = [
        [0, 7, 12, 7, 0, 7, 12, 7],    # Power chord based
        [0, 3, 7, 12, 7, 3, 0, 3],     # Full arp up/down
        [12, 7, 3, 0, 3, 7, 12, 7],    # Descending/ascending
    ]
    
    # Randomly choose between stabs and arps
    if random.random() < 0.5:
        current_pattern = random.choice(stab_patterns)
        use_stabs = True
    else:
        current_pattern = random.choice(arp_patterns)
        use_stabs = False
    
    while time < max_time:
        bar = int(time / 4)
        prog_idx = (bar // 8) % len(current_progression)
        chord_sequence = current_progression[prog_idx]
        chord_pos = bar % 4
        root = chord_sequence[chord_pos]
        
        eighth_pos = int((time % 4.0) * 2)
        
        if use_stabs:
            if current_pattern[eighth_pos]:
                # Stab all chord tones
                velocity = clamp_velocity(random.randint(85, 100))
                for interval in current_voicing:
                    note = (root_note - 12) + interval + root  # One octave down
                    midi.addNote(2, 2, note, time, 0.3, velocity)
        else:
            # Single note arps
            if random.random() < 0.9:  # High probability to play
                note = (root_note - 12) + current_pattern[eighth_pos] + root  # One octave down
                velocity = clamp_velocity(random.randint(85, 100))
                midi.addNote(2, 2, note, time, 0.2, velocity)
                
        time += 0.5

    # Track 4: Fast Punk Drums (Channel 10)
    time = 0
    while time < max_time:
        beat = int(time % 4)
        
        # Kick on 1 and 3
        if beat in [0, 2]:
            midi.addNote(3, 9, DrumConfig.KICK, time, 0.5, 115)
            
            # Double kick variations
            if random.random() < 0.3:
                midi.addNote(3, 9, DrumConfig.KICK, time + 0.25, 0.25, 105)
        
        # Snare on 2 and 4
        if beat in [1, 3]:
            midi.addNote(3, 9, DrumConfig.SNARE, time, 0.5, 110)
        
        # Fast punk hi-hats (16ths)
        for sixteenth in range(4):
            hat_time = time + (sixteenth * 0.25)
            hat_vel = clamp_velocity(random.randint(70, 85))
            midi.addNote(3, 9, DrumConfig.HIHAT1, hat_time, 0.25, hat_vel)
        
        # Crash accents
        if time % 8 == 0:  # Every 2 bars
            midi.addNote(3, 9, DrumConfig.CRASH, time, 1.0, 100)
        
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
    output_dir = "output/poppunk90s"
    os.makedirs(output_dir, exist_ok=True)
    
    for i in range(num_patterns):
        now = datetime.now()
        filename = os.path.join(output_dir, 
            f"poppunk90s_{i+1:03d}_{now.strftime('%m%d_%H%M')}.mid")
        create_pattern(filename)

if __name__ == "__main__":
    generate_patterns()