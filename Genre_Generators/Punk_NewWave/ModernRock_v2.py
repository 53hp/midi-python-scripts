from midiutil import MIDIFile
import os
import random
from datetime import datetime
import glob
from typing import List, Tuple, Optional

def get_verse_progression() -> Tuple[List[int], str]:
    """Get a verse chord progression (typically more subdued)"""
    progressions = [
        ([0, 3, 7], "min"),        # Minor
        ([0, 4, 7], "maj"),        # Major
        ([0, 3, 7, 10], "min7"),   # Minor 7th
    ]
    return random.choice(progressions)

def get_chorus_progression() -> Tuple[List[int], str]:
    """Get a chorus chord progression (typically more powerful)"""
    progressions = [
        ([0, 7, 12], "power"),     # Power chord
        ([0, 4, 7, 11], "maj7"),   # Major 7th
        ([0, 4, 7], "maj"),        # Major (but will be played with more intensity)
    ]
    return random.choice(progressions)

def get_rock_bass_pattern(is_chorus: bool) -> List[int]:
    """Get bass pattern based on section"""
    if is_chorus:
        # More driving patterns for chorus
        patterns = [
            [0, 0, 0, 0, 7, 7, 7, 7],  # Steady driving eighths
            [0, 0, 3, 3, 7, 7, 5, 5],  # Moving eighths
        ]
    else:
        # More varied patterns for verse
        patterns = [
            [0, 2, 3, 5, 7, 5, 3, 0],  # Walking line
            [0, 0, 3, 0, 7, 3, 0, 0],  # Syncopated
        ]
    return random.choice(patterns)

def create_rock_song(drum_file: str, output_file: str) -> bool:
    """Create a modern rock song with verse-chorus structure"""
    try:
        midi = MIDIFile(4, file_format=1)
        section_length = 4  # 4 bars per section
        total_bars = 12    # 4 bars verse + 4 bars chorus + 4 bars verse
        total_time = total_bars * 4  # 4 beats per bar
        
        # Set tempo
        tempo = random.randint(125, 135)  # Modern rock tempo range
        for track in range(4):
            midi.addTempo(track, 0, tempo)
        
        # Get root note and progressions
        root_note = random.choice([40, 42, 44])  # E2, F#2, G#2
        verse_chord, verse_type = get_verse_progression()
        chorus_chord, chorus_type = get_chorus_progression()
        
        print(f"Verse progression: {verse_type}")
        print(f"Chorus progression: {chorus_type}")
        
        # Track 0: Chords (Channel 1)
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 8  # Bars 4-7 are chorus
            current_chord = chorus_chord if is_chorus else verse_chord
            
            # Higher velocity for chorus
            base_velocity = random.randint(90, 105) if is_chorus else random.randint(70, 85)
            
            # Add chord pattern
            for beat in range(8):  # 8 eighth notes per bar
                time = bar * 4 + beat * 0.5
                
                # Chord on every other eighth note
                if beat % 2 == 1:
                    # Use shorter duration near pattern end
                    if bar >= total_bars - 1:
                        duration = 0.45
                    else:
                        duration = random.uniform(0.5, 1.0) if is_chorus else random.uniform(1.0, 2.0)
                    
                    velocity = base_velocity + random.randint(-5, 5)
                    
                    # Add each note of the chord
                    for interval in current_chord:
                        midi.addNote(0, 0, root_note + interval + 24, time, duration, velocity)
        
        # Track 1: Bass (Channel 2)
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 8
            bass_pattern = get_rock_bass_pattern(is_chorus)
            
            # Higher velocity for chorus
            base_velocity = random.randint(100, 115) if is_chorus else random.randint(85, 100)
            
            for eighth in range(8):
                time = bar * 4 + eighth * 0.5
                velocity = base_velocity + random.randint(-5, 5)
                note = root_note + bass_pattern[eighth]
                
                # Last bar handling
                if bar >= total_bars - 1:
                    duration = 0.45
                else:
                    duration = 0.45 if is_chorus else 0.4  # Tighter in chorus
                    
                midi.addNote(1, 1, note, time, duration, velocity)
        
        # Track 2: Sub bass (Channel 3)
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 8
            time = bar * 4
            velocity = random.randint(90, 105) if is_chorus else random.randint(80, 95)
            
            # More sustained in verse, more rhythmic in chorus
            if is_chorus:
                for beat in range(4):
                    midi.addNote(2, 2, root_note - 12, time + beat, 0.9, velocity)
            else:
                midi.addNote(2, 2, root_note - 12, time, 3.9, velocity)
        
        # Track 3: Modern rock drum pattern (Channel 10)
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 8
            base_velocity = 110 if is_chorus else 95
            
            # Basic rock beat pattern
            for beat in range(4):
                time = bar * 4 + beat
                
                # Kick drum
                if beat % 2 == 0:
                    midi.addNote(3, 9, 36, time, 0.45, base_velocity)
                
                # Snare drum
                if beat % 2 == 1:
                    midi.addNote(3, 9, 38, time, 0.45, base_velocity - 5)
                
                # Hi-hats - different patterns for verse and chorus
                if is_chorus:
                    # Chorus: More intense with regular open hat accents
                    for eighth in range(2):
                        eighth_time = time + (eighth * 0.5)
                        if eighth == 0:
                            # Closed hat on the beat
                            midi.addNote(3, 9, 42, eighth_time, 0.45, base_velocity - 20)
                        else:
                            # Open hat on offbeats
                            midi.addNote(3, 9, 43, eighth_time, 0.35, base_velocity - 25)
                else:
                    # Verse: More restrained pattern
                    for eighth in range(2):
                        eighth_time = time + (eighth * 0.5)
                        if beat % 2 == 1 and eighth == 1:
                            # Open hat accent on certain offbeats
                            midi.addNote(3, 9, 43, eighth_time, 0.35, base_velocity - 30)
                        else:
                            # Closed hat for main rhythm
                            midi.addNote(3, 9, 42, eighth_time, 0.45, base_velocity - 25)
        
        # Create output directory if needed
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # Write the file
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        
        return True
        
    except Exception as e:
        print(f"Error creating song: {str(e)}")
        return False

def generate_patterns():
    """Generate multiple patterns and verify creation"""
    output_dir = "output/modern_rock"
    os.makedirs(output_dir, exist_ok=True)
    
    num_patterns = 25  # Number of patterns to generate
    created_files = []
    failed_files = []
    
    print(f"Generating {num_patterns} patterns...")
    
    for i in range(num_patterns):
        output_file = os.path.join(output_dir, f"rock_{i+1:03d}.mid")
        print(f"\nGenerating pattern {i+1}/{num_patterns}")
        success = create_rock_song(None, output_file)
        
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