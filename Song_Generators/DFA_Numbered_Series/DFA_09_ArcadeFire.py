from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_arcade_fire_style(output_file: str, length_minutes: float = 5.0, root_note: int = 48):
    """
    Create a MIDI file inspired by Arcade Fire's indie rock sound with
    atmospheric elements, building intensity, and a driving rhythm section.
    """
    midi = MIDIFile(4)  # Create a MIDI file with 4 tracks
    tempo = 135  # Energetic but not too fast
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 4)     # Track 0: Electric Piano (Device ch 1)
    midi.addProgramChange(1, 1, 0, 33)    # Track 1: Bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 48)    # Track 2: Strings/Pads (Device ch 3)
    # Track 3: Drums (Device ch 10)
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # Main melodic pattern - driving eighth notes with occasional holds
    melody_pattern = [
        0, 2, 4, 2, 0, 2, 4, 7,
        4, 2, 0, -3, -5, -999, -3, 0
    ]
    
    # Secondary pattern for intensity sections
    melody_pattern2 = [
        7, 4, 7, 9, 7, 4, 7, 4,
        7, 4, 2, 0, -3, -5, -3, 0
    ]
    
    # Driving indie rock bassline
    bass_pattern = [
        0, 0, 0, 0, -5, -5, -5, -5,
        0, 0, 0, 0, -3, -3, -5, -5
    ]
    
    # Alternate bass pattern for contrast
    bass_pattern2 = [
        0, 0, 4, 4, -5, -5, 0, 0,
        0, 0, 4, 4, -5, -5, -3, -3
    ]
    
    # Rhythm pattern for accents
    rhythm_pattern = [
        2, 0, 1, 0, 2, 0, 1, 0,
        2, 0, 1, 0, 2, 0, 1, 1
    ]
    
    # Prominent hi-hat pattern 
    hihat_pattern = [
        1.0, 0.6, 0.8, 0.6, 1.0, 0.6, 0.8, 0.6,
        1.0, 0.6, 0.8, 0.6, 1.0, 0.6, 0.8, 0.6
    ]
    
    # Chord progressions
    chord_progressions = [
        [0, 4, 7],       # Major
        [0, 3, 7],       # Minor
        [-5, -1, 2, 7],  # Sus4 type
        [0, 4, 7, 11]    # Major 7
    ]
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position in the track"""
        return int(start + (pos * (end - start)))
    
    # Section definitions for arrangement
    sections = {
        "intro": (0.0, 0.15),
        "verse1": (0.15, 0.3),
        "build1": (0.3, 0.45),
        "chorus1": (0.45, 0.6),
        "verse2": (0.6, 0.7),
        "build2": (0.7, 0.8),
        "chorus2": (0.8, 0.95),
        "outro": (0.95, 1.0)
    }
    
    def get_section(pos):
        """Determine which section the current position is in"""
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "outro"  # Default if none matched
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars  # Track progress
        section = get_section(position)
        
        # Add string/pad swells in strategic sections
        if section in ["intro", "build1", "build2", "chorus1", "chorus2", "outro"] and bar % 4 == 0:
            chord_index = (bar // 4) % len(chord_progressions)
            chord = chord_progressions[chord_index]
            
            # Build chord voicing
            chord_vol = get_vol(position, 50, 80)
            for note in chord:
                # Slight timing offsets for more organic feel
                offset = random.uniform(0, 0.1)
                note_length = 4.0 if section in ["intro", "outro"] else 2.0
                midi.addNote(2, 2, root_note + note + 12, time + offset, note_length, chord_vol)
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # PERSISTENT HI-HAT THROUGHOUT - as requested
            hat_vol = int(hihat_pattern[step] * get_vol(position, 70, 100))
            midi.addNote(3, 9, 42, beat_time, 0.2, hat_vol)
            
            # Open hi-hat accents for dynamic feel
            if step % 4 == 2 and section not in ["intro", "outro"]:
                open_hat_vol = get_vol(position, 60, 90)
                midi.addNote(3, 9, 46, beat_time, 0.15, open_hat_vol)
            
            # Kick drum patterns vary by section
            if section in ["intro"]:
                if step % 8 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.2, 80)
            elif section in ["verse1", "verse2"]:
                if step % 4 == 0 or (step % 8 == 6 and random.random() > 0.5):
                    kick_vol = get_vol(position, 90, 110)
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            else:  # Builds and choruses - stronger kick
                if step % 2 == 0:
                    kick_vol = get_vol(position, 100, 120)
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Snare/rim
            if step in [4, 12]:
                if section not in ["intro"]:
                    snare_vol = get_vol(position, 80, 110)
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)
            
            # Bass - patterns vary by section
            if section in ["intro"]:
                if step % 4 == 0:
                    bass_vol = 70
                    midi.addNote(1, 1, root_note + bass_pattern[step] - 12, beat_time, 0.5, bass_vol)
            elif section in ["verse1", "verse2"]:
                bass_vol = get_vol(position, 80, 100)
                midi.addNote(1, 1, root_note + bass_pattern[step] - 12, beat_time, 0.25, bass_vol)
            elif section in ["build1", "build2"]:
                if step % 2 == 0:  # Eighth notes for builds
                    bass_vol = get_vol(position, 90, 110)
                    midi.addNote(1, 1, root_note + bass_pattern[step] - 12, beat_time, 0.25, bass_vol)
            else:  # Choruses and outro - alternative pattern
                bass_vol = get_vol(position, 100, 115)
                midi.addNote(1, 1, root_note + bass_pattern2[step] - 12, beat_time, 0.25, bass_vol)
            
            # Main melodic elements - electric piano
            if section in ["intro"]:
                if step % 8 == 0 and melody_pattern[step] != -999:
                    midi.addNote(0, 0, root_note + melody_pattern[step], beat_time, 0.5, 70)
            elif section in ["verse1", "verse2"]:
                if melody_pattern[step] != -999:
                    melody_vol = get_vol(position, 75, 90)
                    midi.addNote(0, 0, root_note + melody_pattern[step], beat_time, 0.25, melody_vol)
            elif section in ["build1", "build2"]:
                if rhythm_pattern[step] > 0 and melody_pattern[step] != -999:
                    melody_vol = get_vol(position, 85, 105)
                    midi.addNote(0, 0, root_note + melody_pattern[step], beat_time, 0.2, melody_vol)
                    # Add occasional octave doubling for intensity
                    if rhythm_pattern[step] == 2:
                        midi.addNote(0, 0, root_note + melody_pattern[step] + 12, beat_time, 0.2, melody_vol - 20)
            else:  # Choruses and outro - more intense pattern
                if melody_pattern2[step] != -999:
                    melody_vol = get_vol(position, 95, 115)
                    midi.addNote(0, 0, root_note + melody_pattern2[step], beat_time, 0.2, melody_vol)
                    # Add octave doubling for intensity in chorus
                    if step % 4 == 0:
                        midi.addNote(0, 0, root_note + melody_pattern2[step] + 12, beat_time, 0.2, melody_vol - 15)
            
            # Add percussion fills in build and chorus sections
            if section in ["build1", "build2", "chorus1", "chorus2"]:
                if step % 4 == 3 and random.random() > 0.7:
                    midi.addNote(3, 9, random.choice([47, 49, 54]), beat_time, 0.1, 80)
    
    # Create output directory if it doesn't exist
    os.makedirs("output/arcade", exist_ok=True)
    
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")

def generate_tracks(num_tracks: int = 3):
    # Available root notes for different key variations
    root_note_options = [48, 50, 52, 53, 55, 57]  # C3, D3, E3, F3, G3, A3
    
    note_names = {
        48: 'C3', 50: 'D3', 52: 'E3', 53: 'F3', 55: 'G3', 57: 'A3'
    }
    
    for i in range(num_tracks):
        root = random.choice(root_note_options)
        key_name = note_names[root]
        now = datetime.now()
        filename = f"output/arcade/HEADLIGHTS_DIAMONDS_{i+1:03d}_BPM135_{key_name}_{now.month:02d}{now.day:02d}.mid"
        create_arcade_fire_style(filename, length_minutes=5.0, root_note=root)
        print(f"Created Arcade Fire style track {i+1} in {key_name}")

if __name__ == "__main__":
    generate_tracks(3)