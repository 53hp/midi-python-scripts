from midiutil import MIDIFile
import os
import random
from datetime import datetime
import glob
from typing import List, Tuple, Optional

def get_power_chord() -> List[int]:
    """Get punk power chord voicing"""
    return [0, 7, 12]  # Root, fifth, octave

def get_next_chord_root(previous_root: int) -> int:
    """Get next chord root, ensuring it's different from previous"""
    possible_roots = [0, 3, 5, 7, 8, -2]  # Common 80s punk intervals
    if previous_root in possible_roots:
        possible_roots.remove(previous_root)
    return random.choice(possible_roots)

def get_punk_bass_sequence(previous_note: int) -> int:
    """Get punk bass note (relative to root), different from previous"""
    possible_notes = [0, 3, 5, 7, -2]
    if previous_note in possible_notes:
        possible_notes.remove(previous_note)
    return random.choice(possible_notes)

def clamp_note_to_g2(note: int) -> int:
    """Ensure note doesn't exceed G2 (43)"""
    while note > 43:  # G2
        note -= 12
    return note

def create_punk(output_file: str) -> bool:
    """Create an 80s punk track with perfectly aligned 16-note sections"""
    try:
        midi = MIDIFile(4)  # Using 4 tracks
        
        # Initialize tracks with names and program changes
        track_names = ["LeadSynth", "Bass", "Organ", "Drums"]
        programs = [81, 33, 16, 1]  # Square Lead Synth, Fingered Bass, Rock Organ, Standard Kit
        
        # Set fixed tempo of 158 BPM
        tempo = 158
        
        # Initialize all tracks with names, programs, and tempo
        for track in range(4):
            midi.addTrackName(track, 0, track_names[track])
            midi.addProgramChange(track, track, 0, programs[track])
            midi.addTempo(track, 0, tempo)
        
        # Calculate total time based on number of 16-note sections
        num_sections = 8  # Total sections (16 bars)
        eighth_notes_per_section = 16
        total_eighth_notes = num_sections * eighth_notes_per_section
        
        # Get root note
        root_note = random.choice([35, 36, 38])  # B1, C2, D2
        print(f"Root note: {root_note}")
        
        # Prepare progressions
        power_chord = get_power_chord()
        previous_chord_root = None
        previous_bass_note = None
        
        # Define MIDI channels for each track (in code these are 0-based, but show as 1-based in hardware)
        SYNTH_CHANNEL = 0     # Channel 1 in Eurorack/hardware
        BASS_CHANNEL = 1      # Channel 2 in Eurorack/hardware
        ORGAN_CHANNEL = 2     # Channel 3 in Eurorack/hardware
        DRUMS_CHANNEL = 9     # Channel 10 in Eurorack/hardware
        
        # Generate each 16-note section
        for section in range(num_sections):
            # Calculate exact start time for this section
            section_start = section * eighth_notes_per_section * 0.5  # Convert to beats
            
            # Get new notes (different from previous)
            chord_root = get_next_chord_root(previous_chord_root)
            previous_chord_root = chord_root
            bass_note = get_punk_bass_sequence(previous_bass_note)
            previous_bass_note = bass_note
            
            # Determine if this is a chorus section (middle sections)
            is_chorus = 2 <= section < 4
            base_velocity = random.randint(100, 115) if is_chorus else random.randint(90, 105)
            
            # Generate exactly 16 eighth notes
            for eighth in range(16):
                current_time = section_start + (eighth * 0.5)
                
                # Power Chords (Track 0, Channel 1 in hardware) - now synth
                chord_velocity = base_velocity + random.randint(-5, 5)
                for interval in power_chord:
                    midi.addNote(0, SYNTH_CHANNEL, root_note + chord_root + interval + 12, 
                               current_time, 0.5, chord_velocity)
                
                # Bass line (Track 1, Channel 2 in hardware)
                bass = clamp_note_to_g2(root_note + bass_note)
                midi.addNote(1, BASS_CHANNEL, bass, current_time, 0.5, base_velocity)
                
                # Organ part (Track 2, Channel 3 in hardware)
                # One octave down from lead, cycling through the chord tones
                organ_note = root_note + chord_root + power_chord[eighth % 3] - 12
                midi.addNote(2, ORGAN_CHANNEL, organ_note, current_time, 0.25, base_velocity - 15)
        
        # Add drum pattern for entire duration (Track 3, Channel 10 in hardware)
        total_time = total_eighth_notes * 0.5  # Convert to beats
        for beat in range(int(total_time)):
            base_velocity = random.randint(100, 115)
            time = float(beat)
            
            # Kick drum pattern
            if beat % 2 == 0:
                midi.addNote(3, DRUMS_CHANNEL, 36, time, 0.5, base_velocity)  # Bass drum
            
            # Snare on 2 and 4
            if beat % 4 in [1, 3]:
                midi.addNote(3, DRUMS_CHANNEL, 38, time, 0.5, base_velocity - 5)  # Snare
            
            # Hi-hats on every eighth note
            for eighth in range(2):
                eighth_time = time + (eighth * 0.5)
                hat_note = 42 if eighth == 0 else 43  # Closed/open hihat
                midi.addNote(3, DRUMS_CHANNEL, hat_note, eighth_time, 0.5, base_velocity - 30)
        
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
    output_dir = "output/punk80s"
    os.makedirs(output_dir, exist_ok=True)
    
    # Get current date
    now = datetime.now()
    date_str = f"{now.month:02d}{now.day:02d}"
    
    num_patterns = 25
    print(f"Generating {num_patterns} 80s punk patterns...")
    
    for i in range(num_patterns):
        output_file = os.path.join(output_dir, f"p80s_{date_str}_{i+1:03d}.mid")
        print(f"\nGenerating pattern {i+1}/{num_patterns}")
        create_punk(output_file)

if __name__ == "__main__":
    generate_patterns()