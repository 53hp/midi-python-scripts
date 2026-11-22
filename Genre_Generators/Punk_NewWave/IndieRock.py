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

def create_indie_pattern(output_file: str, bars: int = 4) -> bool:
    """Create a multi-track MIDI file with indie rock style variations"""
    
    debug_print(f"Starting creation of indie rock pattern: {output_file}")
    
    midi = MIDIFile(4, file_format=1)
    
    # Set tempo for all tracks
    tempo = 135  # Energetic indie rock tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Indie rock bassline patterns
    driving_patterns = [  # Strokes style
        [0, 0, 2, 0, 3, 3, 0, 0],  # Steady driving
        [0, 2, 3, 2, 0, -2, 0, 2],  # Moving eighths
        [0, 0, 2, 2, 3, 3, 5, 0],  # Rising pattern
    ]
    
    melodic_patterns = [  # Arctic Monkeys style
        [0, 2, 4, 5, 7, 5, 4, 0],  # Melodic run
        [0, None, 3, 5, 7, 5, 3, None],  # Sparse melody
        [7, 5, 3, 0, 7, 5, 3, 0],  # Octave pattern
    ]
    
    garage_patterns = [  # Garage rock style
        [0, 0, 0, -2, 0, 0, 2, 3],  # Simple but effective
        [0, None, 0, None, -2, None, -2, None],  # Minimal garage
        [0, 0, -2, -2, 0, 0, 2, 2],  # Classic indie
    ]
    
    # Indie rock chord patterns
    chord_patterns = [
        [1, 0, 1, 0, 1, 0, 1, 0],  # Regular strums
        [1, 0, 0, 1, 0, 0, 1, 1],  # Syncopated
        [1, 1, 0, 0, 1, 1, 0, 0],  # Garage style
    ]
    
    # Simple power chord style intervals
    chord_intervals = [
        (7, 12),  # Power chord
        (4, 7),   # Major triad
        (3, 7),   # Minor triad
    ]
    
    # Indie rock drum patterns
    kick_patterns = [
        [1, 0, 0, 1, 1, 0, 0, 1],  # Driving kick
        [1, 0, 1, 0, 1, 0, 1, 0],  # Steady eighths
        [1, 0, 0, 1, 0, 0, 1, 0],  # Minimal
    ]
    
    snare_patterns = [
        [0, 0, 1, 0, 0, 0, 1, 0],  # Basic backbeat
        [0, 0, 1, 0, 0, 1, 1, 0],  # With fill
        [0, 0, 1, 1, 0, 0, 1, 0],  # Double hit
    ]
    
    # Root notes
    root_notes = [40, 38, 36]  # E2, D2, C2
    root_note = random.choice(root_notes)
    current_chord = random.choice(chord_intervals)
    
    # Choose key change interval for last bar
    key_change = random.choice([2, -2, 3, -3])
    
    # Track 0: Indie rock chords (Channel 1)
    time = 0
    debug_print("Generating indie rock chords...")
    current_chord_pattern = random.choice(chord_patterns)
    
    for beat in range(bars * 8):
        position = beat % 8
        bar_number = beat // 8
        
        # Change chord pattern every 4 bars
        if beat % 32 == 0 and random.random() < 0.4:
            current_chord_pattern = random.choice(chord_patterns)
            current_chord = random.choice(chord_intervals)
            
        if current_chord_pattern[position]:
            note_offset = key_change if beat >= (bars - 1) * 8 else 0
            base_note = root_note + note_offset
            
            # Add dynamic velocity for live feel
            velocity = clamp_velocity(random.randint(75, 95))
            
            # Add power chord voicings
            for interval in current_chord:
                midi.addNote(0, 0, base_note + interval, time, 0.4, velocity)
                
        time += 0.5
    
    # Track 1: Main bassline with variations (Channel 2)
    time = 0
    debug_print("Generating main bassline with variations...")
    current_pattern = random.choice(driving_patterns)
    current_style = 'driving'
    
    for beat in range(bars * 8):
        position = beat % 8
        bar_number = beat // 8
        
        # Change pattern style every 2 bars with 60% chance
        if beat % 16 == 0 and random.random() < 0.6:
            styles = ['driving', 'melodic', 'garage']
            weights = [0.4, 0.3, 0.3]
            new_style = random.choices(styles, weights=weights)[0]
            
            if new_style == 'driving':
                current_pattern = random.choice(driving_patterns)
            elif new_style == 'melodic':
                current_pattern = random.choice(melodic_patterns)
            else:
                current_pattern = random.choice(garage_patterns)
            current_style = new_style
        
        if current_pattern[position] is not None:
            note_offset = key_change if beat >= (bars - 1) * 8 else 0
            note = root_note + current_pattern[position] + note_offset
            
            # Vary velocity based on style
            if current_style == 'driving':
                velocity = clamp_velocity(random.randint(90, 105))
            elif current_style == 'melodic':
                velocity = clamp_velocity(random.randint(80, 95))
            else:  # garage
                velocity = clamp_velocity(random.randint(95, 110))
                
            # Add note with slight timing variations for human feel
            timing_variation = random.uniform(-0.01, 0.01)
            midi.addNote(1, 1, note, time + timing_variation, 0.4, velocity)
            
            # Add occasional octave jumps
            if random.random() < 0.1:
                jump_note = note + 12
                jump_velocity = velocity - 20
                midi.addNote(1, 1, jump_note, time + 0.25, 0.2, jump_velocity)
        
        time += 0.5
    
    # Track 2: Held bassline (Channel 3)
    time = 0
    debug_print("Generating held bassline...")
    for beat in range(bars * 8):
        position = beat % 8
        # Add held notes less frequently for indie rock
        if position == 0 and random.random() < 0.5:
            note_offset = key_change if beat >= (bars - 1) * 8 else 0
            note = root_note + (current_pattern[position] if current_pattern[position] is not None else 0) + note_offset
            velocity = clamp_velocity(random.randint(70, 85))
            midi.addNote(2, 2, note, time, 2.0, velocity)
        time += 0.5
    
    # Track 3: Indie rock drums (Channel 10)
    time = 0
    debug_print("Generating drum pattern...")
    current_kick = random.choice(kick_patterns)
    current_snare = random.choice(snare_patterns)
    
    for beat in range(bars * 8):
        position = beat % 8
        
        # Add dynamic drums
        if current_kick[position]:
            # Add slight velocity variations for live feel
            velocity = clamp_velocity(random.randint(100, 115))
            midi.addNote(3, 9, DrumConfig.KICK, time, 0.4, velocity)
        
        if current_snare[position]:
            velocity = clamp_velocity(random.randint(95, 110))
            midi.addNote(3, 9, DrumConfig.SNARE, time, 0.4, velocity)
        
        # Hi-hats with dynamic pattern
        if position % 2 == 0:  # Closed hat
            velocity = clamp_velocity(random.randint(70, 85))
            midi.addNote(3, 9, DrumConfig.HIHAT1, time, 0.2, velocity)
            
            # Add ghost notes for groove
            if random.random() < 0.3:
                ghost_velocity = clamp_velocity(random.randint(40, 55))
                midi.addNote(3, 9, DrumConfig.HIHAT1, time + 0.25, 0.2, ghost_velocity)
        else:  # Open hat occasionally
            if random.random() < 0.4:
                velocity = clamp_velocity(random.randint(60, 75))
                midi.addNote(3, 9, DrumConfig.HIHAT2, time, 0.3, velocity)
        
        time += 0.5
    
    debug_print("Pattern generation complete")
    
    # Create output directory if it doesn't exist
    os.makedirs("output/indierock", exist_ok=True)
    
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
            debug_print("  Track 0: Indie rock chords (Channel 1)")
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

def generate_indie_patterns(num_patterns: int = 50) -> None:
    """Generate multiple indie rock patterns"""
    
    debug_print(f"Initializing indie rock pattern generator")
    
    # Create output directory
    output_dir = "output/indierock"
    os.makedirs(output_dir, exist_ok=True)
    
    debug_print(f"Output directory: {output_dir}")
    success_count = 0
    
    for i in range(num_patterns):
        bars = random.choice([4, 8])
        now = datetime.now()
        filename = os.path.join(output_dir, f"IR_full_{i+1:03d}_{now.month:02d}{now.day:02d}.mid")
        
        debug_print(f"\nGenerating pattern {i+1}/{num_patterns}")
        if create_indie_pattern(filename, bars=bars):
            success_count += 1
    
    debug_print(f"\nGeneration complete!")
    debug_print(f"Successfully created {success_count} out of {num_patterns} patterns")
    debug_print(f"Files are located in: {output_dir}")

if __name__ == "__main__":
    generate_indie_patterns(50)