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

def create_indieelectronica_pattern(output_file: str, bars: int = 8) -> bool:
    """Create a multi-track MIDI file with indie electronica style"""
    
    debug_print(f"Starting creation of indie electronica pattern: {output_file}")
    
    midi = MIDIFile(4, file_format=1)
    
    # Set tempo for all tracks
    tempo = 123  # Indie dance tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Bass patterns (LCD Soundsystem / Hot Chip / The Strokes style)
    synth_patterns = [
        [0, 0, 0, 0, 3, 3, 0, 0],     # LCD "Get Innocuous!" style repeated notes
        [0, 0, 7, 7, 3, 3, 0, 0],     # Hot Chip "Over and Over" style
        [0, 0, 0, 3, 5, 3, 0, 0],     # LCD "Dance Yrself Clean" style
        [0, 3, 5, 7, 7, 5, 3, 0],     # The Strokes "Hard to Explain" style movement
        [0, 0, -2, 0, 3, 3, 0, 0],    # Hot Chip "Ready for the Floor" style
        [0, 0, 3, 3, 2, 2, 0, 0],     # LCD "Us v Them" style
    ]
    
    # Common indie electronic chord progressions (root movements)
    chord_progressions = [
        [(0, 5, 3, 7), "i-v-III-VII"],          # LCD Soundsystem style minor (Dance Yrself Clean)
        [(0, 3, 5, 4), "i-III-V-IV"],           # Hot Chip style ascending
        [(0, -2, 3, 5), "i-vii-III-V"],         # The Knife style dark progression
        [(0, 5, -2, 3), "i-v-vii-III"],         # Chromatic indie style
        [(0, 4, 5, 3), "i-IV-v-III"],           # Modern indie rock
        [(0, -4, -2, 3), "i-v-vi-III"],         # Descending underground style
        # New pop electronic progressions
        [(0, 4, 9, 5), "I-IV-VI-V"],            # Uplifting Chvrches style
        [(0, 5, 7, 9), "I-V-VII-VI"],           # M83 style ascension
        [(0, 7, 5, 4), "I-VII-V-IV"],           # Passion Pit euphoric style
        [(0, 2, 4, 7), "I-II-IV-VII"],          # Modern synth-pop rising
        [(0, 5, 9, 7), "I-V-VI-VII"]            # Feel-good electronic chorus style
    ]
    
    # Choose a progression for this pattern
    current_progression, progression_name = random.choice(chord_progressions)
    debug_print(f"Using chord progression: {progression_name}")
    
    # Modern electronic chord voicings
    chord_intervals = [
        (4, 7, 11, 14),  # Major 9th
        (3, 7, 10, 14),  # Minor 9th
        (4, 7, 10, 13),  # Dominant 9th
    ]
    
    # Root notes
    root_notes = [48, 50, 52]  # Higher register for electronic feel
    root_note = random.choice(root_notes)
    current_chord = random.choice(chord_intervals)
    
    # Store chord progression for sub bass arpeggio
    chord_sequence = []
    
    # Track 0: Electronic pads/chords (Channel 1)
    time = 0
    debug_print("Generating electronic chords...")
    
    for chord_root in current_progression:
        # Add a rest
        time += 1.0
        
        base_note = root_note + chord_root
        velocity = clamp_velocity(random.randint(70, 85))  # Softer for pads
        duration = 7.0  # Long sustain
        
        # Store chord info for sub bass
        chord_sequence.append((base_note, current_chord, time, duration))
        
        # Add all chord notes simultaneously
        for interval in current_chord:
            midi.addNote(0, 0, base_note + interval, time, duration, velocity)
        
        # Move to next chord position
        time += 7.0
    
    # Track 1: Synth bass (Channel 2)
    time = 0
    debug_print("Generating synth bassline...")
    current_pattern = random.choice(synth_patterns)
    
    for bar in range(bars):
        if bar % 2 == 0 and random.random() < 0.6:
            current_pattern = random.choice(synth_patterns)
        
        for eighth in range(8):
            # Get current chord root for this time position
            chord_position = int(time / 8.0)  # Each chord is 8 beats
            if chord_position < len(current_progression):
                chord_root = current_progression[chord_position]
            else:
                chord_root = current_progression[-1]  # Use last chord
                
            note = (root_note - 24) + current_pattern[eighth] + chord_root  # 2 octaves down
            
            # Electronic velocity pattern
            if eighth % 2 == 0:
                velocity = clamp_velocity(random.randint(95, 110))
            else:
                velocity = clamp_velocity(random.randint(75, 90))
                
            midi.addNote(1, 1, note, time, 0.2, velocity)  # Shorter, punchier bass notes
            
            # Add occasional double-hits
            if random.random() < 0.15:  # Reduced probability to keep sparse
                # Double-hit: Quick repetition of the same note
                second_velocity = clamp_velocity(random.randint(60, 75))  # Slightly softer repeat
                midi.addNote(1, 1, note, time + 0.25, 0.15, second_velocity)
                
            time += 0.5
    
    # Track 2: Sub bass arpeggio (Channel 3)
    debug_print("Generating sub bass arpeggio...")
    
    # Arpeggio patterns (in intervals relative to root)
    arp_patterns = [
        [0, 7, 3, 7],  # Simple up pattern
        [0, 3, 7, 3],  # Up-down pattern
        [0, 7, 3, 0],  # Down pattern
    ]
    
    current_arp = random.choice(arp_patterns)
    
    for chord_info in chord_sequence:
        base_note, chord_intervals, start_time, duration = chord_info
        steps = int(duration * 2)  # Two arp notes per beat
        
        for step in range(steps):
            arp_index = step % len(current_arp)
            note = (base_note - 24) + current_arp[arp_index]  # 2 octaves down
            
            # Vary velocity for groove
            velocity = clamp_velocity(random.randint(75, 90))
            step_duration = 0.5  # Eighth notes
            
            midi.addNote(2, 2, note, start_time + (step * step_duration), 
                        step_duration * 0.8, velocity)  # Slightly shorter for separation
            
        # Occasionally change arp pattern
        if random.random() < 0.3:
            current_arp = random.choice(arp_patterns)
    
    # Track 3: Electronic drums (Channel 10)
    time = 0
    debug_print("Generating electronic drums...")

    # Simple four-on-the-floor pattern
    for beat in range(bars * 8):
        position = beat % 8
        
        # Kick on every quarter note (four-on-the-floor)
        if position % 2 == 0:  # Every quarter note
            velocity = clamp_velocity(random.randint(100, 115))
            midi.addNote(3, 9, DrumConfig.KICK, time, 0.4, velocity)
        
        # Snare on 2 and 4
        if position in [2, 6]:  # Beats 2 and 4
            velocity = clamp_velocity(random.randint(90, 105))
            midi.addNote(3, 9, DrumConfig.SNARE, time, 0.4, velocity)
        
        # Add hi-hats with electronic shuffle
        hat_velocity = clamp_velocity(random.randint(60, 75))
        if position % 2 == 0:
            midi.addNote(3, 9, DrumConfig.HIHAT1, time, 0.2, hat_velocity)
            # Add shuffle note
            if random.random() < 0.4:
                shuffle_vel = clamp_velocity(random.randint(40, 55))
                midi.addNote(3, 9, DrumConfig.HIHAT1, time + 0.25, 0.2, shuffle_vel)
        else:
            if random.random() < 0.7:  # 70% chance for offbeat hats
                midi.addNote(3, 9, DrumConfig.HIHAT2, time, 0.3, hat_velocity - 10)
        
        time += 0.5
    
    debug_print("Pattern generation complete")
    
    # Create output directory
    os.makedirs("output/indieelectronica", exist_ok=True)
    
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
            debug_print("  Track 0: Electronic pads (Channel 1)")
            debug_print("  Track 1: Synth bass (Channel 2)")
            debug_print("  Track 2: Sub bass arpeggio (Channel 3)")
            debug_print("  Track 3: Electronic drums (Channel 10)")
            return True
        else:
            debug_print(f"Error: File was not created: {output_file}")
            return False
            
    except Exception as e:
        debug_print(f"Error writing file: {str(e)}")
        debug_print(f"Failed to create: {output_file}")
        return False

def generate_indieelectronica_patterns(num_patterns: int = 50) -> None:
    """Generate multiple indie electronica patterns"""
    
    debug_print(f"Initializing indie electronica pattern generator")
    
    # Create output directory
    output_dir = "output/indieelectronica"
    os.makedirs(output_dir, exist_ok=True)
    
    debug_print(f"Output directory: {output_dir}")
    success_count = 0
    
    for i in range(num_patterns):
        bars = 8  # Fixed to 8 bars for complete progressions
        now = datetime.now()
        filename = os.path.join(output_dir, f"IE_full_{i+1:03d}_{now.month:02d}{now.day:02d}_{now.hour:02d}{now.minute:02d}.mid")
        
        debug_print(f"\nGenerating pattern {i+1}/{num_patterns}")
        if create_indieelectronica_pattern(filename, bars=bars):
            success_count += 1
    
    debug_print(f"\nGeneration complete!")
    debug_print(f"Successfully created {success_count} out of {num_patterns} patterns")
    debug_print(f"Files are located in: {output_dir}")

if __name__ == "__main__":
    generate_indieelectronica_patterns(50)