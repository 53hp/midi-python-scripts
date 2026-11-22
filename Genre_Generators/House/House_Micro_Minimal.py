from midiutil import MIDIFile
import os
import random
from datetime import datetime
import glob
from typing import List, Tuple, Optional

def get_micro_chord() -> Tuple[List[int], str]:
    """Get minimal house chord voicing"""
    chords = [
        ([0, 4, 7], "maj"),            # Major triad
        ([0, 3, 7], "min"),            # Minor triad
        ([0, 5, 7], "sus4"),           # Sus4
        ([0, 4, 7, 10], "dom7"),       # Dom7
        ([0, 3, 7, 10], "min7"),       # Min7
        ([0, 4, 7, 11], "maj7"),       # Maj7
        ([0, 4, 8], "aug"),            # Augmented
        ([0, 3, 6], "dim")             # Diminished
    ]
    return random.choice(chords)

def get_next_bass_note(previous_note: int) -> int:
    """Get micro house bass note (relative to root), different from previous"""
    possible_notes = [0, 2, 3, 5, 7, -2]
    if previous_note in possible_notes:
        possible_notes.remove(previous_note)
    return random.choice(possible_notes)

def clamp_note_to_g2(note: int) -> int:
    """Ensure note doesn't exceed G2 (43)"""
    while note > 43:
        note -= 12
    return note

def create_microhouse(output_file: str) -> bool:
    """Create a microhouse track with subtle variations"""
    try:
        midi = MIDIFile(4, file_format=1)
        
        num_sections = 6
        eighth_notes_per_section = 16
        total_eighth_notes = num_sections * eighth_notes_per_section
        
        # Set tempo (slower for microhouse)
        tempo = random.randint(118, 124)
        for track in range(4):
            midi.addTempo(track, 0, tempo)
        
        # Get root note (lower for deeper sound)
        root_note = random.choice([33, 34, 35])  # Lower register
        print(f"Root note: {root_note}")
        
        # Generate all chord changes (every 8 notes)
        total_chord_changes = total_eighth_notes // 8
        chord_sequence = []
        for i in range(total_chord_changes):
            chord, chord_type = get_micro_chord()
            chord_sequence.append((chord, chord_type))
            print(f"Chord {i+1}: {chord_type}")
        
        previous_bass_note = None
        
        # Track note counts for verification
        chord_count = 0
        bass_count = 0
        sub_bass_count = 0
        drum_count = 0
        
        # Generate sections
        for section in range(num_sections):
            section_start = section * eighth_notes_per_section * 0.5
            is_chorus = 2 <= section < 4
            base_velocity = random.randint(85, 95) if is_chorus else random.randint(75, 85)
            
            # Get new bass note for the section
            bass_note = get_next_bass_note(previous_bass_note)
            previous_bass_note = bass_note
            
            # Process each eighth note
            for eighth in range(16):
                current_time = section_start + (eighth * 0.5)
                
                # Chord changes every 8 notes
                chord_index = int((section * 16 + eighth) // 8)
                current_chord = chord_sequence[chord_index][0]
                
                # Add subtle chord stabs with micro variations
                if random.random() < 0.7:  # 70% chance of chord playing
                    chord_velocity = base_velocity + random.randint(-5, 5)
                    timing_offset = random.uniform(-0.01, 0.01)
                    for interval in current_chord:
                        midi.addNote(0, 0, root_note + interval + 24, 
                                   current_time + timing_offset, 0.5, chord_velocity)
                        chord_count += 1
                
                # Bass line
                bass = clamp_note_to_g2(root_note + bass_note)
                midi.addNote(1, 1, bass, current_time, 0.5, base_velocity)
                bass_count += 1
                
                # Sub bass (minimal, deeper)
                if eighth % 2 == 0:
                    sub_note = clamp_note_to_g2(root_note + bass_note - 24)
                    midi.addNote(2, 2, sub_note, current_time, 1.0, base_velocity - 15)
                    sub_bass_count += 1
        
        # Microhouse drum pattern with solid four-on-the-floor
        total_time = total_eighth_notes * 0.5
        
        print(f"\nGenerating drum pattern for {int(total_time)} beats...")
        
        for beat in range(int(total_time)):
            time = float(beat)
            base_velocity = random.randint(90, 100)
            
            # Four-on-the-floor kick (every beat)
            midi.addNote(3, 9, 36, time, 0.5, base_velocity)
            drum_count += 1
            
            # Subtle snare/rim with more variation
            if beat % 4 in [1, 3]:
                snare_vel = base_velocity - 20 + random.randint(-10, 10)
                midi.addNote(3, 9, 38, time, 0.5, snare_vel)
                drum_count += 1
            
            # Hi-hats
            for eighth in range(2):
                eighth_time = time + (eighth * 0.5)
                hat_note = 42 if eighth == 0 else 43
                hat_vel = base_velocity - 30 + random.randint(-10, 10)
                midi.addNote(3, 9, hat_note, eighth_time, 0.5, hat_vel)
                drum_count += 1
        
        print("\nTrack Summary:")
        print(f"Chord notes: {chord_count}")
        print(f"Bass notes: {bass_count}")
        print(f"Sub bass notes: {sub_bass_count}")
        print(f"Drum notes: {drum_count}")
        
        if drum_count == 0:
            print("ERROR: No drum notes were added!")
            return False
        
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
    output_dir = "output/microhouse"
    os.makedirs(output_dir, exist_ok=True)
    
    now = datetime.now()
    date_str = f"{now.month:02d}{now.day:02d}"
    
    num_patterns = 25
    print(f"Generating {num_patterns} microhouse patterns...")
    
    for i in range(num_patterns):
        output_file = os.path.join(output_dir, f"micro_{date_str}_{i+1:03d}.mid")
        print(f"\nGenerating pattern {i+1}/{num_patterns}")
        create_microhouse(output_file)

if __name__ == "__main__":
    generate_patterns()