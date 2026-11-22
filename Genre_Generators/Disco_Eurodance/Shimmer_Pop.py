from midiutil import MIDIFile
import os
import random
from datetime import datetime
import glob
from typing import List, Tuple, Optional

def get_shimmer_chord() -> Tuple[List[int], str]:
    """Get dreamy chord voicings"""
    chords = [
        ([0, 4, 7, 11, 14], "maj9"),      # Major 9th
        ([0, 3, 7, 10, 14], "min9"),      # Minor 9th
        ([0, 4, 7, 11, 16], "maj11"),     # Major 11th
        ([0, 3, 7, 10, 17], "min11"),     # Minor 11th
        ([0, 4, 7, 9, 14], "maj6/9"),     # Major 6/9
        ([0, 3, 7, 9, 14], "min6/9"),     # Minor 6/9
    ]
    return random.choice(chords)

def get_bass_pattern(is_chorus: bool) -> List[int]:
    """Get bass patterns that change every quarter bar"""
    if is_chorus:
        patterns = [
            [0, 0, 3, 3],     # Two notes, repeated
            [0, 0, 5, 5],     # Root to fifth
            [0, 0, 2, 2],     # Root to second
        ]
    else:
        patterns = [
            [0, 0, -2, -2],   # Root down to seventh
            [0, 0, 3, 3],     # Root to third
            [0, 0, 0, 0],     # All root notes
        ]
    return random.choice(patterns)

def get_arp_pattern() -> List[int]:
    """Get index pattern for arpeggiator"""
    patterns = [
        [0, 1, 2, 3, 4],           # Up
        [4, 3, 2, 1, 0],           # Down
        [0, 2, 4, 3, 1],           # Scattered
        [0, 4, 1, 3, 2],           # Mixed
    ]
    return random.choice(patterns)

def clamp_note_to_g2(note: int) -> int:
    """Ensure note doesn't exceed G2 (43)"""
    while note > 43:  # G2
        note -= 12    # Drop octaves until in range
    return note

def get_song_structure() -> Tuple[int, List[Tuple[str, int]]]:
    """Returns total bars and list of (section_type, length) tuples"""
    structures = [
        # 4-4-4-4 structure (16 bars)
        (16, [("verse", 4), ("chorus", 4), ("verse", 4), ("chorus", 4)]),
        
        # 8-8 structure (16 bars)
        (16, [("verse", 8), ("chorus", 8)]),
        
        # 8-4-4 structure (16 bars)
        (16, [("verse", 8), ("chorus", 4), ("verse", 4)])
    ]
    return random.choice(structures)

def create_shimmer_pop(output_file: str) -> bool:
    """Create a shimmer pop track with variable structure"""
    try:
        # Create MIDI file type 1 (multiple tracks, same timebase)
        midi = MIDIFile(4, file_format=1)  # 4 tracks, type 1 file
        # Get song structure
        total_bars, structure = get_song_structure()
        print(f"Song structure: {[f'{section}:{bars}' for section, bars in structure]}")
        
        # Set tempo
        tempo = 128  # Fixed tempo
        for track in range(4):
            midi.addTempo(track, 0, tempo)
        
        # Get root note
        root_note = random.choice([36, 38, 40])  # C2, D2, E2
        print(f"Root note: {root_note}")
        
        # Track 0: Shimmer pads (Channel 1)
        verse_chord, verse_type = get_shimmer_chord()
        chorus_chord, chorus_type = get_shimmer_chord()
        print(f"Verse chord: {verse_type}, Chorus chord: {chorus_type}")
        
        for bar in range(total_bars):
            # Determine if current bar is in chorus section
            current_position = 0
            is_chorus = False
            for section, length in structure:
                if current_position <= bar < current_position + length:
                    is_chorus = (section == "chorus")
                    break
                current_position += length
            current_chord = chorus_chord if is_chorus else verse_chord
            time = bar * 4
            
            velocity = random.randint(85, 100) if is_chorus else random.randint(70, 85)
            duration = 0.45 if bar >= total_bars - 1 else random.uniform(3.5, 3.9)
            
            # Add shimmer chord
            for interval in current_chord:
                midi.addNote(0, 0, root_note + interval + 24, time, duration, velocity)
                # Add octave shimmer in chorus
                if is_chorus and random.random() < 0.4:
                    midi.addNote(0, 0, root_note + interval + 36, time + 0.25, duration - 0.25, velocity - 15)
        
        # Track 1: Bass (Channel 2) - with quarter bar changes
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 8
            bass_pattern = get_bass_pattern(is_chorus)
            base_velocity = random.randint(90, 105) if is_chorus else random.randint(80, 95)
            
            for quarter in range(4):
                time = bar * 4 + quarter
                note = root_note + bass_pattern[quarter]
                note = clamp_note_to_g2(note)
                
                velocity = base_velocity + random.randint(-5, 5)
                duration = 0.45 if bar >= total_bars - 1 else 0.9
                midi.addNote(1, 1, note, time, duration, velocity)
        
        # Track 2: Arpeggios (Channel 3)
        sixteenth_duration = 0.25
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 8
            current_chord = chorus_chord if is_chorus else verse_chord
            arp_pattern = get_arp_pattern()
            base_velocity = random.randint(75, 90) if is_chorus else random.randint(65, 80)
            
            # Add arpeggios (16th notes)
            for beat in range(4):
                for sixteenth in range(4):
                    time = bar * 4 + beat + (sixteenth * sixteenth_duration)
                    # Cycle through the arp pattern
                    note_idx = arp_pattern[(beat * 4 + sixteenth) % len(arp_pattern)]
                    if note_idx < len(current_chord):
                        note = root_note + current_chord[note_idx] + 36  # Play two octaves up
                        velocity = base_velocity + random.randint(-5, 5)
                        duration = sixteenth_duration * 0.8
                        midi.addNote(2, 2, note, time, duration, velocity)
        
        # Track 3: Drums (Channel 10) - 4 on the floor
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 8
            base_velocity = random.randint(90, 100) if is_chorus else random.randint(80, 90)
            
            for beat in range(4):
                time = bar * 4 + beat
                
                # Kick (4 on the floor)
                midi.addNote(3, 9, 36, time, 0.45, base_velocity)
                
                # Snare on 2 and 4
                if beat in [1, 3]:
                    midi.addNote(3, 9, 38, time, 0.45, base_velocity - 5)
                
                # Hi-hats (eighth notes)
                for eighth in range(2):
                    eighth_time = time + (eighth * 0.5)
                    hat_vel = base_velocity - 25
                    hat_duration = 0.2
                    # Closed hi-hat (42)
                    midi.addNote(3, 9, 42, eighth_time, hat_duration, hat_vel)
                    
                    # Open hi-hat (43) patterns
                    # Different patterns for verse and chorus
                    if is_chorus:
                        # Chorus pattern - more open hats
                        if beat % 2 == 1 and eighth == 1:  # On the "and" of 2 and 4
                            midi.addNote(3, 9, 43, eighth_time, hat_duration * 1.5, hat_vel + 5)
                    else:
                        # Verse pattern - sparse open hats
                        if beat == 3 and eighth == 1:  # Only on the "and" of 4
                            midi.addNote(3, 9, 43, eighth_time, hat_duration * 1.5, hat_vel)
                    
                    # Add transition fills
                    next_bar = (bar + 1) % total_bars
                    next_section_is_different = False
                    current_position = 0
                    for i, (section, length) in enumerate(structure):
                        if current_position <= bar < current_position + length:
                            if i < len(structure) - 1 and bar == current_position + length - 1:
                                next_section_is_different = True
                            break
                        current_position += length
                    
                    # Add fills at section transitions
                    if next_section_is_different and beat >= 2:
                        if beat == 2:
                            if eighth == 1:
                                midi.addNote(3, 9, 43, eighth_time, hat_duration, hat_vel + 10)
                        elif beat == 3:
                            midi.addNote(3, 9, 43, eighth_time, hat_duration, hat_vel + 15)
        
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
    output_dir = "output/shimmer_pop"
    os.makedirs(output_dir, exist_ok=True)
    
    # Get current date
    now = datetime.now()
    date_str = f"{now.month:02d}{now.day:02d}"  # Format as MMDD
    
    num_patterns = 25
    print(f"Generating {num_patterns} shimmer pop patterns...")
    
    for i in range(num_patterns):
        output_file = os.path.join(output_dir, f"shim_{date_str}_{i+1:03d}.mid")
        print(f"\nGenerating pattern {i+1}/{num_patterns}")
        create_shimmer_pop(output_file)

if __name__ == "__main__":
    generate_patterns()