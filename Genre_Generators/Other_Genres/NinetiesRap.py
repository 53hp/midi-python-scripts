from midiutil import MIDIFile
import random
from datetime import datetime
import os
from dataclasses import dataclass
from enum import Enum
from typing import List, Tuple

@dataclass
class DrumConfig:
    """Drum MIDI note numbers and defaults"""
    KICK: int = 36      # C1
    SNARE: int = 38     # D1
    HIHAT1: int = 42    # F#1 (closed)
    HIHAT2: int = 43    # G1 (open)

def clamp_velocity(velocity: int) -> int:
    """Keep velocity in valid MIDI range"""
    return max(0, min(127, velocity))

def debug_print(message: str):
    """Print debug message with timestamp"""
    now = datetime.now()
    timestamp = now.strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")

def create_90s_rap_pattern(output_file: str, bars: int = 4) -> bool:
    """Create a multi-track MIDI file with 90s rap style variations"""
    
    debug_print(f"Starting creation of 90s rap pattern: {output_file}")
    
    midi = MIDIFile(4, file_format=1)
    
    # Set tempo for all tracks
    tempo = 90  # Classic boom bap tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # 90s rap bassline patterns
    east_coast_patterns = [  # Tribe Called Quest style
        [0, None, 3, None, 5, 3, None, 0],  # Jazz influenced
        [0, None, -2, None, 0, 2, None, 3],  # Walking bass
        [0, 2, 3, 5, 3, 2, 0, None],  # Melodic
    ]
    
    west_coast_patterns = [  # Dr. Dre style
        [0, 0, 0, 0, -1, -1, -1, -1],  # G-funk slide
        [0, None, 0, None, -2, None, -2, None],  # Minimal funk
        [0, 0, -2, -2, 0, 0, 2, 2],  # Rising pattern
    ]
    
    sub_bass_patterns = [  # 808 style
        [0, None, None, None, 0, None, None, None],  # Simple pulse
        [0, None, -2, None, 0, None, 2, None],  # Moving sub
        [0, None, None, 0, -2, None, None, -2],  # Pattern sub
    ]
    
    # Jazz rap chord patterns
    chord_patterns = [
        [1, 0, 0, 1, 0, 0, 1, 0],  # Jazz stabs
        [1, None, 1, None, 1, None, 1, None],  # Rhodes style
        [1, 0, 1, 1, 0, 1, 0, 0],  # Complex jazz
    ]
    
    # Jazz/soul intervals
    chord_intervals = [
        (3, 7, 10),   # Minor 7th
        (4, 7, 11),   # Major 7th
        (3, 7, 13),   # Minor 9th
        (4, 7, 14),   # Major 9th
    ]
    
    # Root notes (low for hip hop)
    root_notes = [36, 38, 41]  # C2, D2, F2
    root_note = random.choice(root_notes)
    current_chord = random.choice(chord_intervals)
    
    # Choose key change interval for last bar
    key_change = random.choice([2, -2, 3, -3])
    
    # Track 0: Jazz/soul chords (Channel 1)
    time = 0
    debug_print("Generating jazz/soul chords...")
    current_chord_pattern = random.choice(chord_patterns)
    
    for beat in range(bars * 8):
        position = beat % 8
        bar_number = beat // 8
        
        # Change chord pattern every 4 bars
        if beat % 32 == 0 and random.random() < 0.6:
            current_chord_pattern = random.choice(chord_patterns)
            current_chord = random.choice(chord_intervals)
            
        if current_chord_pattern[position]:
            note_offset = key_change if beat >= (bars - 1) * 8 else 0
            base_note = root_note + note_offset
            
            # Jazz velocity feel
            velocity = clamp_velocity(random.randint(70, 85))
            
            # Add jazz chord voicings
            for interval in current_chord:
                midi.addNote(0, 0, base_note + interval, time, 0.4, velocity)
                
        time += 0.5
    
    # Track 1: Main bassline with variations (Channel 2)
    time = 0
    debug_print("Generating main bassline with variations...")
    current_pattern = random.choice(east_coast_patterns)
    current_style = 'east'
    
    for beat in range(bars * 8):
        position = beat % 8
        bar_number = beat // 8
        
        # Change pattern style every 4 bars
        if beat % 32 == 0:
            if random.random() < 0.6:  # 60% chance to switch styles
                if current_style == 'east':
                    current_pattern = random.choice(west_coast_patterns)
                    current_style = 'west'
                else:
                    current_pattern = random.choice(east_coast_patterns)
                    current_style = 'east'
        
        if current_pattern[position] is not None:
            note_offset = key_change if beat >= (bars - 1) * 8 else 0
            note = root_note + current_pattern[position] + note_offset
            
            # Vary velocity based on style
            if current_style == 'east':
                velocity = clamp_velocity(random.randint(85, 100))
            else:  # west coast
                velocity = clamp_velocity(random.randint(95, 110))
                
            midi.addNote(1, 1, note, time, 0.4, velocity)
            
            # Add occasional slides for west coast style
            if current_style == 'west' and random.random() < 0.2:
                slide_note = note - 1
                midi.addNote(1, 1, slide_note, time - 0.1, 0.1, velocity - 20)
        
        time += 0.5
    
    # Track 2: Sub bass / 808 (Channel 3)
    time = 0
    debug_print("Generating sub bass...")
    current_sub = random.choice(sub_bass_patterns)
    
    for beat in range(bars * 8):
        position = beat % 8
        if current_sub[position] is not None:
            note_offset = key_change if beat >= (bars - 1) * 8 else 0
            note = (root_note - 12) + current_sub[position] + note_offset  # Octave down
            velocity = clamp_velocity(random.randint(100, 115))
            midi.addNote(2, 2, note, time, 1.0, velocity)
        time += 0.5
    
    # Track 3: Boom bap drums (Channel 10)
    time = 0
    debug_print("Generating boom bap drums...")
    
    # Classic boom bap patterns
    kick_patterns = [
        [1, 0, 0, 1, 1, 0, 0, 0],  # Boom bap kick
        [1, 0, 1, 0, 1, 0, 0, 0],  # Variation 1
        [1, 0, 0, 1, 0, 0, 1, 0],  # Variation 2
    ]
    
    snare_patterns = [
        [0, 0, 1, 0, 0, 0, 1, 0],  # Classic snare
        [0, 0, 1, 0, 0, 0, 1, 1],  # With ghost note
        [0, 0, 1, 1, 0, 0, 1, 0],  # Double hit
    ]
    
    current_kick = random.choice(kick_patterns)
    current_snare = random.choice(snare_patterns)
    
    for beat in range(bars * 8):
        position = beat % 8
        
        # Change patterns occasionally for variation
        if beat % 16 == 0 and random.random() < 0.4:
            current_kick = random.choice(kick_patterns)
            current_snare = random.choice(snare_patterns)
        
        # Add kick with boom bap punch
        if current_kick[position]:
            velocity = clamp_velocity(random.randint(110, 120))
            midi.addNote(3, 9, DrumConfig.KICK, time, 0.4, velocity)
        
        # Add snare with classic vinyl feel
        if current_snare[position]:
            velocity = clamp_velocity(random.randint(95, 105))
            midi.addNote(3, 9, DrumConfig.SNARE, time, 0.4, velocity)
        
        # Add jazzy hi-hats
        if position % 2 == 0:  # Closed hat on eighths
            velocity = clamp_velocity(random.randint(60, 75))
            midi.addNote(3, 9, DrumConfig.HIHAT1, time, 0.2, velocity)
            
            # Add swing with ghost notes
            if random.random() < 0.4:
                ghost_velocity = clamp_velocity(random.randint(40, 50))
                midi.addNote(3, 9, DrumConfig.HIHAT1, time + 0.25, 0.1, ghost_velocity)
        else:  # Open hat for groove
            if random.random() < 0.6:
                velocity = clamp_velocity(random.randint(50, 65))
                midi.addNote(3, 9, DrumConfig.HIHAT2, time, 0.3, velocity)
    
        time += 0.5
    
    debug_print("Pattern generation complete")
    
    # Create output directory if it doesn't exist
    os.makedirs("output/90s_rap", exist_ok=True)
    
    # Write the file
    try:
        debug_print(f"Attempting to write file: {output_file}")
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        
        if os.path.exists(output_file):
            file_size = os.path.getsize(output_file)
            debug_print(f"Successfully created file: {output_file}")
            debug_print(f"File size: {file_size} bytes")
            debug_print("File contains 4 tracks:")
            debug_print("  Track 0: Jazz/soul chords (Channel 1)")
            debug_print("  Track 1: Main bassline (Channel 2)")
            debug_print("  Track 2: 808 sub bass (Channel 3)")
            debug_print("  Track 3: Boom bap drums (Channel 10)")
            return True
        else:
            debug_print(f"Error: File was not created: {output_file}")
            return False
            
    except Exception as e:
        debug_print(f"Error writing file: {str(e)}")
        debug_print(f"Failed to create: {output_file}")
        return False

def generate_90s_rap_patterns(num_patterns: int = 50) -> None:
    """Generate multiple 90s rap patterns"""
    
    debug_print(f"Initializing 90s rap pattern generator")
    
    # Create output directory
    output_dir = "output/90s_rap"
    os.makedirs(output_dir, exist_ok=True)
    
    debug_print(f"Output directory: {output_dir}")
    success_count = 0
    
    for i in range(num_patterns):
        bars = random.choice([4, 8])
        now = datetime.now()
        filename = os.path.join(output_dir, f"HR_full_{i+1:03d}_{now.month:02d}{now.day:02d}.mid")
        
        debug_print(f"\nGenerating pattern {i+1}/{num_patterns}")
        if create_90s_rap_pattern(filename, bars=bars):
            success_count += 1
    
    debug_print(f"\nGeneration complete!")
    debug_print(f"Successfully created {success_count} out of {num_patterns} patterns")
    debug_print(f"Files are located in: {output_dir}")

if __name__ == "__main__":
    generate_90s_rap_patterns(50)