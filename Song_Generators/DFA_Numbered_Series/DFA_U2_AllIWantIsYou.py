from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_u2_atmospheric_style(output_file: str, length_minutes: float = 6.0, root_note: int = 48):
    """
    Create a MIDI file inspired by U2's 'All I Want Is You' with slow,
    atmospheric arpeggios, emotional chord progressions, and a spacious feel.
    """
    midi = MIDIFile(4)  # Create a MIDI file with 4 tracks
    tempo = 75  # Slow, emotive tempo
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 25)    # Track 0: Clean guitar (Device ch 1)
    midi.addProgramChange(1, 1, 0, 33)    # Track 1: Fingered bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 49)    # Track 2: Strings (Device ch 3)
    # Track 3: Drums (Device ch 10)
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # Slow, gentle arpeggio patterns inspired by U2's clean guitar style
    arp_pattern = [
        0, 3, 7, 12, 7, 3, 0, 3,
        0, 3, 7, 12, 7, 3, 0, -999
    ]
    
    # Alternative pattern for different sections
    arp_pattern2 = [
        0, 7, 12, 7, 3, 7, 12, 7,
        0, 7, 3, 0, -5, 0, 3, -999
    ]
    
    # Simple, heartbeat-like bass pattern
    bass_pattern = [
        0, -999, -999, -999, 0, -999, -999, -999,
        -5, -999, -999, -999, -5, -999, -999, -999
    ]
    
    # Fuller bass pattern for choruses
    bass_pattern2 = [
        0, -999, 0, -999, -5, -999, -5, -999,
        -3, -999, -3, -999, 0, -999, 0, -999
    ]
    
    # Emotional chord progressions with suspended chords and major/minor shifts
    chord_progressions = [
        [0, 3, 7],        # Minor
        [0, 4, 7],        # Major
        [-5, -1, 2, 7],   # Suspended tension
        [-3, 0, 4, 7]     # First inversion major
    ]
    
    # Sparse drum pattern - mainly kick and rim for texture
    kick_pattern = [
        1, 0, 0, 0, 1, 0, 0, 0,
        1, 0, 0, 0, 1, 0, 0, 0
    ]
    
    rim_pattern = [
        0, 0, 1, 0, 0, 0, 1, 0,
        0, 0, 1, 0, 0, 0, 1, 0
    ]
    
    # High hat pattern mainly for choruses
    hihat_pattern = [
        0, 0, 1, 0, 0, 0, 1, 0,
        0, 0, 1, 0, 0, 0, 1, 0
    ]
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position in the track"""
        return int(start + (pos * (end - start)))
    
    # Section definitions for song structure
    sections = {
        "intro": (0.0, 0.12),        # Ambient intro with minimal elements
        "verse1": (0.12, 0.24),      # First verse - add arpeggios
        "prechorus1": (0.24, 0.30),  # Build to first chorus
        "chorus1": (0.30, 0.42),     # First chorus - fuller arrangement
        "verse2": (0.42, 0.54),      # Second verse - variation
        "prechorus2": (0.54, 0.60),  # Build to second chorus
        "chorus2": (0.60, 0.72),     # Second chorus - fuller
        "bridge": (0.72, 0.84),      # Bridge section - tension
        "chorus3": (0.84, 0.96),     # Final chorus - fullest
        "outro": (0.96, 1.0)         # Outro - ambient fade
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
        
        # String swells for atmosphere
        if bar % 2 == 0:  # Every other bar
            chord_index = (bar // 2) % len(chord_progressions)
            chord = chord_progressions[chord_index]
            
            # Volume varies by section
            if section in ["intro", "outro"]:
                chord_vol = get_vol(position, 50, 70)
            elif section in ["verse1", "verse2"]:
                chord_vol = get_vol(position, 45, 65)
            elif section in ["prechorus1", "prechorus2"]:
                chord_vol = get_vol(position, 55, 75)
            else:  # Chorus and bridge
                chord_vol = get_vol(position, 60, 80)
                
            # Add string swells with varied lengths
            for note in chord:
                # Slight timing and volume variations for organic feel
                offset = random.uniform(0, 0.1)
                note_vol = chord_vol + random.randint(-5, 5)
                # Longer notes for more atmosphere
                note_length = 4.0 if section in ["intro", "outro"] else 2.0
                midi.addNote(2, 2, root_note + note + 12, time + offset, note_length, note_vol)
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # MINIMAL PERCUSSION - heartbeat-like, atmospheric
            
            # Kick drum - steady pulse
            if kick_pattern[step] == 1 and section not in ["intro", "outro"]:
                kick_vol = get_vol(position, 70, 90) if section.startswith("verse") else get_vol(position, 85, 105)
                midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Rim click - atmospheric texture
            if rim_pattern[step] == 1 and section not in ["intro"]:
                rim_vol = get_vol(position, 60, 80)
                midi.addNote(3, 9, 37, beat_time, 0.1, rim_vol)
            
            # Hi-hat - mainly in chorus and bridge sections
            if hihat_pattern[step] == 1 and (section.startswith("chorus") or section == "bridge"):
                hat_vol = get_vol(position, 60, 75)
                midi.addNote(3, 9, 42, beat_time, 0.2, hat_vol)
                
            # Occasional crash for transitions
            if step == 0 and (section.startswith("chorus") or section == "bridge") and bar % 8 == 0:
                midi.addNote(3, 9, 49, beat_time, 1.0, 80)
            
            # BASS - simple, emotional foundation
            if section == "intro":
                # Minimal bass in intro
                if bar > total_bars * 0.05 and step == 0 and bar % 2 == 0:
                    midi.addNote(1, 1, root_note - 12, beat_time, 1.0, 70)
            elif section == "outro":
                # Fading sparse bass in outro
                if step == 0 and bar % 2 == 0:
                    outro_vol = get_vol(1.0 - (position - 0.96) * 10, 30, 70)
                    midi.addNote(1, 1, root_note - 12, beat_time, 1.0, outro_vol)
            elif section.startswith("verse") or section.startswith("prechorus"):
                # Simple, pulsing bass in verses
                if bass_pattern[step] != -999:
                    bass_vol = get_vol(position, 75, 95)
                    midi.addNote(1, 1, root_note + bass_pattern[step] - 12, beat_time, 0.4, bass_vol)
            else:  # Chorus and bridge - fuller bass
                if bass_pattern2[step] != -999:
                    bass_vol = get_vol(position, 85, 105)
                    midi.addNote(1, 1, root_note + bass_pattern2[step] - 12, beat_time, 0.4, bass_vol)
            
            # ARPEGGIO GUITAR - the central element
            if section == "intro":
                # Sparse, simple arpeggios in intro
                if step % 4 == 0 and bar > total_bars * 0.03:
                    intro_note = arp_pattern[step // 4]
                    if intro_note != -999:
                        midi.addNote(0, 0, root_note + intro_note, beat_time, 0.8, 70)
            elif section == "outro":
                # Sparse, ambient arpeggios in outro
                if step % 4 == 0:
                    outro_note = arp_pattern[step // 4]
                    if outro_note != -999:
                        outro_vol = get_vol(1.0 - (position - 0.96) * 10, 30, 80)
                        midi.addNote(0, 0, root_note + outro_note, beat_time, 0.8, outro_vol)
            elif section.startswith("verse"):
                # Main arpeggio pattern in verses
                if arp_pattern[step] != -999:
                    arp_vol = get_vol(position, 75, 95)
                    # Longer, more sustained notes for atmosphere
                    note_length = 0.4 if step % 4 == 0 else 0.3
                    midi.addNote(0, 0, root_note + arp_pattern[step], beat_time, note_length, arp_vol)
            elif section.startswith("prechorus"):
                # More active arpeggios in prechorus building tension
                if step % 2 == 0 and arp_pattern[step] != -999:
                    arp_vol = get_vol(position, 80, 100)
                    midi.addNote(0, 0, root_note + arp_pattern[step], beat_time, 0.3, arp_vol)
                    # Add slightly delayed octave for texture
                    if step % 4 == 0:
                        midi.addNote(0, 0, root_note + arp_pattern[step] - 12, beat_time + 0.05, 0.25, arp_vol - 15)
            elif section == "bridge":
                # Altered, more modal arpeggios for bridge
                if arp_pattern2[step] != -999:
                    bridge_vol = get_vol(position, 85, 105)
                    midi.addNote(0, 0, root_note + arp_pattern2[step], beat_time, 0.3, bridge_vol)
            else:  # Chorus sections
                # Fullest arpeggio pattern in chorus
                if arp_pattern2[step] != -999:
                    chorus_vol = get_vol(position, 90, 110)
                    note_length = 0.4 if step % 4 == 0 else 0.3
                    midi.addNote(0, 0, root_note + arp_pattern2[step], beat_time, note_length, chorus_vol)
                    
                    # Add octave doubling for thicker texture in final chorus
                    if section == "chorus3" and step % 4 == 0:
                        midi.addNote(0, 0, root_note + arp_pattern2[step] + 12, beat_time, note_length, chorus_vol - 20)
            
            # Add occasional ambient percussion for texture
            if section not in ["intro", "outro"] and step % 8 == 7 and random.random() > 0.6:
                perc_vol = get_vol(position, 40, 60)
                # Use instruments like shaker or light cymbal
                midi.addNote(3, 9, random.choice([69, 70]), beat_time, 0.1, perc_vol)
    
    # Create output directory if it doesn't exist
    os.makedirs("output/u2_inspired", exist_ok=True)
    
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
        filename = f"output/u2_inspired/SLOW_ARPEGGIOS_{i+1:03d}_BPM75_{key_name}_{now.month:02d}{now.day:02d}.mid"
        create_u2_atmospheric_style(filename, length_minutes=6.0, root_note=root)
        print(f"Created U2-inspired track {i+1} in {key_name}")

if __name__ == "__main__":
    generate_tracks(3)