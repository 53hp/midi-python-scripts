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

def create_postpunk_pattern(output_file: str, bars: int = 4) -> bool:
    """Create a multi-track MIDI file with post-punk style variations"""
    
    debug_print(f"Starting creation of post-punk pattern: {output_file}")
    
    midi = MIDIFile(4, file_format=1)
    
    # Set tempo for all tracks
    tempo = 128
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Post-punk bassline patterns
    drive_patterns = [  # Driving patterns
        [0, 0, 0, 0, 0, 0, 0, 0],  # Straight eighths
        [0, 0, -2, -2, 0, 0, -2, -2],  # Simple alternating
        [0, 2, 3, 2, 0, -2, 0, -2],  # Joy Division style
    ]
    
    melodic_patterns = [  # More melodic patterns
        [0, 2, 3, 5, 3, 2, 0, -2],  # Walking line
        [0, None, 3, None, 5, 3, None, 0],  # Sparse melody
        [0, -2, 0, 2, 3, 5, 3, 0],  # Rising and falling
    ]
    
    high_patterns = [  # Higher register variations
        [12, 10, 8, 7, 5, 3, 0, 0],  # Descending run
        [7, None, 10, None, 12, None, 7, None],  # High accents
        [7, 5, 7, 8, 7, 5, 3, 0],  # High melody
    ]
    
    # Post-punk chord patterns (minimal)
    chord_patterns = [
        [1, 0, 0, 1, 0, 0, 1, 0],  # Sparse
        [1, 0, 1, 0, 1, 0, 0, 0],  # Front-loaded
        [0, 0, 1, 0, 0, 0, 1, 1],  # End accents
    ]
    
    # Dark post-punk intervals
    dyad_intervals = [
        (3, 7),   # Minor third and fifth
        (7, 10),  # Fifth and minor seventh
        (3, 10),  # Minor third and minor seventh
    ]
    
    # Post-punk drum patterns
    kick_pattern = [1, 0, 1, 0, 1, 0, 1, 0]  # Driving kick
    snare_pattern = [0, 0, 1, 0, 0, 0, 1, 0]  # Basic snare
    hihat_pattern = [1, 1, 1, 1, 1, 1, 1, 1]  # Straight eighths
    
    # Root notes (lower for post-punk)
    root_notes = [33, 35, 36]  # A1, B1, C2
    root_note = random.choice(root_notes)
    current_dyad = random.choice(dyad_intervals)
    
    # Choose key change interval for last bar
    key_change = random.choice([2, -2, 3, -3])
    
    # Track 0: Post-punk chords (Channel 1)
    time = 0
    debug_print("Generating post-punk chords...")
    current_chord_pattern = random.choice(chord_patterns)
    
    for beat in range(bars * 8):
        position = beat % 8
        bar_number = beat // 8
        
        # Change chord pattern occasionally
        if beat % 16 == 0 and random.random() < 0.3:
            current_chord_pattern = random.choice(chord_patterns)
            
        if current_chord_pattern[position]:
            note_offset = key_change if beat >= (bars - 1) * 8 else 0
            base_note = root_note + note_offset
            
            velocity = clamp_velocity(random.randint(70, 85))
            for interval in current_dyad:
                midi.addNote(0, 0, base_note + interval, time, 0.4, velocity)
                
        time += 0.5
    
    # Track 1: Main bassline with variations (Channel 2)
    time = 0
    debug_print("Generating main bassline with variations...")
    current_pattern = random.choice(drive_patterns)
    
    for beat in range(bars * 8):
        position = beat % 8
        bar_number = beat // 8
        
        # Introduce variations based on bar number
        if bar_number % 2 == 0:
            if beat % 16 == 0:  # Every two bars
                if random.random() < 0.7:  # 70% chance to change pattern type
                    pattern_type = random.choice(['drive', 'melodic', 'high'])
                    if pattern_type == 'drive':
                        current_pattern = random.choice(drive_patterns)
                    elif pattern_type == 'melodic':
                        current_pattern = random.choice(melodic_patterns)
                    else:
                        current_pattern = random.choice(high_patterns)
        
        if current_pattern[position] is not None:
            note_offset = key_change if beat >= (bars - 1) * 8 else 0
            note = root_note + current_pattern[position] + note_offset
            
            # Vary velocity based on pattern type
            if current_pattern in drive_patterns:
                velocity = clamp_velocity(random.randint(90, 105))
            elif current_pattern in high_patterns:
                velocity = clamp_velocity(random.randint(75, 90))
            else:
                velocity = clamp_velocity(random.randint(85, 100))
                
            midi.addNote(1, 1, note, time, 0.4, velocity)
            
        time += 0.5
    
    # Track 2: Held bassline (Channel 3)
    time = 0
    debug_print("Generating held bassline...")
    for beat in range(bars * 8):
        position = beat % 8
        if position in [0, 4] and random.random() < 0.8:  # 80% chance for held notes
            note_offset = key_change if beat >= (bars - 1) * 8 else 0
            note = root_note + (current_pattern[position] if current_pattern[position] is not None else 0) + note_offset
            velocity = clamp_velocity(random.randint(75, 90))
            midi.addNote(2, 2, note, time, 1.0, velocity)
        time += 0.5
    
    # Track 3: Post-punk drums (Channel 10)
    time = 0
    debug_print("Generating drum pattern...")
    for beat in range(bars * 8):
        position = beat % 8
        
        if kick_pattern[position]:
            midi.addNote(3, 9, DrumConfig.KICK, time, 0.4, clamp_velocity(115))
        
        if snare_pattern[position]:
            midi.addNote(3, 9, DrumConfig.SNARE, time, 0.4, clamp_velocity(110))
        
        if hihat_pattern[position]:
            velocity = clamp_velocity(90 if position % 2 == 0 else 70)
            midi.addNote(3, 9, DrumConfig.HIHAT1, time, 0.4, velocity)
            
            if random.random() < 0.4:  # 40% chance for second hihat
                velocity = clamp_velocity(random.randint(60, 75))
                midi.addNote(3, 9, DrumConfig.HIHAT2, time + 0.1, 0.3, velocity)
    
        time += 0.5
    
    debug_print("Pattern generation complete")
    
    # Create output directory if it doesn't exist
    os.makedirs("output/postpunk", exist_ok=True)
    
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
            debug_print("  Track 0: Post-punk chords (Channel 1)")
            debug_print("  Track 1: Main bassline (Channel 2)")
            debug_print("  Track 2: Held bassline (Channel 3)")
            debug_print("  Track 3: Drums (Channel 10)")
            return True
        else:
            debug_print(f"Error: File was not created: {output_file}")
            return False
            
    except Exception as e:
        debug_print(f"Error writing file: {str(e)}")
        debug_print(f"Failed to create: {output_file}")
        return False

def generate_postpunk_patterns(num_patterns: int = 50) -> None:
    """Generate multiple post-punk patterns"""
    
    debug_print(f"Initializing post-punk pattern generator")
    
    # Create output directory
    output_dir = "output/postpunk"
    os.makedirs(output_dir, exist_ok=True)
    
    debug_print(f"Output directory: {output_dir}")
    success_count = 0
    
    for i in range(num_patterns):
        bars = random.choice([4, 8])
        now = datetime.now()
        filename = os.path.join(output_dir, f"PP_full_{i+1:03d}_{now.month:02d}{now.day:02d}.mid")
        
        debug_print(f"\nGenerating pattern {i+1}/{num_patterns}")
        if create_postpunk_pattern(filename, bars=bars):
            success_count += 1
    
    debug_print(f"\nGeneration complete!")
    debug_print(f"Successfully created {success_count} out of {num_patterns} patterns")
    debug_print(f"Files are located in: {output_dir}")

if __name__ == "__main__":
    generate_postpunk_patterns(50)