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
    HIHAT1: int = 42    # F#1
    HIHAT2: int = 43    # G1

def clamp_velocity(velocity: int) -> int:
    """Keep velocity in valid MIDI range"""
    return max(0, min(127, velocity))

def debug_print(message: str):
    """Print debug message with timestamp"""
    now = datetime.now()
    timestamp = now.strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")

def create_disco_pattern(output_file: str, bars: int = 4) -> bool:
    """Create a multi-track MIDI file with chords, bassline, held bass, and drums"""
    
    debug_print(f"Starting creation of disco pattern: {output_file}")
    
    # Create type 1 MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    
    # Set tempo for all tracks
    tempo = 128
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Bass patterns (relative to root note)
    bass_patterns = [
        [0, None, 3, 0, 2, None, 5, None],  # Funky with rests
        [0, None, 2, 3, 5, 3, None, 0],  # Rising and falling
        [0, None, -2, None, 0, 2, None, 3],  # Syncopated
    ]
    
    # Chord patterns (when to trigger dyads)
    chord_patterns = [
        [1, 0, 1, 0, 1, 0, 1, 0],  # Classic disco chords
        [1, 0, 0, 1, 1, 0, 0, 1],  # Syncopated
        [1, 0, 1, 1, 0, 1, 0, 1],  # More rhythmic
    ]
    
    # Intervals for dyads (relative to bass note)
    dyad_intervals = [
        (4, 10),  # Third and seventh
        (7, 10),  # Fifth and seventh
        (3, 7),   # Minor third and fifth
    ]
    
    # Drum patterns
    kick_pattern = [1, 0, 0, 0, 1, 0, 0, 0]  # Four-on-floor
    snare_pattern = [0, 0, 1, 0, 0, 0, 1, 0]  # Basic snare
    hihat_pattern = [1, 1, 1, 1, 1, 1, 1, 1]  # Eighth notes
    
    # Root notes
    root_notes = [36, 38, 40]  # C2, D2, E2
    root_note = random.choice(root_notes)
    current_pattern = random.choice(bass_patterns)
    current_chord_pattern = random.choice(chord_patterns)
    current_dyad = random.choice(dyad_intervals)
    
    # Choose key change interval for last bar
    key_change = random.choice([2, -2, 3, -3])
    
    # Track 0: Dyad chords (Channel 1)
    time = 0
    debug_print("Generating disco chords...")
    for beat in range(bars * 8):
        position = beat % 8
        if current_chord_pattern[position] and current_pattern[position] is not None:
            # Apply key change only in last bar
            note_offset = key_change if beat >= (bars - 1) * 8 else 0
            base_note = root_note + current_pattern[position] + note_offset
            # Add both notes of the dyad
            velocity = clamp_velocity(random.randint(70, 85))
            for interval in current_dyad:
                midi.addNote(0, 0, base_note + interval, time, 0.4, velocity)
        time += 0.5
    
    # Track 1: Main bassline (Channel 2)
    time = 0
    debug_print("Generating main bassline...")
    for beat in range(bars * 8):
        position = beat % 8
        if current_pattern[position] is not None:
            note_offset = key_change if beat >= (bars - 1) * 8 else 0
            note = root_note + current_pattern[position] + note_offset
            velocity = clamp_velocity(random.randint(85, 100))
            midi.addNote(1, 1, note, time, 0.4, velocity)
        time += 0.5
    
    # Track 2: Held bassline (Channel 3)
    time = 0
    debug_print("Generating held bassline...")
    for beat in range(bars * 8):
        position = beat % 8
        if position in [0, 4] and current_pattern[position] is not None:
            note_offset = key_change if beat >= (bars - 1) * 8 else 0
            note = root_note + current_pattern[position] + note_offset
            velocity = clamp_velocity(random.randint(85, 100))
            midi.addNote(2, 2, note, time, 1.0, velocity)
        time += 0.5
    
    # Track 3: Drums (Channel 10)
    time = 0
    debug_print("Generating drum pattern...")
    for beat in range(bars * 8):
        position = beat % 8
        
        if kick_pattern[position]:
            midi.addNote(3, 9, DrumConfig.KICK, time, 0.4, clamp_velocity(115))
        
        if snare_pattern[position]:
            midi.addNote(3, 9, DrumConfig.SNARE, time, 0.4, clamp_velocity(110))
        
        if hihat_pattern[position]:
            if beat % 2 == 0:
                velocity = clamp_velocity(random.randint(40, 60))
            else:
                velocity = clamp_velocity(100)
            midi.addNote(3, 9, DrumConfig.HIHAT1, time, 0.4, velocity)
            
            if beat % 2 == 0:
                velocity = clamp_velocity(random.randint(40, 60))
            else:
                velocity = clamp_velocity(100)
            midi.addNote(3, 9, DrumConfig.HIHAT2, time + 0.02, 0.4, velocity)
        
        time += 0.5
    
    debug_print("Pattern generation complete")
    
    # Create output directory if it doesn't exist
    os.makedirs("output/disco", exist_ok=True)
    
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
            debug_print("  Track 0: Dyad chords (Channel 1)")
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

def generate_disco_patterns(num_patterns: int = 50) -> None:
    """Generate multiple disco patterns"""
    
    debug_print(f"Initializing disco pattern generator")
    
    # Create output directory
    output_dir = "output/disco"
    os.makedirs(output_dir, exist_ok=True)
    
    debug_print(f"Output directory: {output_dir}")
    success_count = 0
    
    for i in range(num_patterns):
        bars = random.choice([4, 8])
        now = datetime.now()
        filename = os.path.join(output_dir, f"DC_full_{i+1:03d}_{now.month:02d}{now.day:02d}.mid")
        
        debug_print(f"\nGenerating pattern {i+1}/{num_patterns}")
        if create_disco_pattern(filename, bars=bars):
            success_count += 1
    
    debug_print(f"\nGeneration complete!")
    debug_print(f"Successfully created {success_count} out of {num_patterns} patterns")
    debug_print(f"Files are located in: {output_dir}")

if __name__ == "__main__":
    generate_disco_patterns(50)
