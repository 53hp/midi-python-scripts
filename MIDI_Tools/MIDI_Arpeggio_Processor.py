from midiutil import MIDIFile
import random
from datetime import datetime
import os
from dataclasses import dataclass
from typing import List, Tuple, Dict
import mido
from pathlib import Path
from enum import Enum

class SongSection(Enum):
    INTRO = "intro"
    VERSE = "verse"
    CHORUS = "chorus"
    BRIDGE = "bridge"
    OUTRO = "outro"

@dataclass
class SongStructure:
    sections: List[Tuple[SongSection, int]]  # (section type, number of bars)

    @classmethod
    def default_structure(cls):
        return cls([
            (SongSection.INTRO, 4),
            (SongSection.VERSE, 8),
            (SongSection.CHORUS, 8),
            (SongSection.CHORUS, 8),
            (SongSection.BRIDGE, 2),
            (SongSection.CHORUS, 8),
            (SongSection.OUTRO, 4)
        ])

@dataclass
class DrumConfig:
    """Drum MIDI note numbers and defaults"""
    KICK: int = 36      # C1
    SNARE: int = 38     # D1
    HIHAT1: int = 42    # F#1 (closed)
    HIHAT2: int = 43    # G1 (open)
    CRASH: int = 49     # C#2
    RIDE: int = 51      # D#2

class SectionPatterns:
    def __init__(self):
        self.bass_patterns = {
            SongSection.INTRO: [
                [0, None, 0, None, 0, None, 0, None],  # Minimal intro pattern
                [0, None, 3, None, 0, None, -2, None]  # Building tension
            ],
            SongSection.VERSE: [
                [0, 0, 3, None, 0, None, 5, None],  # Deep house
                [0, None, 3, 7, 0, None, -2, None]  # Rolling bass
            ],
            SongSection.CHORUS: [
                [0, 3, 5, 7, 0, 3, 5, 0],  # More active chorus pattern
                [0, 7, 5, 3, 0, -2, 0, 3]   # Dynamic chorus movement
            ],
            SongSection.BRIDGE: [
                [0, 7, 12, 7, 5, 3, 0, -2],  # Dramatic bridge
                [12, 7, 5, 3, 0, -2, -4, -5]  # Descending bridge
            ],
            SongSection.OUTRO: [
                [0, None, -2, None, -4, None, -5, None],  # Fading outro
                [0, 3, 0, -2, 0, None, None, None]  # Resolving outro
            ]
        }
        
        self.chord_patterns = {
            SongSection.INTRO: [
                [1, 0, 0, 0, 1, 0, 0, 0],  # Minimal intro stabs
            ],
            SongSection.VERSE: [
                [0, 1, 0, 1, 0, 1, 0, 1],  # Classic offbeat stabs
                [1, 0, 1, 1, 0, 1, 1, 0],  # Syncopated verse
            ],
            SongSection.CHORUS: [
                [1, 1, 1, 0, 1, 1, 1, 0],  # Dense chorus stabs
                [1, 0, 1, 1, 1, 0, 1, 1],  # Energetic chorus
            ],
            SongSection.BRIDGE: [
                [1, 1, 1, 1, 1, 1, 1, 1],  # Full bridge stabs
            ],
            SongSection.OUTRO: [
                [1, 0, 0, 1, 0, 0, 0, 0],  # Sparse outro
            ]
        }
        
        self.drum_patterns = {
            SongSection.INTRO: {
                'kick': [1, 0, 0, 0, 1, 0, 0, 0],  # Basic four-on-floor
                'snare': [0, 0, 0, 0, 0, 0, 0, 0],  # No snare in intro
                'hihat': [1, 0, 1, 0, 1, 0, 1, 0]   # Basic hihat
            },
            SongSection.VERSE: {
                'kick': [1, 0, 0, 0, 1, 0, 0, 0],
                'snare': [0, 0, 1, 0, 0, 0, 1, 0],
                'hihat': [1, 1, 1, 1, 1, 1, 1, 1]
            },
            SongSection.CHORUS: {
                'kick': [1, 0, 0, 0, 1, 0, 0, 0],
                'snare': [0, 0, 1, 0, 0, 0, 1, 0],
                'hihat': [1, 1, 1, 1, 1, 1, 1, 1]
            },
            SongSection.BRIDGE: {
                'kick': [1, 1, 0, 0, 1, 1, 0, 0],  # More intense bridge
                'snare': [0, 0, 1, 1, 0, 0, 1, 1],
                'hihat': [1, 1, 1, 1, 1, 1, 1, 1]
            },
            SongSection.OUTRO: {
                'kick': [1, 0, 0, 0, 1, 0, 0, 0],
                'snare': [0, 0, 1, 0, 0, 0, 0, 0],  # Reduced snare
                'hihat': [1, 0, 1, 0, 1, 0, 1, 0]   # Reduced hihat
            }
        }

def create_merged_house_pattern(input_midi_path: str, output_file: str) -> bool:
    """Create a house pattern based on an input MIDI file's structure"""
    debug_print(f"Analyzing input MIDI file: {input_midi_path}")
    
    # Use default song structure
    song_structure = SongStructure.default_structure()
    patterns = SectionPatterns()
    
    # Create MIDI file
    midi = MIDIFile(4, file_format=1)  # 4 tracks: chords, bass, held bass, drums
    tempo = 128
    
    # Set tempo for all tracks
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    current_time = 0.0
    root_note = random.choice([36, 38, 40, 41])  # C2 to F2
    
    # Process each section
    for section, bars in song_structure.sections:
        debug_print(f"Processing {section.value} section ({bars} bars)")
        
        # Select patterns for this section
        bass_pattern = random.choice(patterns.bass_patterns[section])
        chord_pattern = random.choice(patterns.chord_patterns[section])
        drum_pattern = patterns.drum_patterns[section]
        
        # Process bars in this section
        for bar in range(bars):
            # Track 0: House chords
            for step in range(8):  # 8 steps per bar
                if chord_pattern[step]:
                    base_note = root_note + bass_pattern[step] if bass_pattern[step] is not None else root_note
                    # Add chord notes
                    for interval in [4, 7]:  # Third and fifth
                        velocity = random.randint(85, 100)
                        if section == SongSection.CHORUS:
                            velocity = random.randint(95, 110)  # Louder in chorus
                        midi.addNote(0, 0, base_note + interval, current_time + step * 0.5, 0.4, velocity)
            
            # Track 1: Main bassline
            for step in range(8):
                if bass_pattern[step] is not None:
                    velocity = random.randint(90, 105)
                    if section in [SongSection.CHORUS, SongSection.BRIDGE]:
                        velocity = random.randint(100, 115)  # Stronger in chorus/bridge
                    midi.addNote(1, 1, root_note + bass_pattern[step], 
                               current_time + step * 0.5, 0.45, velocity)
            
            # Track 2: Held bassline (only on certain sections)
            if section in [SongSection.VERSE, SongSection.CHORUS]:
                if bass_pattern[0] is not None:
                    velocity = random.randint(85, 100)
                    midi.addNote(2, 2, root_note + bass_pattern[0], 
                               current_time, 2.0, velocity)
            
            # Track 3: Drums
            for step in range(8):
                # Kick drum
                if drum_pattern['kick'][step]:
                    velocity = 120 if section != SongSection.OUTRO else 100
                    midi.addNote(3, 9, DrumConfig.KICK, 
                               current_time + step * 0.5, 0.4, velocity)
                
                # Snare
                if drum_pattern['snare'][step]:
                    velocity = 100 if section != SongSection.OUTRO else 85
                    midi.addNote(3, 9, DrumConfig.SNARE, 
                               current_time + step * 0.5, 0.4, velocity)
                
                # Hi-hats
                if drum_pattern['hihat'][step]:
                    velocity = 90 if step % 2 == 0 else 70
                    midi.addNote(3, 9, DrumConfig.HIHAT1, 
                               current_time + step * 0.5, 0.2, velocity)
                    
                    # Open hihat on offbeats in certain sections
                    if section in [SongSection.CHORUS, SongSection.BRIDGE] and step % 2 == 1:
                        midi.addNote(3, 9, DrumConfig.HIHAT2, 
                                   current_time + step * 0.5 + 0.2, 0.2, 80)
            
            # Add crash cymbal at section changes
            if bar == 0:
                midi.addNote(3, 9, DrumConfig.CRASH, current_time, 1.0, 100)
            
            current_time += 4.0  # Move to next bar
    
    # Create output directory if needed
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    # Write the file
    try:
        debug_print(f"Writing file: {output_file}")
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        
        if os.path.exists(output_file):
            debug_print(f"Successfully created: {output_file}")
            return True
        else:
            debug_print(f"Error: File was not created: {output_file}")
            return False
            
    except Exception as e:
        debug_print(f"Error writing file: {str(e)}")
        return False

def process_midi_folder(input_folder: str, output_folder: str) -> None:
    """Process all MIDI files in a folder and create house versions"""
    input_path = Path(input_folder)
    output_path = Path(output_folder)
    output_path.mkdir(parents=True, exist_ok=True)
    
    midi_files = list(input_path.glob("*.mid")) + list(input_path.glob("*.midi"))
    
    debug_print(f"Found {len(midi_files)} MIDI files to process")
    success_count = 0
    
    for midi_file in midi_files:
        output_file = output_path / f"house_{midi_file.name}"
        debug_print(f"\nProcessing: {midi_file}")
        
        if create_merged_house_pattern(str(midi_file), str(output_file)):
            success_count += 1
    
    debug_print(f"\nProcessing complete!")
    debug_print(f"Successfully processed {success_count} out of {len(midi_files)} files")
    debug_print(f"Output files are located in: {output_folder}")

def debug_print(message: str):
    """Print debug message with timestamp"""
    now = datetime.now()
    timestamp = now.strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")

if __name__ == "__main__":
    # Process MIDI files from specific directory
    input_dir = "/Users/danoconnor/Desktop/Python/originalmidi"
    output_dir = os.path.join(os.path.dirname(input_dir), "house_versions")
    process_midi_folder(input_dir, output_dir)