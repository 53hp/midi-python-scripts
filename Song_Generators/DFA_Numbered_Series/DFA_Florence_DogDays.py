from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_florence_dog_days_style(output_file: str, length_minutes: float = 5.0, root_note: int = 53):
    """
    Create a MIDI file inspired by Florence and the Machine's "Dog Days Are Over"
    with building intensity, harp-like arpeggios, and a distinctive rhythm section.
    """
    midi = MIDIFile(4)  # Create a MIDI file with 4 tracks
    tempo = 150  # Upbeat and energetic tempo
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 46)    # Track 0: Harp/Plucked strings (Device ch 1)
    midi.addProgramChange(1, 1, 0, 33)    # Track 1: Bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 48)    # Track 2: Strings/Pads (Device ch 3)
    # Track 3: Drums (Device ch 10)
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # Harp-like arpeggiated pattern
    harp_pattern = [
        0, 4, 7, 12, 7, 4, 0, 4,
        0, 4, 7, 12, 7, 4, 0, 4
    ]
    
    # Alternative pattern for chorus
    harp_pattern2 = [
        0, 7, 12, 16, 12, 7, 4, 7,
        0, 7, 12, 16, 12, 7, 4, 0
    ]
    
    # Bass pattern - bouncy and driving
    bass_pattern = [
        0, -999, 0, -999, 4, -999, 0, -999,
        -5, -999, -5, -999, 0, -999, 0, -999
    ]
    
    # Chorus bass - more driving
    bass_pattern2 = [
        0, 0, 0, 0, 4, 4, 0, 0,
        -5, -5, -5, -5, 0, 0, 0, 0
    ]
    
    # Distinctive hand-clap/percussion rhythm pattern
    clap_pattern = [
        0, 0, 1, 0, 0, 0, 1, 0,
        0, 0, 1, 0, 0, 0, 1, 0
    ]
    
    # Prominent hi-hat pattern
    hihat_pattern = [
        1.0, 0.6, 0.8, 0.6, 1.0, 0.6, 0.8, 0.6,
        1.0, 0.6, 0.8, 0.6, 1.0, 0.6, 0.8, 0.6
    ]
    
    # Chord progressions
    chord_progressions = [
        [0, 4, 7],       # F major
        [-5, -1, 2],     # C major
        [-8, -5, -1],    # Bb major
        [-3, 0, 4]       # D minor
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
        
        # String pads for texture in specific sections
        if section in ["build1", "build2", "chorus1", "chorus2"] and bar % 2 == 0:
            chord_index = (bar // 2) % len(chord_progressions)
            chord = chord_progressions[chord_index]
            
            # Build chord voicing with variable volume based on section
            if section.startswith("build"):
                chord_vol = get_vol(position, 60, 80)
            else:  # chorus
                chord_vol = get_vol(position, 70, 90)
                
            for note in chord:
                offset = random.uniform(0, 0.1)  # Slight timing offsets for more organic feel
                note_length = 2.0
                midi.addNote(2, 2, root_note + note + 12, time + offset, note_length, chord_vol)
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # PERSISTENT HI-HAT THROUGHOUT - as requested
            if position > 0.15:  # Start after the initial intro
                hat_vol = int(hihat_pattern[step] * get_vol(position - 0.15, 70, 100))
                midi.addNote(3, 9, 42, beat_time, 0.2, hat_vol)
            
            # Kick drum patterns vary by section
            if section == "intro":
                if step % 8 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.2, 80)
            elif section in ["verse1", "verse2"]:
                if step % 4 == 0:
                    kick_vol = get_vol(position, 90, 110)
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            elif section in ["build1", "build2"]:
                if step % 2 == 0:
                    kick_vol = get_vol(position, 95, 115)
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            else:  # Choruses and outro - strongest kick
                kick_vol = get_vol(position, 100, 120)
                if step % 2 == 0:
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Distinctive hand-clap/snare pattern - a key element of the song
            if clap_pattern[step] == 1 and position > 0.15:
                clap_vol = get_vol(position, 85, 110)
                midi.addNote(3, 9, 39, beat_time, 0.2, clap_vol)  # Hand clap
                # Add snare with the clap for choruses
                if section in ["chorus1", "chorus2"]:
                    midi.addNote(3, 9, 38, beat_time, 0.2, clap_vol - 10)  # Snare
            
            # Main snare on beats 2 and 4 (reinforcing the claps)
            if step in [4, 12] and section not in ["intro"] and position > 0.3:
                snare_vol = get_vol(position, 80, 105)
                midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)
            
            # Bass - patterns vary by section
            if section == "intro":
                if step % 8 == 0:
                    midi.addNote(1, 1, root_note + bass_pattern[0] - 12, beat_time, 0.5, 75)
            elif section in ["verse1", "verse2"]:
                if bass_pattern[step] != -999:
                    bass_vol = get_vol(position, 80, 100)
                    midi.addNote(1, 1, root_note + bass_pattern[step] - 12, beat_time, 0.25, bass_vol)
            else:  # Build, chorus, outro - more driving bass
                if section in ["build1", "build2"]:
                    # Transition from sparse to driving pattern
                    if bar % 2 == 0:
                        if bass_pattern[step] != -999:
                            bass_vol = get_vol(position, 85, 105)
                            midi.addNote(1, 1, root_note + bass_pattern[step] - 12, beat_time, 0.25, bass_vol)
                    else:
                        bass_vol = get_vol(position, 90, 110)
                        midi.addNote(1, 1, root_note + bass_pattern2[step] - 12, beat_time, 0.25, bass_vol)
                else:  # Chorus and outro
                    bass_vol = get_vol(position, 95, 115)
                    midi.addNote(1, 1, root_note + bass_pattern2[step] - 12, beat_time, 0.25, bass_vol)
            
            # Harp/plucked string arpeggios - the distinctive sound of the song
            if section == "intro":
                if step % 2 == 0:
                    harp_index = step // 2 % 8
                    midi.addNote(0, 0, root_note + harp_pattern[harp_index], beat_time, 0.4, 75)
            elif section in ["verse1", "verse2"]:
                harp_vol = get_vol(position, 80, 95)
                midi.addNote(0, 0, root_note + harp_pattern[step], beat_time, 0.2, harp_vol)
            elif section in ["build1", "build2"]:
                harp_vol = get_vol(position, 85, 105)
                midi.addNote(0, 0, root_note + harp_pattern[step], beat_time, 0.2, harp_vol)
                # Add occasional octave doubling for intensity
                if step % 4 == 0:
                    midi.addNote(0, 0, root_note + harp_pattern[step] - 12, beat_time, 0.2, harp_vol - 15)
            else:  # Choruses - more intense pattern
                harp_vol = get_vol(position, 95, 115)
                midi.addNote(0, 0, root_note + harp_pattern2[step], beat_time, 0.2, harp_vol)
                # Add octave doubling for more thickness
                if step % 2 == 0:
                    midi.addNote(0, 0, root_note + harp_pattern2[step] - 12, beat_time, 0.2, harp_vol - 20)
            
            # Add percussion fills in build and chorus sections
            if section in ["build2", "chorus1", "chorus2"]:
                # Tambourine shakes for energy
                if step % 2 == 1 and random.random() > 0.5:
                    tamb_vol = get_vol(position, 60, 80)
                    midi.addNote(3, 9, 54, beat_time, 0.1, tamb_vol)
    
    # Create output directory if it doesn't exist
    os.makedirs("output/florence", exist_ok=True)
    
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")

def generate_tracks(num_tracks: int = 3):
    # Available root notes for different key variations
    # Original is approximately in F major
    root_note_options = [53, 55, 57, 48, 50]  # F3, G3, A3, C3, D3
    
    note_names = {
        48: 'C3', 50: 'D3', 53: 'F3', 55: 'G3', 57: 'A3'
    }
    
    for i in range(num_tracks):
        root = random.choice(root_note_options)
        key_name = note_names[root]
        now = datetime.now()
        filename = f"output/florence/DOG_DAYS_{i+1:03d}_BPM150_{key_name}_{now.month:02d}{now.day:02d}.mid"
        create_florence_dog_days_style(filename, length_minutes=5.0, root_note=root)
        print(f"Created Florence-inspired track {i+1} in {key_name}")

if __name__ == "__main__":
    generate_tracks(3)