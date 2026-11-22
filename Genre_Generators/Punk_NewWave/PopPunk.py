from midiutil import MIDIFile
import os
import random
from datetime import datetime
from typing import List, Tuple

def get_bass_house_progression() -> List[Tuple[List[int], str]]:
    """Create a bass house-inspired chord progression"""
    return [
        # Main progressions
        ([0, 4, 7], "maj"),            # Major triad
        ([0, 3, 7], "min"),            # Minor triad
        ([0, 4, 7, 10], "7"),          # Dominant 7th
        ([0, 4, 7, 11], "maj7"),       # Major 7th
        ([0, 3, 7, 10], "min7")        # Minor 7th
    ]

def note_to_name(midi_note: int) -> str:
    """Convert MIDI note number to note name"""
    note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    return note_names[midi_note % 12]

def create_vocal_chop(midi: MIDIFile, current_time: float, root_note: int, track: int):
    """Create a rhythmic vocal chop pattern"""
    # Vocal chop notes using chord tones
    chop_notes = [
        root_note + 12,
        root_note + 16,
        root_note + 19,
        root_note + 24
    ]
    
    # Create rhythmic pattern with vocal chops
    for i in range(4):
        midi.addNote(track, 2, chop_notes[i], 
                     current_time + (i * 0.5), 0.25, 
                     random.randint(70, 90))

def create_sammy_virji_pattern(output_file: str, root_note: int) -> bool:
    """Create a bass house track inspired by Sammy Virji's style"""
    try:
        midi = MIDIFile(4, file_format=1)
        
        # Tempo setup (Bass House typically around 135-140 BPM)
        tempo = 138
        for track in range(4):
            midi.addTempo(track, 0, tempo)
        
        # Instrument selection 
        # 0: Synth Lead (81 - Lead 1 (square))
        # 1: Synth Bass (38 - Synth Bass 1)
        # 2: Electric Piano (5 - Electric Piano 1) - for vocal chops
        # 3: Percussion/Drums (Standard Kit)
        instruments = [81, 38, 5, 0]
        for track, instrument in enumerate(instruments):
            midi.addProgramChange(track, track, 0, instrument)
        
        print(f"Root note: {root_note} ({note_to_name(root_note)})")
        
        # Song structure
        sections = [
            {"type": "intro", "length": 16},       # 16 bars
            {"type": "build", "length": 8},        # 8 bars
            {"type": "drop_1", "length": 32},      # 32 bars
            {"type": "breakdown", "length": 16},   # 16 bars
            {"type": "drop_2", "length": 32},      # 32 bars
            {"type": "outro", "length": 16}        # 16 bars
        ]
        
        # Chord progression
        progression = get_bass_house_progression()
        
        # Track generation
        current_time = 0
        for section in sections:
            quarter_notes_per_section = section["length"]
            
            # Synth Lead Track (Track 0) - Melodic Elements
            for quarter in range(quarter_notes_per_section):
                # Choose chord based on section progression
                chord_index = (quarter // 4) % len(progression)
                current_chord = progression[chord_index][0]
                
                # Vary intensity based on section type
                if section["type"] in ["intro", "build", "breakdown"]:
                    velocity = random.randint(50, 70)
                else:
                    velocity = random.randint(70, 90)
                
                for interval in current_chord:
                    midi.addNote(0, 0, root_note + interval + 12, 
                                 current_time + quarter, 0.75, 
                                 velocity)
            
            # Synth Bass Track (Track 1) - Bass Line
            for quarter in range(quarter_notes_per_section):
                # Aggressive, syncopated bass pattern
                bass_notes = [
                    root_note - 12,        # Root
                    root_note - 12 + 7,    # Fifth
                    root_note - 12 + 10,   # Seventh
                    root_note - 12 + 4     # Third
                ]
                bass_note = bass_notes[(quarter // 2) % len(bass_notes)]
                
                # Vary intensity
                if section["type"] in ["intro", "build", "breakdown"]:
                    velocity = random.randint(60, 80)
                else:
                    velocity = random.randint(80, 100)
                
                midi.addNote(1, 1, bass_note, 
                             current_time + quarter, 0.75, 
                             velocity)
            
            # Vocal Chop Track (Track 2) - Rhythmic Vocal Samples
            for quarter in range(quarter_notes_per_section):
                # Add vocal chops more prominently in drops
                if section["type"] in ["drop_1", "drop_2"]:
                    if quarter % 2 == 0:
                        create_vocal_chop(midi, current_time + quarter, root_note, 2)
            
            # Percussion Track (Track 3) - Drums
            for quarter in range(quarter_notes_per_section):
                # Bass house drum pattern
                if section["type"] in ["intro", "build"]:
                    # Minimal pattern
                    if quarter % 2 == 0:
                        midi.addNote(3, 9, 36, current_time + quarter, 0.5, 90)  # Kick
                    if quarter % 4 in [1, 3]:
                        midi.addNote(3, 9, 38, current_time + quarter, 0.5, 80)  # Snare
                
                elif section["type"] in ["drop_1", "drop_2"]:
                    # Full bass house pattern
                    if quarter % 2 == 0:
                        midi.addNote(3, 9, 36, current_time + quarter, 0.5, 100)  # Kick
                    if quarter % 4 in [1, 3]:
                        midi.addNote(3, 9, 38, current_time + quarter, 0.5, 90)  # Snare
                
                # Hi-hat pattern
                for beat in range(4):
                    midi.addNote(3, 9, 42, current_time + beat, 0.25, 70)  # Closed hi-hat
                    midi.addNote(3, 9, 46, current_time + beat + 0.5, 0.25, 60)  # Open hi-hat
            
            # Update current time for next section
            current_time += quarter_notes_per_section
        
        # Create output directory
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # Write MIDI file
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        
        print(f"Successfully created {output_file}")
        return True
    
    except Exception as e:
        print(f"Error creating song: {str(e)}")
        return False

def generate_sammy_virji_patterns():
    """Generate Sammy Virji-inspired bass house patterns"""
    output_dir = "output/sammyvirji"
    os.makedirs(output_dir, exist_ok=True)
    
    now = datetime.now()
    date_str = f"{now.month:02d}{now.day:02d}"
    
    tempo = 138
    num_patterns = 5
    print(f"Generating {num_patterns} bass house dance patterns...")
    
    for i in range(num_patterns):
        # Choose a root note
        root_note = random.choice([38, 40, 41, 43])
        root_note_name = note_to_name(root_note)
        
        # Create filename with root note and BPM
        output_file = os.path.join(output_dir, f"sammyvirji_{date_str}_{root_note_name}_bpm{tempo}_{i+1:03d}.mid")
        print(f"\nGenerating pattern {i+1}/{num_patterns}")
        create_sammy_virji_pattern(output_file, root_note)

if __name__ == "__main__":
    generate_sammy_virji_patterns()