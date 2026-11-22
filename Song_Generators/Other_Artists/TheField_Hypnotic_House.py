from midiutil import MIDIFile
import os
import random
from datetime import datetime
import glob
from typing import List, Tuple, Optional
import mido

def get_verse_chord() -> Tuple[List[int], str]:
    """Get verse chord voicings (more sparse)"""
    chords = [
        ([0, 4, 7, 11], "maj7"),       # Major 7th
        ([0, 3, 7, 10], "min7"),       # Minor 7th
        ([0, 4, 7, 9], "maj6"),        # Major 6th
        ([0, 3, 7, 9], "min6"),        # Minor 6th
    ]
    return random.choice(chords)

def get_chorus_chord() -> Tuple[List[int], str]:
    """Get chorus chord voicings (more full)"""
    chords = [
        ([0, 4, 7, 11, 14], "maj9"),   # Major 9th
        ([0, 3, 7, 10, 14], "min9"),   # Minor 9th
        ([0, 4, 7, 11, 16], "maj11"),  # Major 11th
        ([0, 4, 7, 9, 14], "maj6/9"),  # Major 6/9
    ]
    return random.choice(chords)

def get_float_bass(is_chorus: bool) -> List[int]:
    """Get bass movement patterns based on section"""
    if is_chorus:
        patterns = [
            [0, 0, 7, 7, 5, 5, 3, 3],             # More movement
            [0, 3, 7, 5, 3, 0, -2, 0],            # Melodic line
            [0, 7, 5, 3, 0, 7, 5, 3],             # Active pattern
        ]
    else:
        patterns = [
            [0, None, 7, None, 5, None, 3, None],  # Spacey verse
            [0, None, None, 7, None, 5, None, 0],  # Minimal verse
            [0, None, 3, None, 0, None, -2, None], # Deep movement
        ]
    return random.choice(patterns)

def get_random_drum_file(drum_folder: str) -> str:
    """Get a random drum file from the specified folder"""
    drum_files = glob.glob(os.path.join(drum_folder, "*.mid"))
    if not drum_files:
        raise ValueError(f"No MIDI files found in {drum_folder}")
    return random.choice(drum_files)

def read_drum_midi(drum_file: str, total_bars: int) -> List[Tuple[float, int, int, int]]:
    """Read drum MIDI file and return list of (time, note, velocity, duration) tuples - hi-hats only"""
    mid = mido.MidiFile(drum_file)
    drum_notes = []
    current_time = 0
    total_beats = total_bars * 4  # Total beats (32 beats for 8 bars)
    
    # Convert MIDI ticks to seconds
    ticks_per_beat = mid.ticks_per_beat
    
    for msg in mid.tracks[0]:
        current_time += msg.time
        if msg.type == 'note_on' and msg.velocity > 0:
            # Only process hi-hat notes (42 closed hi-hat, 43 open hi-hat)
            if msg.note in [42, 43]:  # Correct hi-hat notes
                # Find the corresponding note_off message
                note_off_time = current_time
                for next_msg in mid.tracks[0]:
                    note_off_time += next_msg.time
                    if next_msg.type == 'note_off' or (next_msg.type == 'note_on' and next_msg.velocity == 0):
                        if next_msg.note == msg.note:
                            duration = note_off_time - current_time
                            break
                
                # Convert time and duration from ticks to beats
                time_in_beats = current_time / ticks_per_beat
                duration_in_beats = duration / ticks_per_beat
                
                # Loop the pattern every 2 bars until we reach 8 bars
                base_time = time_in_beats
                while base_time < total_beats:
                    # Only add if this note won't extend past 8 bars
                    if base_time + duration_in_beats <= total_beats:
                        drum_notes.append((base_time, msg.note, msg.velocity, duration_in_beats))
                    base_time += 8  # Add 2 bars (8 beats)
    
    return drum_notes

def add_four_on_floor(midi, track, total_bars: int):
    """Add alternating kick and snare pattern"""
    # Include the full 8 bars (0 through 8)
    for bar in range(total_bars + 1):
        for beat in range(4):
            time = bar * 4 + beat
            
            # Only add if we're within the 8 bar limit
            if time < total_bars * 4:
                if beat % 2 == 0:  # Beats 1 and 3
                    midi.addNote(track, 9, 36, time, 0.2, 100)  # Kick
                else:  # Beats 2 and 4
                    midi.addNote(track, 9, 38, time, 0.2, 90)  # Snare

def create_float_house(drum_folder: str, output_file: str) -> bool:
    """Create a floating house track with verse-chorus structure"""
    try:
        midi = MIDIFile(4, file_format=1)
        section_length = 4  # 4 bars per section
        total_bars = 8    # 8 bars total for perfect drum loop
        total_time = total_bars * 4  # 4 beats per bar
        
        # Set fixed tempo at 128 BPM
        tempo = 128
        for track in range(4):
            midi.addTempo(track, 0, tempo)
        
        # Get root note
        root_note = random.choice([36, 38, 40])  # C2, D2, E2
        print(f"Root note: {root_note}")
        
        # Get initial progressions
        verse_chord, verse_type = get_verse_chord()
        chorus_chord, chorus_type = get_chorus_chord()
        print(f"Verse: {verse_type}, Chorus: {chorus_type}")
        
        # Track 0: Floating pads (Channel 1)
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 6  # Bars 4-5 are chorus
            current_chord = chorus_chord if is_chorus else verse_chord
            
            time = bar * 4
            base_velocity = random.randint(70, 85) if is_chorus else random.randint(60, 75)
            
            # Use shorter duration near pattern end
            if bar >= total_bars - 1:
                duration = 0.45
            else:
                duration = random.uniform(3.5, 3.9)
            
            # Add pad notes
            for interval in current_chord:
                velocity = base_velocity + random.randint(-5, 5)
                midi.addNote(0, 0, root_note + interval + 24, time, duration, velocity)
                
                # Add octave doubles in chorus
                if is_chorus and random.random() < 0.4:
                    midi.addNote(0, 0, root_note + interval + 36, time + 0.5, duration - 0.5, velocity - 10)
        
        # Track 1: Deep bass (Channel 2)
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 6
            bass_pattern = get_float_bass(is_chorus)
            base_velocity = random.randint(90, 100) if is_chorus else random.randint(85, 95)
            
            for eighth in range(8):
                time = bar * 4 + eighth * 0.5
                if bass_pattern[eighth % len(bass_pattern)] is not None:
                    note = root_note + bass_pattern[eighth % len(bass_pattern)] - 12
                    velocity = base_velocity + random.randint(-5, 5)
                    
                    if bar >= total_bars - 1:
                        duration = 0.45
                    else:
                        duration = random.uniform(0.8, 1.2) if is_chorus else random.uniform(1.2, 1.6)
                        
                    midi.addNote(1, 1, note, time, duration, velocity)
        
        # Track 2: Sub bass (Channel 3)
        for bar in range(total_bars):
            is_chorus = 4 <= bar < 6
            time = bar * 4
            velocity = random.randint(80, 90) if is_chorus else random.randint(75, 85)
            
            if bar >= total_bars - 1:
                duration = 3.9
            else:
                duration = 3.9 if is_chorus else 3.5
                
            midi.addNote(2, 2, root_note - 24, time, duration, velocity)
        
        # Track 3: External drum pattern (Channel 10) - hi-hats only
        drum_file = get_random_drum_file(drum_folder)
        print(f"Using drum file: {os.path.basename(drum_file)}")
        drum_notes = read_drum_midi(drum_file, total_bars)
        
        # Add the hi-hats from the MIDI file
        for time, note, velocity, duration in drum_notes:
            midi.addNote(3, 9, note, time, duration, velocity)
            
        # Add alternating kick and snare pattern
        add_four_on_floor(midi, 3, total_bars)
        
        # Create output directory if needed
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # Write file
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        return True
        
    except Exception as e:
        print(f"Error creating song: {str(e)}")
        return False

def generate_patterns():
    """Generate multiple patterns and verify creation"""
    output_dir = "output/float_house"
    drum_folder = "/Users/danoconnor/Desktop/Python/Midibeats128"
    os.makedirs(output_dir, exist_ok=True)
    
    num_patterns = 25
    created_files = []
    failed_files = []
    
    print(f"Generating {num_patterns} float house patterns...")
    
    for i in range(num_patterns):
        output_file = os.path.join(output_dir, f"float_{i+1:03d}.mid")
        print(f"\nGenerating pattern {i+1}/{num_patterns}")
        success = create_float_house(drum_folder, output_file)
        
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