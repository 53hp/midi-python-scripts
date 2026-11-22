from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_lcd_soundsystem_track(output_file: str, bars: int = 16, tempo: int = 128):
    """Create an LCD Soundsystem-inspired MIDI track with gradual build-up"""
    midi = MIDIFile(4, file_format=1)
    
    # Tempo typical of LCD Soundsystem
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Root notes with LCD-style intervals
    root_notes = [45, 48, 50]  # A2, C3, D3 - mid-range, slightly quirky
    root_note = random.choice(root_notes)
    
    # More complex, evolving patterns
    synth_patterns = [
        # Gradual evolution patterns
        [0, 0, 5, 5, 7, 7, 12, 12, 0, 0, 5, 5, 7, 7, 12, 12],  # Repeating with slight variations
        [0, 5, 7, 12, 0, 5, 7, 12, 5, 7, 12, 0, 5, 7, 12, 0],  # Shifting pattern
        [0, 0, 0, 7, 7, 7, 12, 12, 5, 5, 5, 0, 0, 0, 7, 7],  # Incremental build
    ]
    
    bass_patterns = [
        # LCD-style basslines: repetitive but with subtle changes
        [0, 0, 0, 0, 7, 7, 7, 7, 12, 12, 12, 12, 5, 5, 5, 5],  # Held notes with progression
        [0, 0, 5, 5, 7, 7, 12, 12, 0, 0, 5, 5, 7, 7, 12, 12],  # Alternating pattern
        [0, 5, 7, 12, 0, 5, 7, 12, 5, 7, 12, 0, 0, 5, 7, 12],  # Complex walking line
    ]
    
    # Drum patterns with LCD Soundsystem's characteristic rhythm
    kick_pattern = [
        1, 0, 0, 0, 1, 0, 0, 1,  # First half
        1, 0, 0, 0, 1, 0, 0, 1   # Second half with slight variation
    ]
    
    snare_pattern = [
        0, 0, 1, 0, 0, 0, 1, 0,  # First half
        0, 0, 1, 0, 0, 1, 0, 1   # Second half with added syncopation
    ]
    
    hihat_pattern = [1, 1, 1, 1, 1, 1, 1, 1] * 2  # Constant eighth notes
    
    # Track 0: Lead Synth (Channel 1) - Gradual Build
    time = 0
    current_pattern = random.choice(synth_patterns)
    
    for beat in range(bars * 8):
        position = beat % 16
        
        # Gradually increase intensity
        if beat < (bars * 8 // 2):
            velocity = random.randint(60, 80)  # Softer first half
        else:
            velocity = random.randint(80, 100)  # Louder second half
        
        if current_pattern[position] is not None:
            note = root_note + current_pattern[position]
            midi.addNote(0, 0, note, time, 0.4, velocity)
        
        time += 0.5
    
    # Track 1: Bass Synth (Channel 2) - Evolving Pattern
    time = 0
    current_bass_pattern = random.choice(bass_patterns)
    
    for beat in range(bars * 8):
        position = beat % 16
        
        if current_bass_pattern[position] is not None:
            note = root_note + current_bass_pattern[position] - 12  # Lower octave
            
            # Increase bass intensity in second half
            if beat < (bars * 8 // 2):
                velocity = random.randint(70, 90)
            else:
                velocity = random.randint(90, 110)
            
            midi.addNote(1, 1, note, time, 0.4, velocity)
        
        time += 0.5
    
    # Track 2: Pad/Chord Layers (Channel 3) - Sparse to Dense
    time = 0
    chord_notes = [0, 4, 7]  # Major chord structure
    
    for beat in range(bars * 8):
        position = beat % 16
        
        # Gradually increase chord density
        if position in [0, 4, 8, 12] or (beat >= (bars * 8 // 2) and position in [2, 6, 10, 14]):
            velocity = random.randint(50, 70) if beat < (bars * 8 // 2) else random.randint(60, 80)
            
            for chord_offset in chord_notes:
                note = root_note + chord_offset
                midi.addNote(2, 2, note, time, 1.0, velocity)
        
        time += 0.5
    
    # Track 3: Drums (Channel 10) - LCD Soundsystem-style
    time = 0
    for beat in range(bars * 8):
        position = beat % 16
        
        # Kick drum with subtle variation
        if kick_pattern[position]:
            velocity = random.randint(100, 120)
            midi.addNote(3, 9, 36, time, 0.4, velocity)
        
        # Snare with syncopation
        if snare_pattern[position]:
            velocity = random.randint(90, 110)
            midi.addNote(3, 9, 38, time, 0.4, velocity)
        
        # Constant hi-hat with dynamic velocity
        if hihat_pattern[position]:
            velocity = random.randint(70, 90)
            midi.addNote(3, 9, 42, time, 0.4, velocity)
        
        # Optional cowbell (very LCD Soundsystem!)
        if random.random() < 0.2:  # 20% chance
            midi.addNote(3, 9, 56, time, 0.2, random.randint(60, 80))
        
        time += 0.5
    
    # Create output directory
    os.makedirs("output/lcdsoundsystem", exist_ok=True)
    
    # Write the file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Created LCD Soundsystem-inspired track: {output_file}")

def generate_lcd_tracks(num_tracks: int = 10):
    """Generate multiple LCD Soundsystem-style tracks"""
    for i in range(num_tracks):
        now = datetime.now()
        # Choose between 128 and 138 BPM
        tempo = random.choice([128, 138])
        filename = f"output/lcdsoundsystem/LCD_{i+1:03d}_BPM{tempo}_{now.month:02d}{now.day:02d}.mid"
        create_lcd_soundsystem_track(filename, bars=16, tempo=tempo)

if __name__ == "__main__":
    generate_lcd_tracks(10)