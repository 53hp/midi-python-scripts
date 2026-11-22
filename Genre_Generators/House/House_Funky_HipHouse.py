from midiutil import MIDIFile
import os
import random
from datetime import datetime
import glob
from typing import List, Tuple, Optional

def get_hip_house_chord() -> Tuple[List[int], str]:
    """Get funky hip house chord voicings"""
    chords = [
        ([0, 4, 7, 10], "dom7"),       # Dominant 7th
        ([0, 3, 7, 10], "min7"),       # Minor 7th
        ([0, 4, 7, 9], "maj6"),        # Major 6th
        ([0, 4, 7, 11], "maj7"),       # Major 7th
        ([0, 3, 7, 10, 14], "min9"),   # Minor 9th
        ([0, 4, 7, 10, 14], "dom9"),   # Dominant 9th
    ]
    return random.choice(chords)

def get_hip_house_bass(is_chorus: bool) -> List[int]:
    """Get funky bass patterns that stay at or below G2"""
    if is_chorus:
        patterns = [
            [0, 2, 3, 2, 0, -2, 0, 2],      # Funky movement
            [0, None, 3, 2, 0, 2, -2, None], # Syncopated
            [0, 0, 3, None, 2, None, 0, -2], # Hip hop feel
        ]
    else:
        patterns = [
            [0, None, 2, None, -2, None, 0, None], # Sparse
            [0, None, -2, 0, 2, None, 0, None],    # Building
            [0, 2, None, 2, 0, -2, None, 0],       # Mixed rhythm
        ]
    return random.choice(patterns)

def clamp_note_to_g2(note: int) -> int:
    """Ensure note doesn't exceed G2 (43)"""
    while note > 43:  # G2
        note -= 12
    return note

def create_hip_house(output_file: str) -> bool:
    """Create a hip house track with verse-chorus structure"""
    try:
        midi = MIDIFile(4, file_format=1)
        section_length = 4
        total_bars = 12    # 4 bars verse + 4 bars chorus + 4 bars verse
        total_time = total_bars * 4
        
        # Set tempo
        tempo = random.randint(118, 124)  # Hip house tempo range
        for track in range(4):
            midi.addTempo(track, 0, tempo)
        
        # Get root note
        root_note = random.choice([36, 38, 40])  # C2, D2, E2
        print(f"Root note: {root_note}")
        
        # Track 0: Funky stabs (Channel 1)
        verse_chord, verse_type = get_hip_house_chord()
        chorus_chord, chorus_type = get_hip_house_chord()
        print(f"Verse chord: {verse_type}, Chorus chord: {chorus_type}")
        
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 8
            current_chord = chorus_chord if is_chorus else verse_chord
            
            for beat in range(4):
                time = bar * 4 + beat
                
                # Guaranteed stab points for verse and chorus
                if is_chorus:
                    stab_points = [0.5, 1.5] if beat % 2 == 0 else [0.25, 0.75]
                else:
                    stab_points = [0.5] if beat % 2 == 0 else [0.25]
                
                # Add stabs
                for offset in stab_points:
                    stab_time = time + offset
                    velocity = random.randint(90, 105) if is_chorus else random.randint(80, 95)
                    duration = 0.45 if bar >= total_bars - 1 else random.uniform(0.3, 0.5)
                    
                    for interval in current_chord:
                        midi.addNote(0, 0, root_note + interval + 24, stab_time, duration, velocity)
        
        # Track 1: Main Bass (Channel 2)
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 8
            bass_pattern = get_hip_house_bass(is_chorus)
            base_velocity = random.randint(100, 115) if is_chorus else random.randint(90, 105)
            
            for eighth in range(8):
                time = bar * 4 + eighth * 0.5
                if bass_pattern[eighth] is not None:
                    note = root_note + bass_pattern[eighth]
                    note = clamp_note_to_g2(note)
                    
                    velocity = base_velocity + random.randint(-5, 5)
                    duration = 0.45 if bar >= total_bars - 1 else (0.4 if is_chorus else 0.6)
                    midi.addNote(1, 1, note, time, duration, velocity)
        
        # Track 2: Sub Bass (Channel 3)
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 8
            time = bar * 4
            
            for beat in range(4):
                if is_chorus:
                    if beat % 2 == 0:  # More rhythmic in chorus
                        note = root_note + random.choice([0, -2])
                        note = clamp_note_to_g2(note)
                        velocity = random.randint(95, 110)
                        duration = 0.45 if bar >= total_bars - 1 else 1.5
                        midi.addNote(2, 2, note, time + beat, duration, velocity)
                else:
                    if beat == 0:  # Simpler in verse
                        note = root_note - 12
                        note = clamp_note_to_g2(note)
                        velocity = random.randint(90, 105)
                        duration = 0.45 if bar >= total_bars - 1 else 3.5
                        midi.addNote(2, 2, note, time, duration, velocity)
        
        # Track 3: Hip House Drums (Channel 10)
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 8
            base_velocity = random.randint(105, 120) if is_chorus else random.randint(95, 110)
            
            for beat in range(4):
                time = bar * 4 + beat
                
                # Hip house kick pattern
                if beat % 2 == 0:  # Main beats
                    kick_vel = base_velocity + random.randint(-5, 5)
                    midi.addNote(3, 9, 36, time, 0.45, kick_vel)
                    if is_chorus and random.random() < 0.3:  # Extra kicks in chorus
                        midi.addNote(3, 9, 36, time + 0.75, 0.25, kick_vel - 15)
                
                # Snare/Clap with hip-hop feel
                if beat in [1, 3]:
                    snare_vel = base_velocity - 10 + random.randint(-5, 5)
                    midi.addNote(3, 9, 38, time, 0.45, snare_vel)
                    # Ghost snare for groove
                    if random.random() < (0.4 if is_chorus else 0.2):
                        midi.addNote(3, 9, 38, time + 0.5, 0.25, snare_vel - 25)
                
                # Hi-hats
                for eighth in range(2):
                    eighth_time = time + (eighth * 0.5)
                    if is_chorus or random.random() < 0.7:
                        hat_note = 42 if eighth == 0 else 43  # Alternate closed/open
                        hat_vel = base_velocity - 30 + random.randint(-5, 5)
                        hat_duration = 0.25 if hat_note == 42 else 0.35
                        midi.addNote(3, 9, hat_note, eighth_time, hat_duration, hat_vel)
        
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
    output_dir = "output/hip_house"
    os.makedirs(output_dir, exist_ok=True)
    
    # Get current date
    now = datetime.now()
    date_str = f"{now.month:02d}{now.day:02d}"  # Format as MMDD
    
    num_patterns = 25
    print(f"Generating {num_patterns} hip house patterns...")
    
    for i in range(num_patterns):
        output_file = os.path.join(output_dir, f"hip_{date_str}_{i+1:03d}.mid")
        print(f"\nGenerating pattern {i+1}/{num_patterns}")
        create_hip_house(output_file)

if __name__ == "__main__":
    generate_patterns()