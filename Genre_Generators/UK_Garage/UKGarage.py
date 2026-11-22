from midiutil import MIDIFile
import random
from datetime import datetime
import os

class DrumConfig:
    KICK = 36    # C1
    SNARE = 38   # D1
    HIHAT1 = 42  # F#1 (closed)
    HIHAT2 = 43  # G1 (open)

class ArpType:
    SKIPSTEP = 'skipstep'  # More garage-like pattern
    BOUNCE = 'bounce'      # Root-top-root-middle bounce pattern
    SYNCOPATED = 'syncopated'  # With rhythmic gaps

def get_chord_notes(root):
    """Get notes for a minor 7th chord"""
    return [root, root + 3, root + 7, root + 10]  # minor 7th chord

def get_arp_notes(root: int, arp_type: str) -> list:
    """Generate arpeggio pattern based on type"""
    notes = get_chord_notes(root)
    
    if arp_type == ArpType.SKIPSTEP:
        skip_pattern = []
        for i in range(0, len(notes), 2):
            skip_pattern.append(notes[i])
        return skip_pattern + [notes[-1]]
    elif arp_type == ArpType.BOUNCE:
        return [notes[0], notes[-1], notes[0], notes[2], 
                notes[0], notes[-1], notes[0], notes[1]]
    else:  # SYNCOPATED
        return [notes[0], None, notes[2], notes[1], 
                notes[3], None, notes[1], notes[0]]

def create_garage_pattern(output_file, bars=32):
    midi = MIDIFile(4)
    
    # Set tempo
    tempo = 130
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Patterns
    kick_pattern = [1, 0, 0, 0, 1, 0, 0, 0]
    snare_pattern = [0, 0, 1, 0, 0, 0, 1, 0]
    hihat_pattern = [1, 1, 1, 1, 1, 1, 1, 1]
    bass_pattern = [1, 0, 0, 1, 0, 1, 0, 0]  # More movement for bassline
    
    # Chord progression (in semitones from root)
    progression = [0, 5, 3, 7]  # i, v, III, VII
    
    # Root note (C2)
    root_note = 36
    
    # Choose arp type
    arp_type = random.choice([ArpType.SKIPSTEP, ArpType.BOUNCE, ArpType.SYNCOPATED])
    print(f"Using arp type: {arp_type}")
    
    # Track 0: Chords
    time = 0
    for bar in range(0, bars, 2):  # Change every 2 bars
        current_root = root_note + progression[(bar // 2) % 4]
        chord_notes = get_chord_notes(current_root)
        # Add all chord notes
        for note in chord_notes:
            midi.addNote(0, 0, note, time, 4.0, 90)  # Full 2 bars duration
        time += 4.0

    # Track 1: Moving Bassline
    time = 0
    for bar in range(0, bars, 2):  # Still changes every 2 bars
        current_root = root_note + progression[(bar // 2) % 4]
        for beat in range(16):  # 16 beats for 2 bars
            if bass_pattern[beat % 8]:  # Repeat pattern for second bar
                velocity = 100 if beat % 8 == 0 else 90  # Emphasize downbeat
                midi.addNote(1, 1, current_root, time, 0.4, velocity)
            time += 0.25  # 16th notes

    # Track 2: Arpeggio (based on chord progression)
    time = 0
    for bar in range(0, bars, 2):
        current_root = root_note + progression[(bar // 2) % 4]
        arp_notes = get_arp_notes(current_root, arp_type)
        for beat in range(16):  # 16 sixteenth notes in 2 bars
            if beat < len(arp_notes) and arp_notes[beat % len(arp_notes)] is not None:
                note = arp_notes[beat % len(arp_notes)]
                velocity = 85 if beat % 2 == 0 else 70
                swing = 0.02 if beat % 2 == 1 else 0
                midi.addNote(2, 2, note, time + swing, 0.2, velocity)
            time += 0.25

    # Track 3: Drums
    time = 0
    for bar in range(bars):
        for beat in range(8):
            # Kick
            if kick_pattern[beat]:
                midi.addNote(3, 9, DrumConfig.KICK, time, 0.2, 100)
            # Snare
            if snare_pattern[beat]:
                midi.addNote(3, 9, DrumConfig.SNARE, time, 0.2, 90)
            # Hihat
            if hihat_pattern[beat]:
                velocity = 80 if beat % 2 == 0 else 60
                midi.addNote(3, 9, DrumConfig.HIHAT1, time, 0.1, velocity)
            time += 0.5
    
    # Create directory and write file
    os.makedirs("output", exist_ok=True)
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    print(f"Created file: {output_file}")
    return True

if __name__ == "__main__":
    output_file = "output/uk_garage.mid"
    create_garage_pattern(output_file)