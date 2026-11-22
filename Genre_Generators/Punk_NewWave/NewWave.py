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

def create_newwave_pattern(output_file: str, bars: int = 4) -> bool:
    """Create a multi-track MIDI file with new wave style variations"""
    
    debug_print(f"Starting creation of new wave pattern: {output_file}")
    
    midi = MIDIFile(4, file_format=1)
    
    # Set tempo for all tracks
    tempo = 128
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # New Wave bassline patterns
    melodic_patterns = [  # Blue Monday / Age of Consent style
        [0, 3, 7, 10, 12, 10, 7, 3],  # Melodic run
        [0, 3, 5, 7, 5, 3, 0, -2],    # Moving melody
        [0, None, 7, None, 12, None, 7, None],  # Wide intervals
    ]
    
    rhythmic_patterns = [  # Love Will Tear Us Apart / Just Like Heaven style
        [0, 0, 3, 3, 0, 0, -2, -2],  # Pulsing
        [0, 0, 0, 0, 3, 3, 5, 5],    # Rising pulses
        [0, 2, 0, 2, 3, 5, 3, 0],    # Mixed rhythm
    ]
    
    sequence_patterns = [  # Depeche Mode style
        [0, 3, 7, 3, 0, 3, 7, 3],    # Sequence
        [0, 4, 7, 4, 0, 4, 7, 4],    # Major sequence
        [0, 3, 7, 10, 7, 3, 0, -2],  # Descending sequence
    ]
    
    # New Wave chord patterns (more active than post-punk)
    chord_patterns = [
        [1, 0, 1, 0, 1, 0, 1, 0],  # Regular stabs
        [1, 1, 0, 1, 0, 1, 1, 0],  # Synth pattern
        [1, 0, 0, 1, 1, 0, 1, 1],  # New Order style
    ]
    
    # New Wave chord intervals (mix of major/minor)
    dyad_intervals = [
        (4, 7),   # Major third and fifth
        (3, 7),   # Minor third and fifth
        (4, 11),  # Major third and major seventh
        (7, 12),  # Fifth and octave
    ]
    
    # New Wave drum patterns
    kick_pattern = [1, 0, 0, 0, 1, 0, 0, 0]  # Four-on-floor
    snare_pattern = [0, 0, 1, 0, 0, 0, 1, 0]  # Basic snare
    hihat_pattern = [1, 1, 1, 1, 1, 1, 1, 1]  # Straight eighths
    
    # Root notes (wider range for new wave)
    root_notes = [36, 38, 40, 43]  # C2 to G2
    root_note = random.choice(root_notes)
    current_dyad = random.choice(dyad_intervals)
    
    # Choose key change interval for last bar
    key_change = random.choice([2, -2, 3, -3])
    
    # Track 0: New Wave chords (Channel 1)
    time = 0
    debug_print("Generating new wave chords...")
    current_chord_pattern = random.choice(chord_patterns)
    
    for beat in range(bars * 8):
        position = beat % 8
        bar_number = beat // 8
        
        # Change chord pattern every 4 bars with 50% chance
        if beat % 32 == 0 and random.random() < 0.5:
            current_chord_pattern = random.choice(chord_patterns)
            current_dyad = random.choice(dyad_intervals)
            
        if current_chord_pattern[position]:
            note_offset = key_change if beat >= (bars - 1) * 8 else 0
            base_note = root_note + note_offset
            
            # Electronic velocity feel
            velocity = clamp_velocity(random.randint(80, 95))
            
            for interval in current_dyad:
                midi.addNote(0, 0, base_note + interval, time, 0.4, velocity)
                
        time += 0.5
    
    # Track 1: Main bassline with variations (Channel 2)
    time = 0
    debug_print("Generating main bassline with variations...")
    current_pattern = random.choice(melodic_patterns)
    current_style = 'melodic'
    
    for beat in range(bars * 8):
        position = beat % 8
        bar_number = beat // 8
        
        # Change pattern style every 2 bars with 70% chance
        if beat % 16 == 0 and random.random() < 0.7:
            styles = ['melodic', 'rhythmic', 'sequence']
            weights = [0.4, 0.3, 0.3]  # Favor melodic patterns slightly
            new_style = random.choices(styles, weights=weights)[0]
            
            if new_style == 'melodic':
                current_pattern = random.choice(melodic_patterns)
            elif new_style == 'rhythmic':
                current_pattern = random.choice(rhythmic_patterns)
            else:
                current_pattern = random.choice(sequence_patterns)
            current_style = new_style
        
        if current_pattern[position] is not None:
            note_offset = key_change if beat >= (bars - 1) * 8 else 0
            note = root_note + current_pattern[position] + note_offset
            
            # Vary velocity based on pattern type
            if current_style == 'melodic':
                velocity = clamp_velocity(random.randint(85, 100))
            elif current_style == 'rhythmic':
                velocity = clamp_velocity(random.randint(90, 105))
            else:  # sequence
                velocity = clamp_velocity(random.randint(80, 95))
                
            midi.addNote(1, 1, note, time, 0.4, velocity)
            
        time += 0.5
    
    # Track 2: Held bassline (Channel 3)
    time = 0
    debug_print("Generating held bassline...")
    for beat in range(bars * 8):
        position = beat % 8
        if position in [0, 4] and random.random() < 0.7:  # 70% chance for held notes
            note_offset = key_change if beat >= (bars - 1) * 8 else 0
            note = root_note + (current_pattern[position] if current_pattern[position] is not None else 0) + note_offset
            velocity = clamp_velocity(random.randint(75, 90))
            # Longer notes for new wave feel
            midi.addNote(2, 2, note, time, 1.5, velocity)
        time += 0.5
    
    # Track 3: New Wave drums (Channel 10)
    time = 0
    debug_print("Generating drum pattern...")
    for beat in range(bars * 8):
        position = beat % 8
        
        # Electronic drum feel
        if kick_pattern[position]:
            midi.addNote(3, 9, DrumConfig.KICK, time, 0.4, clamp_velocity(120))
        
        if snare_pattern[position]:
            # Gated reverb effect through velocity
            velocity = clamp_velocity(random.randint(100, 115))
            midi.addNote(3, 9, DrumConfig.SNARE, time, 0.4, velocity)
            # Add ghost note for gated effect
            midi.addNote(3, 9, DrumConfig.SNARE, time + 0.2, 0.1, velocity - 40)
        
        if hihat_pattern[position]:
            velocity = clamp_velocity(85 if position % 2 == 0 else 70)
            midi.addNote(3, 9, DrumConfig.HIHAT1, time, 0.4, velocity)
            
            # Add electronic hi-hat variation
            if random.random() < 0.3:
                velocity = clamp_velocity(random.randint(60, 75))
                midi.addNote(3, 9, DrumConfig.HIHAT2, time + 0.25, 0.2, velocity)
    
        time += 0.5
    
    debug_print("Pattern generation complete")
    
    # Create output directory if it doesn't exist
    os.makedirs("output/newwave", exist_ok=True)
    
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
            debug_print("  Track 0: New Wave chords (Channel 1)")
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

def generate_newwave_patterns(num_patterns: int = 50) -> None:
    """Generate multiple new wave patterns"""
    
    debug_print(f"Initializing new wave pattern generator")
    
    # Create output directory
    output_dir = "output/newwave"
    os.makedirs(output_dir, exist_ok=True)
    
    debug_print(f"Output directory: {output_dir}")
    success_count = 0
    
    for i in range(num_patterns):
        bars = random.choice([4, 8])
        now = datetime.now()
        filename = os.path.join(output_dir, f"NW_full_{i+1:03d}_{now.month:02d}{now.day:02d}.mid")
        
        debug_print(f"\nGenerating pattern {i+1}/{num_patterns}")
        if create_newwave_pattern(filename, bars=bars):
            success_count += 1
    
    debug_print(f"\nGeneration complete!")
    debug_print(f"Successfully created {success_count} out of {num_patterns} patterns")
    debug_print(f"Files are located in: {output_dir}")

if __name__ == "__main__":
    generate_newwave_patterns(50)