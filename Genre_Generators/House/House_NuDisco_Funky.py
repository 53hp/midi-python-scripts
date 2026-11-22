from midiutil import MIDIFile
import os
import random
from datetime import datetime
import glob
from typing import List, Tuple, Optional

def get_disco_chord() -> Tuple[List[int], str]:
    """Get chord voicing - classic house style"""
    chords = [
        ([0, 4, 7], "maj"),        # Major triad
        ([0, 3, 7], "min"),        # Minor triad
        ([0, 5, 7], "sus4"),       # Sus4
        ([0, 4, 7, 10], "7th")     # Dominant 7th - classic house sound
    ]
    return random.choice(chords)

def get_funky_bass_pattern() -> List[Tuple[int, float, float]]:
    """Return a funky bass pattern as (note offset, time offset, duration)"""
    patterns = [
        # Funky walk
        [(0, 0, 0.75), (7, 0.75, 0.25), (5, 1.0, 0.5), (3, 1.5, 0.5), 
         (0, 2.0, 0.5), (-2, 2.5, 0.5), (0, 3.0, 1.0)],
        
        # Disco groove
        [(0, 0, 0.5), (3, 0.5, 0.5), (5, 1.0, 0.75), (3, 1.75, 0.25),
         (0, 2.0, 1.0), (7, 3.0, 0.5), (5, 3.5, 0.5)],
        
        # Classic disco
        [(0, 0, 1.0), (7, 1.0, 0.5), (5, 1.5, 0.5), (3, 2.0, 0.5),
         (0, 2.5, 0.5), (2, 3.0, 0.5), (0, 3.5, 0.5)]
    ]
    pattern = random.choice(patterns)
    print(f"Using bass pattern: {patterns.index(pattern) + 1}")
    return pattern

def get_arp_pattern(chord: List[int]) -> List[Tuple[int, float, float]]:
    """Return varied arpeggio patterns"""
    patterns = {
        'repeating': [
            (chord[0], 0.00, 0.24), (chord[2], 0.25, 0.24),
            (chord[1], 0.50, 0.24), (chord[2], 0.75, 0.24),
            (chord[0], 1.00, 0.24), (chord[2], 1.25, 0.24),
            (chord[1], 1.50, 0.24), (chord[2], 1.75, 0.24),
            (chord[0], 2.00, 0.24), (chord[2], 2.25, 0.24),
            (chord[1], 2.50, 0.24), (chord[2], 2.75, 0.24),
            (chord[0], 3.00, 0.24), (chord[2], 3.25, 0.24),
            (chord[1], 3.50, 0.24), (chord[2], 3.75, 0.24)
        ],
        
        'syncopated': [
            (chord[0], 0.00, 0.24), (chord[2], 0.25, 0.24),
            (chord[0] + 12, 0.50, 0.24), (chord[2], 0.75, 0.24),
            (chord[1], 1.00, 0.24), (chord[2], 1.25, 0.24),
            (chord[0] + 12, 1.50, 0.24), (chord[1], 1.75, 0.24),
            (chord[0], 2.00, 0.24), (chord[2], 2.25, 0.24),
            (chord[0] + 12, 2.50, 0.24), (chord[2], 2.75, 0.24),
            (chord[1], 3.00, 0.24), (chord[2], 3.25, 0.24),
            (chord[0] + 12, 3.50, 0.24), (chord[1], 3.75, 0.24)
        ],
        
        'complex': [
            (chord[0], 0.00, 0.24), (chord[1], 0.25, 0.24),
            (chord[2], 0.50, 0.24), (chord[1], 0.75, 0.24),
            (chord[0] + 12, 1.00, 0.24), (chord[2], 1.25, 0.24),
            (chord[1], 1.50, 0.24), (chord[0], 1.75, 0.24),
            (chord[2], 2.00, 0.24), (chord[0] + 12, 2.25, 0.24),
            (chord[1], 2.50, 0.24), (chord[2], 2.75, 0.24),
            (chord[0], 3.00, 0.24), (chord[1], 3.25, 0.24),
            (chord[2], 3.50, 0.24), (chord[0] + 12, 3.75, 0.24)
        ]
    }
    
    pattern_type = random.choice(list(patterns.keys()))
    print(f"Using {pattern_type} arpeggio pattern")
    return patterns[pattern_type]

def clamp_note_to_g2(note: int) -> int:
    """Ensure note doesn't exceed G2 (43)"""
    while note > 43:
        note -= 12
    return note

def create_disco(output_file: str) -> bool:
    """Create a house track with classic chord progressions"""
    try:
        midi = MIDIFile(4, file_format=1)
        
        total_bars = 16    # 16 bars total
        total_beats = total_bars * 4
        
        # Define MIDI channels for each track (in code these are 0-based, but show as 1-based in hardware)
        CHORD_CHANNEL = 0    # Channel 1 in Eurorack/hardware
        BASS_CHANNEL = 1     # Channel 2 in Eurorack/hardware
        ARP_CHANNEL = 2      # Channel 3 in Eurorack/hardware
        DRUMS_CHANNEL = 9    # Channel 10 in Eurorack/hardware
        
        # Set tempo
        tempo = 128  # House tempo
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
            chord, chord_type = get_disco_chord()
            print(f"Bar {bar+1}-{bar+2}: {chord_type}")
            
            # Add sustained chord
            base_velocity = random.randint(85, 100) if is_chorus else random.randint(75, 90)
            for interval in chord:
                # Sustained chord for 8 beats
                midi.addNote(0, CHORD_CHANNEL, root_note + interval + 24, time, 8.0, base_velocity)
                chord_count += 1
            
            # Bass pattern - funky variations
            bass_pattern = get_funky_bass_pattern()
            for note_offset, time_offset, duration in bass_pattern:
                bass_time = time + time_offset
                bass_note = clamp_note_to_g2(root_note + note_offset)
                midi.addNote(1, BASS_CHANNEL, bass_note, bass_time, duration, base_velocity + 5)
                bass_count += 1
            
            # Arpeggiator line - continuous 16th notes
            arp_pattern = get_arp_pattern(chord)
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
    output_dir = "output/disco"
    os.makedirs(output_dir, exist_ok=True)
    
    now = datetime.now()
    date_str = f"{now.month:02d}{now.day:02d}"
    
    num_patterns = 25
    print(f"Generating {num_patterns} house patterns...")
    
    for i in range(num_patterns):
        output_file = os.path.join(output_dir, f"house_{date_str}_{i+1:03d}.mid")
        print(f"\nGenerating pattern {i+1}/{num_patterns}")
        create_disco(output_file)

if __name__ == "__main__":
    generate_patterns()