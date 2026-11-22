from midiutil import MIDIFile
import os
import random
from datetime import datetime
import glob
import mido
from typing import List, Tuple, Optional

def add_selective_swing(time: float, is_offbeat: bool, is_end: bool) -> float:
    """Add very minimal swing to offbeat notes except for the end of the pattern"""
    if is_offbeat and not is_end:
        swing_amount = random.uniform(0.01, 0.02)
        return time + swing_amount
    return time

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

def extract_drum_notes(midi_file: str) -> List[Tuple[float, int, int]]:
    """Extract drum notes and apply selective swing"""
    try:
        mid = mido.MidiFile(midi_file)
        ticks_per_beat = mid.ticks_per_beat
        drum_notes = []
        current_time = 0
        
        for msg in mid.tracks[0]:
            current_time += msg.time
            if msg.type == 'note_on' and msg.velocity > 0:
                time_in_beats = current_time / ticks_per_beat
                quantized_time = round(time_in_beats * 2) / 2
                if quantized_time < 8:
                    drum_notes.append((quantized_time, msg.note, msg.velocity))
        
        drum_notes.sort(key=lambda x: x[0])
        hihat_times = [t for t, n, v in drum_notes if n == 42]
        end_times = set(hihat_times[-2:]) if hihat_times else set()
        
        final_notes = []
        for time, note, velocity in drum_notes:
            if note == 42:  # Hi-hat
                is_offbeat = (time % 1) == 0.5
                is_end = time in end_times
                final_time = add_selective_swing(time, is_offbeat, is_end)
            else:
                final_time = time
            
            if final_time < 8:
                final_notes.append((final_time, note, velocity))
        
        return sorted(final_notes, key=lambda x: x[0])
        
    except Exception as e:
        print(f"Error reading MIDI file {midi_file}: {str(e)}")
        return []

def create_indie_electronica(drum_file: str, output_file: str) -> bool:
    """Create an indie electronica track using imported drum pattern"""
    
    drum_notes = extract_drum_notes(drum_file)
    if not drum_notes:
        print(f"No drum notes found in {drum_file}")
        return False
    
    midi = MIDIFile(4, file_format=1)
    pattern_length = 8
    total_time = pattern_length * 2
    
    # Set tempo for all tracks
    tempo = random.randint(128, 128)  # Indie electronica tempo range
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Get root note and scale shift for end variation
    root_note = random.choice([36, 38, 40, 41])  # Added F2 as option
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
    
    # Track 3: Add drum pattern twice (Channel 10)
    for repeat in range(2):
        for time, note, velocity in drum_notes:
            if time + (repeat * pattern_length) < total_time:
                midi.addNote(3, 9, note, time + (repeat * pattern_length), 0.45, velocity)
    
    # Create output directory if needed
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    # Write the file
    try:
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        print(f"Successfully created {output_file} (Length: {total_time} beats, End shift: {scale_shift})")
        return True
    except Exception as e:
        print(f"Error writing file: {str(e)}")
        return False

def generate_patterns():
    """Generate patterns using drum files from specified directory"""
    drum_dir = "/Users/danoconnor/Desktop/Python/drumtrack"
    output_dir = "output/indie_electronica"
    os.makedirs(output_dir, exist_ok=True)
    
    drum_files = glob.glob(os.path.join(drum_dir, "*.mid"))
    
    if not drum_files:
        print(f"No MIDI files found in {drum_dir}")
        return
    
    print(f"Found {len(drum_files)} drum files")
    
    for i, drum_file in enumerate(drum_files):
        output_file = os.path.join(output_dir, f"electronica_{i+1:03d}.mid")
        print(f"\nProcessing drum file: {os.path.basename(drum_file)}")
        create_indie_electronica(drum_file, output_file)

if __name__ == "__main__":
    generate_patterns()