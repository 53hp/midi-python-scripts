from midiutil import MIDIFile
import random
from datetime import datetime
import os
from dataclasses import dataclass
from typing import List, Tuple, Dict
import mido
from pathlib import Path

@dataclass
class DrumConfig:
    """Drum MIDI note numbers and defaults"""
    KICK: int = 36      # C1
    SNARE: int = 38     # D1
    HIHAT1: int = 42    # F#1 (closed)
    HIHAT2: int = 43    # G1 (open)

def analyze_midi_file(file_path: str) -> Dict:
    """
    Analyze a MIDI file to extract key information needed for merging
    """
    midi_file = mido.MidiFile(file_path)
    
    analysis = {
        'format': midi_file.type,
        'ticks_per_beat': midi_file.ticks_per_beat,
        'total_time': 0,
        'tempo': None,
        'time_signature': None,
        'key_signature': None,
        'tracks_info': []
    }
    
    # Analyze each track
    for track in midi_file.tracks:
        track_info = {
            'name': None,
            'events': [],
            'notes': [],
            'duration': 0
        }
        
        current_time = 0
        for msg in track:
            current_time += msg.time
            
            if msg.type == 'track_name':
                track_info['name'] = msg.name
            elif msg.type == 'set_tempo':
                analysis['tempo'] = mido.tempo2bpm(msg.tempo)
            elif msg.type == 'time_signature':
                analysis['time_signature'] = (msg.numerator, msg.denominator)
            elif msg.type == 'key_signature':
                analysis['key_signature'] = msg.key
            elif msg.type == 'note_on' or msg.type == 'note_off':
                track_info['notes'].append({
                    'type': msg.type,
                    'note': msg.note,
                    'velocity': msg.velocity if hasattr(msg, 'velocity') else 0,
                    'time': current_time
                })
            
            track_info['events'].append(msg)
            track_info['duration'] = max(track_info['duration'], current_time)
        
        analysis['tracks_info'].append(track_info)
        analysis['total_time'] = max(analysis['total_time'], track_info['duration'])
    
    return analysis

def create_merged_house_pattern(input_midi_path: str, output_file: str) -> bool:
    """
    Create a house pattern based on an input MIDI file's structure
    """
    debug_print(f"Analyzing input MIDI file: {input_midi_path}")
    analysis = analyze_midi_file(input_midi_path)
    
    # Calculate total bars based on the MIDI file length
    total_ticks = analysis['total_time']
    ticks_per_beat = analysis['ticks_per_beat']
    tempo = analysis['tempo'] or 128  # Default to 128 if not specified
    
    # Calculate total beats and bars
    total_beats = total_ticks / ticks_per_beat
    total_bars = total_beats / 4  # Assuming 4/4 time signature
    
    debug_print(f"Input file analysis:")
    debug_print(f"Format: {analysis['format']}")
    debug_print(f"Tempo: {tempo} BPM")
    debug_print(f"Total bars: {total_bars}")
    
    # Create MIDI file with same format as input
    track_count = max(4, len(analysis['tracks_info']))  # At least 4 tracks for house elements
    midi = MIDIFile(track_count, file_format=analysis['format'])
    
    # Set tempo for all tracks
    for track in range(track_count):
        midi.addTempo(track, 0, tempo)
    
    # Generate house patterns
    bass_patterns = [
        [0, 0, 3, None, 0, None, 5, None],
        [0, None, 3, 7, 0, None, -2, None],
        [0, None, 0, 3, 0, 2, None, 0],
        [0, 3, 5, None, 0, -2, None, 0],
    ]
    
    chord_patterns = [
        [0, 1, 0, 1, 0, 1, 0, 1],
        [1, 0, 1, 1, 0, 1, 1, 0],
        [0, 1, 1, 0, 0, 1, 1, 0],
    ]
    
    dyad_intervals = [
        (4, 7),   # Third and fifth
        (7, 12),  # Fifth and octave
        (4, 11),  # Third and seventh
        (7, 11),  # Fifth and seventh
    ]
    
    # House drum patterns
    kick_pattern = [1, 0, 0, 0, 1, 0, 0, 0]  # Four-on-floor
    snare_pattern = [0, 0, 1, 0, 0, 0, 1, 0]  # Classic house snare
    hihat_pattern = [1, 1, 1, 1, 1, 1, 1, 1]  # Eighth notes
    
    # Initialize patterns
    root_notes = [36, 38, 40, 41]  # C2 to F2
    root_note = random.choice(root_notes)
    current_pattern = random.choice(bass_patterns)
    current_chord_pattern = random.choice(chord_patterns)
    current_dyad = random.choice(dyad_intervals)
    
    # Generate patterns for the entire duration
    total_steps = int(total_bars * 8)  # 8 steps per bar
    
    # Track 0: House chords
    time = 0
    debug_print("Generating house chords...")
    for step in range(total_steps):
        position = step % 8
        if current_chord_pattern[position] and current_pattern[position] is not None:
            base_note = root_note + current_pattern[position]
            velocity = random.randint(80, 95)
            for interval in current_dyad:
                midi.addNote(0, 0, base_note + interval, time, 0.3, velocity)
        time += 0.5
    
    # Track 1: Main bassline
    time = 0
    debug_print("Generating main bassline...")
    for step in range(total_steps):
        position = step % 8
        if current_pattern[position] is not None:
            note = root_note + current_pattern[position]
            velocity = random.randint(90, 105)
            if position % 2 == 0:
                velocity = random.randint(95, 110)
            midi.addNote(1, 1, note, time, 0.45, velocity)
        time += 0.5
    
    # Track 2: Held bassline
    time = 0
    debug_print("Generating held bassline...")
    for step in range(total_steps):
        position = step % 8
        if position in [0, 4] and current_pattern[position] is not None:
            note = root_note + current_pattern[position]
            velocity = random.randint(85, 100)
            midi.addNote(2, 2, note, time, 1.0, velocity)
        time += 0.5
    
    # Track 3: House drums
    time = 0
    debug_print("Generating house drum pattern...")
    for step in range(total_steps):
        position = step % 8
        
        # Kick
        if kick_pattern[position]:
            midi.addNote(3, 9, DrumConfig.KICK, time, 0.4, 120)
        
        # Snare
        if snare_pattern[position]:
            midi.addNote(3, 9, DrumConfig.SNARE, time, 0.4, 100)
        
        # Hi-hats
        if hihat_pattern[position]:
            hat_velocity = 100 if position % 2 == 1 else 70
            midi.addNote(3, 9, DrumConfig.HIHAT1, time, 0.2, hat_velocity)
            if position % 2 == 1:
                midi.addNote(3, 9, DrumConfig.HIHAT2, time + 0.2, 0.2, 85)
        
        time += 0.5
    
    # Add any remaining tracks from original MIDI if present
    if len(analysis['tracks_info']) > 4:
        for i, track_info in enumerate(analysis['tracks_info'][4:], start=4):
            # Add original track events
            pass  # Implement based on specific requirements
    
    debug_print("Pattern generation complete")
    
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
    """
    Process all MIDI files in a folder and create house versions
    """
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