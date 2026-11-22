from midiutil import MIDIFile
import os
import random
from datetime import datetime
from typing import List, Tuple, Optional

def get_scale_shift() -> int:
    """Get a musically appropriate scale shift for indie electronica"""
    return random.choice([2, 3, 5, 7, -2, -3, 12, -12])  # Added octave jumps

def get_electronic_chord() -> Tuple[List[int], str]:
    """Get an electronic music chord voicing"""
    chords = [
        ([0, 4, 7, 11], "maj7"),          # Major 7th
        ([0, 4, 7, 11, 14], "maj9"),      # Major 9th
        ([0, 3, 7, 10], "min7"),          # Minor 7th
        ([0, 3, 7, 10, 14], "min9"),      # Minor 9th
        ([0, 4, 7, 10], "dom7"),          # Dominant 7th
        ([0, 4, 8], "aug"),               # Augmented
        ([0, 4, 7, 9], "maj6"),           # Major 6th
        ([0, 3, 7, 9], "min6")            # Minor 6th
    ]
    return random.choice(chords)

def get_synth_pattern() -> List[int]:
    """Get a melodic synth pattern"""
    patterns = [
        [0, 3, 7, 5, 3, 0, -2, 0],      # LCD style sequence
        [0, 0, 7, 7, 3, 3, 0, 0],       # Hot Chip style
        [0, 2, 3, 5, 7, 5, 3, 0],       # Melodic run
        [0, 7, 0, 7, 3, 7, 5, 3],       # Arpeggio style
        [0, 4, 7, 11, 7, 4, 0, -2],     # Extended pattern
        [0, 0, 12, 12, 7, 7, 3, 0]      # Octave jumps
    ]
    return random.choice(patterns)

def add_halftime_beat(midi, track, total_bars: int):
    """Add half-time beat pattern with synchronized hi-hats and independent random velocities"""
    # Include the full pattern
    for bar in range(total_bars):
        for beat in range(4):
            time = bar * 4 + beat
            
            # Kick on every 4th beat (every other downbeat)
            if beat == 0 or beat == 2:
                midi.addNote(track, 9, 36, time, 0.2, 100)  # Kick
            
            # Snare on the beats between kicks
            if beat == 1 or beat == 3:
                midi.addNote(track, 9, 38, time, 0.2, 90)  # Snare/rim
            
            # Hi-hats on every 8th note, both playing together
            for eighth in range(2):
                eighth_time = time + (eighth * 0.5)
                
                # Add shuffle at the end of the pattern
                if bar == total_bars - 1 and beat == 3 and eighth == 1:
                    eighth_time += 0.1  # Add slight delay for shuffle feel
                
                if (beat * 2 + eighth) % 2 == 0:
                    # Strong hits both at velocity 100
                    closed_velocity = 100
                    open_velocity = 100
                else:
                    # Weak hits with independent random velocities
                    closed_velocity = random.randint(25, 50)
                    open_velocity = random.randint(25, 50)
                
                # Add both hi-hats with independent velocities
                midi.addNote(track, 9, 42, eighth_time, 0.2, closed_velocity)  # Closed hi-hat
                midi.addNote(track, 9, 43, eighth_time, 0.2, open_velocity)    # Open hi-hat

def create_indie_electronica(output_file: str) -> bool:
    """Create an indie electronica track"""
    try:
        midi = MIDIFile(4, file_format=1)
        pattern_length = 8
        total_time = pattern_length * 2
        total_bars = 8
        
        # Set tempo for all tracks
        tempo = 128  # Fixed tempo at 128 BPM
        for track in range(4):
            midi.addTempo(track, 0, tempo)
        
        # Get root note and scale shift for end variation
        root_note = random.choice([36, 38, 40, 41])  # C2, D2, E2, F2
        scale_shift = get_scale_shift()
        
        # Track 0: Electronic chords (Channel 1)
        current_chord, chord_name = get_electronic_chord()
        print(f"Starting with {chord_name} chord")
        
        # Add chords with end variation
        for beat in range(int(total_time * 2)):
            time = beat * 0.5
            if beat % 2 == 1:  # Offbeat chords
                # Change chord more frequently
                if beat % 8 == 7 and random.random() < 0.4:
                    current_chord, chord_name = get_electronic_chord()
                    print(f"Changing to {chord_name} chord")
                
                # Apply scale shift in final bar
                note_shift = scale_shift if time >= (total_time - 4) else 0
                velocity = random.randint(70, 85)
                
                # Use fixed duration for last bar, variable for others
                if time >= (total_time - 4):
                    duration = 0.45
                else:
                    duration = random.uniform(0.5, 2.0)
                
                # Add electronic chord voicing
                for interval in current_chord:
                    midi.addNote(0, 0, root_note + interval + 24 + note_shift, time, duration, velocity)
        
        # Track 1: Synth bass (Channel 2)
        current_pattern = get_synth_pattern()
        for beat in range(int(total_time * 2)):
            time = beat * 0.5
            step = beat % 8
            
            # Change pattern occasionally
            if beat % 16 == 0 and random.random() < 0.6:
                current_pattern = get_synth_pattern()
            
            note_shift = scale_shift if time >= (total_time - 4) else 0
            note = root_note + current_pattern[step] + note_shift
            
            # Add velocity variation for groove
            if step % 2 == 0:
                velocity = random.randint(95, 110)
            else:
                velocity = random.randint(75, 90)
                
            # Add ghost notes occasionally
            midi.addNote(1, 1, note, time, 0.45, velocity)
            if random.random() < 0.2:
                ghost_velocity = velocity - 30
                ghost_note = note + random.choice([12, 7, 5])
                midi.addNote(1, 1, ghost_note, time + 0.25, 0.2, ghost_velocity)
        
        # Track 2: Sub bass (Channel 3) - More movement for indie electronic
        sub_pattern = [0, 0, 3, 3, 0, -2, 0, 2]  # More melodic sub movement
        for beat in range(int(total_time)):
            time = beat
            if beat % 2 == 0:  # Play every two beats
                note_shift = scale_shift if time >= (total_time - 4) else 0
                note = root_note - 12 + sub_pattern[beat % 8] + note_shift  # Octave down plus pattern
                velocity = random.randint(85, 100)
                midi.addNote(2, 2, note, time, 1.8, velocity)  # Slightly shorter than 2 beats
        
        # Track 3: Programmed drums (Channel 10)
        add_halftime_beat(midi, 3, total_bars)
        
        # Create output directory if needed
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # Write the file
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        print(f"Successfully created {output_file}")
        return True
        
    except Exception as e:
        print(f"Error creating song: {str(e)}")
        return False

def generate_patterns():
    """Generate multiple patterns"""
    output_dir = "output/indie_electronica"
    os.makedirs(output_dir, exist_ok=True)
    
    # Get current date
    now = datetime.now()
    date_str = f"{now.month:02d}{now.day:02d}"  # Format as MMDD
    
    num_patterns = 25
    created_files = []
    failed_files = []
    
    print(f"Generating {num_patterns} indie electronica patterns...")
    
    for i in range(num_patterns):
        output_file = os.path.join(output_dir, f"electronica_{date_str}_{i+1:03d}.mid")
        print(f"\nGenerating pattern {i+1}/{num_patterns}")
        success = create_indie_electronica(output_file)
        
        if success and os.path.exists(output_file):
            created_files.append(output_file)
            file_size = os.path.getsize(output_file)
            print(f"Successfully created: {output_file}")
            print(f"File size: {file_size} bytes")
        else:
            failed_files.append(output_file)
            print(f"Failed to create: {output_file}")
    
    # Final summary
    print("\nGeneration Complete")
    print(f"Successfully created: {len(created_files)} files")
    if created_files:
        print("Created files:")
        for file in created_files:
            print(f"  - {os.path.basename(file)}")
    
    if failed_files:
        print("\nFailed to create:")
        for file in failed_files:
            print(f"  - {os.path.basename(file)}")

if __name__ == "__main__":
    generate_patterns()