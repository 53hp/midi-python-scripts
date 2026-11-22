from midiutil import MIDIFile
import os
import random
from datetime import datetime
import glob
from typing import List, Tuple, Optional

def get_power_chord() -> Tuple[List[int], str]:
    """Get punk power chord voicings"""
    chords = [
        ([0, 7], "power"),        # Power chord
        ([0, 7, 12], "power8"),   # Power chord with octave
        ([0, 7, 12, 14], "add9"), # Power chord with 9th
        ([0, 12,], "add9"),
        ([-5, 0], "add9"), 
    ]
    return random.choice(chords)

def get_punk_bass_sequence(is_chorus: bool) -> List[int]:
    """Get punk bass notes (relative to root)"""
    if is_chorus:
        return random.choice([
            [0, 2, 3, 5],     # Ascending
            [0, 3, 5, 3],     # Up and down
            [0, 5, 3, 0],     # Descending
        ])
    else:
        return random.choice([
            [0, 2, 0, -2],    # Simple verse movement
            [0, 3, 0, 2],     # Alternative verse
            [0, -2, 0, 2],    # Back and forth
        ])

def get_arp_pattern(chord: List[int], is_chorus: bool) -> List[int]:
    """Generate arpeggiator pattern from chord tones"""
    if is_chorus:
        patterns = [
            lambda x: x * 2,                    # Up octave
            lambda x: x + [x[0] + 12, x[1] + 12],  # Up with octave jump
            lambda x: x + [x[-1] + 7, x[0] + 12],  # Up with fifth and octave
        ]
    else:
        patterns = [
            lambda x: x,                        # Basic
            lambda x: x + [x[0] + 12],         # Up octave at end
            lambda x: x + [x[-1] + 7],         # Up fifth at end
        ]
    
    pattern_func = random.choice(patterns)
    return pattern_func(chord)

def clamp_note_to_g2(note: int) -> int:
    """Ensure note doesn't exceed G2 (43)"""
    while note > 43:  # G2
        note -= 12
    return note

def add_halftime_beat(midi, track, total_bars: int):
    """Add half-time beat pattern with synchronized hi-hats and independent random velocities"""
    # Include the full 8 bars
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
                    closed_velocity = random.randint(40, 60)
                    open_velocity = random.randint(0, 40)
                
                # Add both hi-hats with independent velocities
                midi.addNote(track, 9, 42, eighth_time, 0.25, closed_velocity)  # Closed hi-hat
                midi.addNote(track, 9, 43, eighth_time, 0.25, open_velocity)    # Open hi-hat

def create_punk(output_file: str) -> bool:
    """Create a punk track with verse-chorus structure"""
    try:
        midi = MIDIFile(4, file_format=1)  # 4 tracks: power chords, bass, arp, drums
        total_bars = 8    # 8 bars total
        
        # Set fixed tempo at 128 BPM
        tempo = 128
        for track in range(4):
            midi.addTempo(track, 0, tempo)
        
        # Get root note
        root_note = random.choice([31, 36, 38, 41, 43])  # G1, C2, D2
        print(f"Root note: {root_note}")
        
        # Track 0: Power Chords (Channel 1)
        verse_chord = get_power_chord()
        chorus_chord = get_power_chord()
        print(f"Verse chord: {verse_chord[1]}, Chorus chord: {chorus_chord[1]}")
        
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 6  # Adjust chorus to fit 8-bar pattern
            current_chord = chorus_chord if is_chorus else verse_chord
            
            # Add power chords on downbeats
            for beat in range(4):
                time = bar * 4 + beat
                velocity = random.randint(100, 115) if is_chorus else random.randint(90, 105)
                duration = 0.9 if bar >= total_bars - 1 else random.uniform(0.8, 1.2)
                
                for interval in current_chord[0]:
                    midi.addNote(0, 0, root_note + interval + 12, time, duration, velocity)  # Track 0, Channel 1
        
        # Track 1: Main Bass (Channel 2)
        for bar in range(0, total_bars, 2):  # Process 2 bars at a time
            is_chorus = 4 <= bar < 6
            bass_sequence = get_punk_bass_sequence(is_chorus)
            sequence_position = (bar // 2) % len(bass_sequence)
            note_offset = bass_sequence[sequence_position]
            
            # 16 eighth notes of the same note
            for eighth in range(16):
                time = bar * 4 + (eighth * 0.5)
                note = root_note + note_offset
                note = clamp_note_to_g2(note)
                velocity = random.randint(100, 115)
                duration = 0.45
                midi.addNote(1, 1, note, time, duration, velocity)  # Track 1, Channel 2
        
        # Track 2: Arpeggiator (Channel 3)
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 6
            current_chord = chorus_chord if is_chorus else verse_chord
            arp_pattern = get_arp_pattern(current_chord[0], is_chorus)
            
            for beat in range(4):
                for sixteenth in range(4):
                    time = bar * 4 + beat + (sixteenth * 0.25)
                    pattern_pos = (beat * 4 + sixteenth) % len(arp_pattern)
                    note = root_note + arp_pattern[pattern_pos] + 24  # Two octaves up
                    velocity = random.randint(85, 100) if is_chorus else random.randint(75, 90)
                    duration = 0.2
                    midi.addNote(2, 2, note, time, duration, velocity)  # Track 2, Channel 3
        
        # Track 3: Drums (Channel 10)
        add_halftime_beat(midi, 3, total_bars)
        
        # Create output directory if needed
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # Write file
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        print(f"Successfully created {output_file}")
        return True
        
    except Exception as e:
        print(f"Error creating song: {str(e)}")
        return False

def generate_patterns():
    """Generate multiple patterns"""
    output_dir = "output/punk"
    os.makedirs(output_dir, exist_ok=True)
    
    # Get current date
    now = datetime.now()
    date_str = f"{now.month:02d}{now.day:02d}"  # Format as MMDD
    
    num_patterns = 25
    created_files = []
    failed_files = []
    
    print(f"Generating {num_patterns} punk patterns...")
    
    for i in range(num_patterns):
        output_file = os.path.join(output_dir, f"punk_{date_str}_{i+1:03d}.mid")
        print(f"\nGenerating pattern {i+1}/{num_patterns}")
        success = create_punk(output_file)
        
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