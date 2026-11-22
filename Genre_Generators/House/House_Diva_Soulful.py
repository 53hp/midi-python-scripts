from midiutil import MIDIFile
import os
import random
from datetime import datetime
import glob
from typing import List, Tuple, Optional

def get_diva_chord() -> Tuple[List[int], str]:
    """Get soulful house chord voicings"""
    chords = [
        ([0, 4, 7, 10, 14], "dom9"),     # Dominant 9th
        ([0, 4, 7, 11, 14], "maj9"),     # Major 9th
        ([0, 3, 7, 10, 14], "min9"),     # Minor 9th
        ([0, 4, 7, 10, 13], "dom7/9"),   # Dominant 7/9
        ([0, 4, 8, 10], "aug7"),         # Augmented 7th
        ([0, 4, 7, 9, 14], "maj6/9"),    # Major 6/9
    ]
    return random.choice(chords)

def get_bass_pattern(is_chorus: bool) -> List[int]:
    """Get house bass patterns that stay at or below G2"""
    if is_chorus:
        patterns = [
            [0, 0, 3, 3, 5, 3, 0, 0],      # Classic house movement
            [0, 2, 3, 5, 3, 2, 0, -2],      # Moving pattern
            [0, 0, 5, 5, 3, 3, 0, 0],      # Uplifting progression
        ]
    else:
        patterns = [
            [0, None, 3, None, 0, None, -2, None],  # Sparse verse
            [0, 0, 3, None, 0, -2, None, 0],       # Building tension
            [0, None, -2, 0, 2, None, 0, None],    # Deep house feel
        ]
    return random.choice(patterns)

def clamp_note_to_g2(note: int) -> int:
    """Ensure note doesn't exceed G2 (43)"""
    while note > 43:  # G2
        note -= 12    # Drop octaves until in range
    return note

def create_diva_house(output_file: str) -> bool:
    """Create a diva house track with verse-chorus structure"""
    try:
        midi = MIDIFile(4, file_format=1)
        section_length = 4
        total_bars = 12    # 4 bars verse + 4 bars chorus + 4 bars verse
        total_time = total_bars * 4
        
        # Set tempo
        tempo = random.randint(122, 128)  # House tempo range
        for track in range(4):
            midi.addTempo(track, 0, tempo)
        
        # Get root note
        root_note = random.choice([36, 38, 40])  # C2, D2, E2
        print(f"Root note: {root_note}")
        
        # Track 0: Soulful chords (Channel 1)
        verse_chord, verse_type = get_diva_chord()
        chorus_chord, chorus_type = get_diva_chord()
        print(f"Verse chord: {verse_type}, Chorus chord: {chorus_type}")
        
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 8
            current_chord = chorus_chord if is_chorus else verse_chord
            time = bar * 4
            
            # Different chord rhythms for verse and chorus
            if is_chorus:
                # More active in chorus
                for beat in range(4):
                    if beat % 2 == 1:  # Offbeat emphasis
                        velocity = random.randint(90, 105)
                        duration = 0.45 if bar >= total_bars - 1 else 0.75
                        for interval in current_chord:
                            midi.addNote(0, 0, root_note + interval + 24, time + beat, duration, velocity)
            else:
                # Sparser in verse
                if bar % 2 == 0:  # Every other bar
                    velocity = random.randint(75, 90)
                    duration = 0.45 if bar >= total_bars - 1 else 2.0
                    for interval in current_chord:
                        midi.addNote(0, 0, root_note + interval + 24, time, duration, velocity)
        
        # Track 1: Main Bass (Channel 2)
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 8
            bass_pattern = get_bass_pattern(is_chorus)
            base_velocity = random.randint(95, 110) if is_chorus else random.randint(85, 100)
            
            for eighth in range(8):
                time = bar * 4 + eighth * 0.5
                if bass_pattern[eighth] is not None:
                    note = root_note + bass_pattern[eighth]
                    note = clamp_note_to_g2(note)
                    
                    velocity = base_velocity + random.randint(-5, 5)
                    duration = 0.45 if bar >= total_bars - 1 else (0.7 if is_chorus else 0.9)
                    midi.addNote(1, 1, note, time, duration, velocity)
        
        # Track 2: Sub Bass (Channel 3)
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 8
            time = bar * 4
            
            # More active sub in chorus
            for beat in range(4):
                if is_chorus:
                    if beat % 2 == 0:
                        note = root_note + random.choice([0, -2])
                        note = clamp_note_to_g2(note)
                        velocity = random.randint(90, 105)
                        duration = 0.45 if bar >= total_bars - 1 else 1.8
                        midi.addNote(2, 2, note, time + beat, duration, velocity)
                else:
                    if beat == 0:
                        note = root_note - 12
                        note = clamp_note_to_g2(note)
                        velocity = random.randint(85, 100)
                        duration = 0.45 if bar >= total_bars - 1 else 3.5
                        midi.addNote(2, 2, note, time, duration, velocity)
        
        # Track 3: House Drums (Channel 10)
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 8
            base_velocity = random.randint(100, 115) if is_chorus else random.randint(90, 105)
            
            for beat in range(4):
                time = bar * 4 + beat
                
                # Four-on-the-floor kick
                kick_vel = base_velocity + random.randint(-5, 5)
                midi.addNote(3, 9, 36, time, 0.45, kick_vel)
                
                # Snare/Clap (2 and 4)
                if beat in [1, 3]:
                    snare_vel = base_velocity - 10 + random.randint(-5, 5)
                    midi.addNote(3, 9, 38, time, 0.45, snare_vel)
                
                # Hi-hats
                for eighth in range(2):
                    eighth_time = time + (eighth * 0.5)
                    if is_chorus or random.random() < 0.8:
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
    output_dir = "output/diva_house"
    os.makedirs(output_dir, exist_ok=True)
    
    # Get current date
    now = datetime.now()
    date_str = f"{now.month:02d}{now.day:02d}"  # Format as MMDD
    
    num_patterns = 25
    print(f"Generating {num_patterns} diva house patterns...")
    
    for i in range(num_patterns):
        output_file = os.path.join(output_dir, f"diva_{date_str}_{i+1:03d}.mid")
        print(f"\nGenerating pattern {i+1}/{num_patterns}")
        create_diva_house(output_file)

if __name__ == "__main__":
    generate_patterns()