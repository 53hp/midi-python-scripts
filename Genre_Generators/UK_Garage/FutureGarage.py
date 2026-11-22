from midiutil import MIDIFile
import random
from datetime import datetime
import os

class DrumConfig:
    """Drum MIDI note numbers and defaults"""
    KICK = 36    # C1
    SNARE = 38   # D1
    HIHAT1 = 42  # F#1 (closed)
    HIHAT2 = 43  # G1 (open)

def get_hihat_velocity(is_accent):
    """Get velocity for hi-hats based on whether it's an accent or not"""
    if is_accent:
        return random.randint(95, 100)  # High velocity for accents
    return random.randint(65, 70)       # Low velocity for non-accents

def create_futuregarage_pattern(output_file: str, bars: int = 2) -> bool:
    """Create a future garage pattern with alternating hi-hat velocities"""
    
    midi = MIDIFile(5, file_format=1)  # 5 tracks
    
    # Set tempo for all tracks
    tempo = 140
    for track in range(5):
        midi.addTempo(track, 0, tempo)
    
    # Define patterns
    kick_pattern = [
        1, 0, 0, 0, 1, 0, 0, 0,  # First bar
        1, 0, 0, 0, 1, 0, 0, 0   # Second bar
    ]
    
    snare_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,  # First bar
        1, 0, 0, 1, 0, 1, 0, 1   # Second bar
    ]
    
    # Hi-hat patterns with accent markers (1 = accent, 2 = non-accent)
    hihat_pattern1 = [
        1, 2, 1, 0, 1, 2, 1, 0,  # First bar
        1, 2, 1, 0, 1, 2, 1, 1   # Second bar
    ]
    
    hihat_pattern2 = [
        0, 1, 0, 2, 0, 1, 0, 2,  # First bar
        0, 1, 0, 2, 0, 1, 0, 2   # Second bar
    ]
    
    # Track 0-4: All drums on Channel 10
    time = 0
    for repeat in range(bars):
        for step in range(16):
            current_time = time
            
            # First hi-hat pattern
            if hihat_pattern1[step] > 0:
                is_accent = (hihat_pattern1[step] == 1)
                velocity = get_hihat_velocity(is_accent)
                midi.addNote(3, 9, DrumConfig.HIHAT1, current_time, 0.25, velocity)
            
            # Second hi-hat pattern
            if hihat_pattern2[step] > 0:
                is_accent = (hihat_pattern2[step] == 1)
                velocity = get_hihat_velocity(is_accent)
                midi.addNote(4, 9, DrumConfig.HIHAT2, current_time, 0.25, velocity)
            
            # Kick drum
            if kick_pattern[step]:
                velocity = random.randint(100, 115)
                midi.addNote(0, 9, DrumConfig.KICK, current_time, 0.25, velocity)
            
            # Snare/rim
            if snare_pattern[step]:
                velocity = random.randint(90, 105)
                midi.addNote(1, 9, DrumConfig.SNARE, current_time, 0.25, velocity)
            
            time += 0.25  # Sixteenth notes
    
    # Track 2: Main bassline (Channel 2)
    time = 0
    bass_note = 36  # C2
    bass_pattern = [0, -2, 2, 0, -3, 0, 2, -2]
    
    for bar in range(bars * 2):
        for step in range(8):
            velocity = random.randint(90, 105)
            note = bass_note + bass_pattern[step % len(bass_pattern)]
            midi.addNote(2, 1, note, time, 0.45, velocity)
            time += 0.25
    
    # Create output directory if needed
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    # Write the file
    try:
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        print(f"Successfully created {output_file}")
        return True
    except Exception as e:
        print(f"Error writing file: {str(e)}")
        return False

def generate_patterns(num_patterns: int = 5):
    """Generate multiple patterns"""
    output_dir = "output/futuregarage"
    os.makedirs(output_dir, exist_ok=True)
    
    for i in range(num_patterns):
        filename = os.path.join(output_dir, f"futuregarage_{i+1:03d}.mid")
        create_futuregarage_pattern(filename, bars=4)

if __name__ == "__main__":
    generate_patterns()