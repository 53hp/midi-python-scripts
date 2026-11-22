from midiutil import MIDIFile
import os
import random
from datetime import datetime
import glob
from typing import List, Tuple, Optional

def get_minimal_chord() -> Tuple[List[int], str]:
    """Get minimal house chord voicing"""
    chords = [
        ([0, 4, 7], "maj"),        # Major
        ([0, 3, 7], "min"),        # Minor
        ([0, 5, 7], "sus4"),       # Sus4
        ([0, 2, 7], "sus2")        # Sus2
    ]
    return random.choice(chords)

def get_bass_note(previous_note: int) -> int:
    """Get minimal bass note (relative to root), different from previous"""
    possible_notes = [0, 2, 3, 5, 7, -2]
    if previous_note in possible_notes:
        possible_notes.remove(previous_note)
    return random.choice(possible_notes)

def get_arp_pattern(chord: List[int]) -> List[Tuple[int, float, float]]:
    """Generate chord-based arpeggio patterns"""
    # Each pattern runs for one bar (16 sixteenth notes)
    patterns = {
        'up': [
            chord[0], chord[1], chord[2], chord[0] + 12,  # Up through chord with octave
            chord[0], chord[1], chord[2], chord[0] + 12,
            chord[0], chord[1], chord[2], chord[0] + 12,
            chord[0], chord[1], chord[2], chord[0] + 12
        ],
        'down': [
            chord[0] + 12, chord[2], chord[1], chord[0],  # Down through chord from octave
            chord[0] + 12, chord[2], chord[1], chord[0],
            chord[0] + 12, chord[2], chord[1], chord[0],
            chord[0] + 12, chord[2], chord[1], chord[0]
        ],
        'up_down': [
            chord[0], chord[1], chord[2], chord[0] + 12,  # Up and down
            chord[2], chord[1], chord[0], chord[1],
            chord[0], chord[1], chord[2], chord[0] + 12,
            chord[2], chord[1], chord[0], chord[1]
        ],
        'inside_out': [
            chord[1], chord[0], chord[2], chord[1],  # Middle, low, high, middle
            chord[1], chord[0], chord[2], chord[1],
            chord[1], chord[0], chord[2], chord[1],
            chord[1], chord[0], chord[2], chord[1]
        ]
    }
    
    pattern_type = random.choice(list(patterns.keys()))
    print(f"Using {pattern_type} arpeggio pattern")
    return [(note, beat * 0.25, 0.24) for beat, note in enumerate(patterns[pattern_type])]

def clamp_note_to_g2(note: int) -> int:
    """Ensure note doesn't exceed G2 (43)"""
    while note > 43:
        note -= 12
    return note

def create_minhouse(output_file: str) -> bool:
    """Create a minimal house track with sustained chords and arpeggios"""
    try:
        midi = MIDIFile(4, file_format=1)
        
        total_bars = 16    # 16 bars total
        total_beats = total_bars * 4
        
        # Define MIDI channels for each track (in code these are 0-based, but show as 1-based in hardware)
        CHORD_CHANNEL = 0    # Channel 1 in Eurorack/hardware
        BASS_CHANNEL = 1     # Channel 2 in Eurorack/hardware
        ARP_CHANNEL = 2      # Channel 3 in Eurorack/hardware
        DRUMS_CHANNEL = 9    # Channel 10 in Eurorack/hardware
        
        # Set fixed tempo of 128 BPM
        tempo = 128
        for track in range(4):
            midi.addTempo(track, 0, tempo)
        
        # Get root note
        root_note = random.choice([36, 38, 40])  # C2, D2, E2
        print(f"Root note: {root_note}")
        
        # Track counters for verification
        chord_count = 0
        bass_count = 0
        arp_count = 0
        drum_count = 0
        
        # Generate patterns
        for bar in range(0, total_bars, 2):  # Process 2 bars at a time (8 beats)
            time = bar * 4
            is_chorus = 4 <= bar < 12  # Chorus in middle section
            
            # Get chord for this 8-beat section
            chord, chord_type = get_minimal_chord()
            print(f"Bar {bar+1}-{bar+2}: {chord_type}")
            
            # Add sustained chord
            base_velocity = random.randint(85, 100) if is_chorus else random.randint(75, 90)
            for interval in chord:
                # Sustained chord for 8 beats
                midi.addNote(0, CHORD_CHANNEL, root_note + interval + 24, time, 8.0, base_velocity)
                chord_count += 1
            
            # Bass pattern - consistent rolling pattern with alternating velocities
            bass_note = get_bass_note(-1)  # Get initial bass note
            for beat in range(8):  # Process 8 beats
                current_time = time + beat
                # Add eighth notes with alternating velocities
                for eighth in range(2):
                    eighth_time = current_time + (eighth * 0.5)
                    bass = clamp_note_to_g2(root_note + bass_note)
                    # Alternate between strong and soft velocities
                    bass_vel = base_velocity + 10 if eighth == 0 else (base_velocity - 10)
                    midi.addNote(1, BASS_CHANNEL, bass, eighth_time, 0.45, bass_vel)
                    bass_count += 1
            
            # Arpeggiator line - using chord-based patterns
            arp_pattern = get_arp_pattern(chord)  # Get pattern for this chord
            for note, offset, duration in arp_pattern:
                arp_time = time + offset
                midi.addNote(2, ARP_CHANNEL, root_note + note + 12, arp_time, duration, base_velocity)
                arp_count += 1
        
        # Minimal house drums
        for beat in range(total_beats):
            time = float(beat)
            base_velocity = random.randint(100, 115)
            
            # Four-on-the-floor kick
            midi.addNote(3, DRUMS_CHANNEL, 36, time, 0.5, base_velocity)
            drum_count += 1
            
            # Minimal snare/clap on 2 and 4
            if beat % 4 in [1, 3]:
                midi.addNote(3, DRUMS_CHANNEL, 38, time, 0.5, base_velocity - 20)
                drum_count += 1
            
            # Hi-hat pattern
            for eighth in range(2):
                eighth_time = time + (eighth * 0.5)
                
                # Closed hi-hats (42) - constant 8th notes with velocity variation
                closed_vel = base_velocity - 20 if eighth == 0 else (base_velocity - 40)
                midi.addNote(3, DRUMS_CHANNEL, 42, eighth_time, 0.25, closed_vel)
                drum_count += 1
                
                # Open hi-hats (43) - on beats 1 and 3 (opposite to snare)
                if beat % 4 == 0 and eighth == 0:  # Beat 1
                    midi.addNote(3, DRUMS_CHANNEL, 43, eighth_time, 0.25, base_velocity - 10)
                    drum_count += 1
                elif beat % 4 == 2 and eighth == 0:  # Beat 3
                    midi.addNote(3, DRUMS_CHANNEL, 43, eighth_time, 0.25, base_velocity - 10)
                    drum_count += 1
        
        print("\nTrack Summary:")
        print(f"Chord notes: {chord_count}")
        print(f"Bass notes: {bass_count}")
        print(f"Arpeggio notes: {arp_count}")
        print(f"Drum notes: {drum_count}")
        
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
    output_dir = "output/minhouse"
    os.makedirs(output_dir, exist_ok=True)
    
    now = datetime.now()
    date_str = f"{now.month:02d}{now.day:02d}"
    
    num_patterns = 25
    print(f"Generating {num_patterns} minimal house patterns...")
    
    for i in range(num_patterns):
        output_file = os.path.join(output_dir, f"min_{date_str}_{i+1:03d}.mid")
        print(f"\nGenerating pattern {i+1}/{num_patterns}")
        create_minhouse(output_file)

if __name__ == "__main__":
    generate_patterns()