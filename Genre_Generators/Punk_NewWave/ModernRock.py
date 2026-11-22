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

def create_modernrock_pattern(output_file: str, bars: int = 8) -> bool:  # Default to 8 bars for complete progressions
    """Create a multi-track MIDI file with modern rock style and sustained 8th note bass"""
    
    debug_print(f"Starting creation of modern rock pattern: {output_file}")
    
    midi = MIDIFile(4, file_format=1)
    
    # Set tempo for all tracks
    tempo = 128
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Bass progressions - each note will be played for 16 eighth notes (2 bars)
    bass_progressions = [
        [0, 3, 5, 7],    # Basic progression
        [0, 2, 5, 3],    # Modern rock progression
        [0, 5, 3, 2],    # Descending progression
        [0, 2, 3, 5],    # Rising progression
    ]
    
    # Chord patterns with longer durations
    chord_patterns = [
        [(0, 4.0), None, None, None],  # Full bar
        [(0, 2.0), None, (7, 2.0), None],  # Half bars
        [(0, 2.0), None, (5, 1.0), (3, 1.0)],  # Mix of half and quarter
    ]
    
    # Modern rock chord voicings
    chord_intervals = [
        (4, 7, 11),  # Major 7th
        (3, 7, 10),  # Minor 7th
        (4, 7, 10),  # Dominant 7th
    ]
    
    # Root notes
    root_notes = [40, 38, 36]  # E2, D2, C2
    root_note = random.choice(root_notes)
    current_chord = random.choice(chord_intervals)
    
    # Choose key change interval for last bar
    key_change = random.choice([2, -2, 3, -3])
    
    # Track 0: Modern rock chords with longer durations (Channel 1)
    time = 0
    debug_print("Generating sustained chords...")
    current_chord_pattern = random.choice(chord_patterns)
    
    for bar in range(bars):
        for chord_step, pattern in enumerate(current_chord_pattern):
            if pattern is not None:
                note_offset, duration = pattern
                if bar == bars - 1:  # Last bar key change
                    note_offset += key_change
                
                base_note = root_note + note_offset
                velocity = clamp_velocity(random.randint(80, 95))
                
                # Add sustained chord voicings
                for interval in current_chord:
                    midi.addNote(0, 0, base_note + interval, time, duration, velocity)
                
            time += 1.0  # Move forward one beat
        
        # Change chord pattern occasionally
        if bar % 2 == 1 and random.random() < 0.3:
            current_chord_pattern = random.choice(chord_patterns)
            current_chord = random.choice(chord_intervals)
    
    # Track 1: 8th note bassline (Channel 2)
    time = 0
    debug_print("Generating repeated 8th note bassline...")
    current_progression = random.choice(bass_progressions)
    
    for bar in range(bars):
        # Change note every 2 bars (16 eighth notes per note)
        progression_position = (bar // 2) % len(current_progression)
        note_offset = key_change if bar == bars - 1 else 0
        note = root_note + current_progression[progression_position] + note_offset
        
        # Play 8 eighth notes for this bar
        for eighth in range(8):
            if eighth % 2 == 0:
                velocity = clamp_velocity(random.randint(90, 105))  # Stronger pluck
            else:
                velocity = clamp_velocity(random.randint(70, 85))   # Weaker pluck
                
            midi.addNote(1, 1, note, time, 0.5, velocity)  # 0.5 for eighth note duration
            time += 0.5
    
    # Track 2: Held bassline (Channel 3) - Minimal for this style
    time = 0
    debug_print("Generating minimal held bass...")
    for bar in range(bars):
        if random.random() < 0.3:  # Only 30% chance for held notes
            note_offset = key_change if bar == bars - 1 else 0
            progression_position = (bar // 2) % len(current_progression)
            note = root_note + current_progression[progression_position] + note_offset
            velocity = clamp_velocity(random.randint(75, 90))
            midi.addNote(2, 2, note, time, 2.0, velocity)  # Half bar duration
        time += 4.0  # Move to next bar
    
    # Track 3: Modern rock drums (Channel 10)
    time = 0
    debug_print("Generating drum pattern...")
    
    kick_pattern = [1, 0, 0, 1, 1, 0, 0, 0]  # Standard rock kick
    snare_pattern = [0, 0, 1, 0, 0, 0, 1, 0]  # Basic snare
    hihat_pattern = [1, 1, 1, 1, 1, 1, 1, 1]  # Constant eighths
    
    total_beats = bars * 8
    for beat in range(total_beats):
        position = beat % 8
        
        if kick_pattern[position]:
            velocity = clamp_velocity(random.randint(100, 115))
            midi.addNote(3, 9, DrumConfig.KICK, time, 0.4, velocity)
        
        if snare_pattern[position]:
            velocity = clamp_velocity(random.randint(95, 110))
            midi.addNote(3, 9, DrumConfig.SNARE, time, 0.4, velocity)
        
        if hihat_pattern[position]:
            velocity = clamp_velocity(85 if position % 2 == 0 else 70)
            midi.addNote(3, 9, DrumConfig.HIHAT1, time, 0.4, velocity)
            
        time += 0.5
    
    debug_print("Pattern generation complete")
    
    # Create output directory if it doesn't exist
    os.makedirs("output/modernrock", exist_ok=True)
    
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
            debug_print("  Track 0: Sustained chords (Channel 1)")
            debug_print("  Track 1: 8th note bass (Channel 2)")
            debug_print("  Track 2: Held bass (Channel 3)")
            debug_print("  Track 3: Drums (Channel 10)")
            return True
        else:
            debug_print(f"Error: File was not created: {output_file}")
            return False
            
    except Exception as e:
        debug_print(f"Error writing file: {str(e)}")
        debug_print(f"Failed to create: {output_file}")
        return False

def generate_modernrock_patterns(num_patterns: int = 50) -> None:
    """Generate multiple modern rock patterns"""
    
    debug_print(f"Initializing modern rock pattern generator")
    
    # Create output directory
    output_dir = "output/modernrock"
    os.makedirs(output_dir, exist_ok=True)
    
    debug_print(f"Output directory: {output_dir}")
    success_count = 0
    
    for i in range(num_patterns):
        bars = 8  # Fixed to 8 bars to ensure complete bass progressions
        now = datetime.now()
        filename = os.path.join(output_dir, f"MR_full_{i+1:03d}_{now.month:02d}{now.day:02d}.mid")
        
        debug_print(f"\nGenerating pattern {i+1}/{num_patterns}")
        if create_modernrock_pattern(filename, bars=bars):
            success_count += 1
    
    debug_print(f"\nGeneration complete!")
    debug_print(f"Successfully created {success_count} out of {num_patterns} patterns")
    debug_print(f"Files are located in: {output_dir}")

if __name__ == "__main__":
    generate_modernrock_patterns(50)