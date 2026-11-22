from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_all_to_all_ambient(output_file: str, bpm: int = 30, length_minutes: float = 4.0, root_note: int = 55):
    """
    Create an ambient version of "All to All" by Broken Social Scene.
    
    Parameters:
    output_file (str): Path for the output MIDI file
    bpm (int): Tempo in beats per minute (30 for extreme ambient slowness)
    length_minutes (float): Length of the track in minutes
    root_note (int): Root note (55 = G3, changed to G major)
    """
    # Create a MIDI file with 4 tracks and explicit format 1
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 4)     # Track 0: Electric Piano (pads/leads)
    midi.addProgramChange(1, 1, 0, 19)    # Track 1: Church Organ (for bass/low-end)
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Acoustic Piano (for melody/arp patterns)
    # Track 3: Drums (Device ch 10) - now used for drone
    
    # Calculate total bars for track length
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # All to All chord progression (transposed to G major)
    chord_progression = [
        [0, 4, 7],      # G major (G, B, D)
        [-2, 2, 5],     # F major (F, A, C) 
        [-4, 0, 4],     # E major (E, G#, B)
        [-5, -1, 2]     # D major (D, F#, A)
    ]
    
    # Extended chord progression with added color tones
    ext_chord_progression = [
        [0, 4, 7, 11],      # Gmaj7 (G, B, D, F#)
        [-2, 2, 5, 9],      # Fmaj7 (F, A, C, E)
        [-4, 0, 4, 7],      # Emaj7 (E, G#, B, D#)
        [-5, -1, 2, 7]      # Dmaj7 (D, F#, A, C#)
    ]
    
    # Main arpeggio pattern (adapted for major key)
    arp_pattern = [
        0, 7, 4, 7, 0, 7, 4, 11,
        0, 7, 4, 7, 0, 7, 4, 0
    ]
    
    # Secondary pattern for development sections
    secondary_pattern = [
        7, 11, 12, 11, 7, 4, 0, -5,
        7, 4, 0, -2, 0, 4, 7, 11
    ]
    
    # Track structure 
    sections = {
        "intro": (0.0, 0.15),        # Atmospheric intro
        "build": (0.15, 0.25),       # Building elements
        "verse1": (0.25, 0.40),      # First verse
        "chorus1": (0.40, 0.55),     # First chorus
        "verse2": (0.55, 0.70),      # Second verse
        "chorus2": (0.70, 0.85),     # Second chorus
        "outro": (0.85, 1.0)         # Gradual fade out
    }
    
    def get_section(pos):
        """Determine which section the current position is in"""
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "outro"
    
    def safe_vol(vol):
        """Ensure volume is within valid MIDI range (0-127)"""
        return max(0, min(127, int(vol)))
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position in the track"""
        return safe_vol(int(start + (pos * (end - start))))
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_section(position)
        
        # Log progress every 20 bars
        if bar % 20 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Get current chord based on progression
        chord_index = bar % len(chord_progression)
        current_chord = chord_progression[chord_index]
        
        # Use extended chords for certain sections
        if section in ["chorus1", "chorus2"]:
            current_chord = ext_chord_progression[chord_index]
        
        # Add atmospheric pads - defining element of the song
        # For ambient feel, make these much longer
        if bar % 8 == 0:  # Add pad chords every 8 bars for sustained effect
            beat_time = time
            
            # Different pad styles per section
            if section == "intro":
                # Ethereal intro
                pad_vol = get_vol(position, 65, 80)
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 3))
                        # Very long sustain for atmosphere
                        midi.addNote(0, 0, pad_note, beat_time, 15.9, note_vol)
            
            elif section in ["verse1", "verse2"]:
                # Full pads in verses
                pad_vol = get_vol(position, 70, 85)
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 4))
                        midi.addNote(0, 0, pad_note, beat_time, 15.9, note_vol)
            
            elif section in ["chorus1", "chorus2"]:
                # Fuller pads in chorus
                pad_vol = get_vol(position, 75, 90)
                for note_idx, note in enumerate(current_chord):
                    # Spread voicings
                    pad_note = root_note + note + (note_idx % 2) * 12
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 3))
                        midi.addNote(0, 0, pad_note, beat_time, 15.9, note_vol)
            
            elif section in ["build", "outro"]:
                # Simpler pads in transitions
                pad_vol = get_vol(position, 65, 80)
                for note_idx, note in enumerate(current_chord[:3]):  # Just triads
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 4))
                        midi.addNote(0, 0, pad_note, beat_time, 15.9, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # ARPEGGIO PATTERNS - much more sparse for ambient feel
            if section in ["verse1", "verse2", "chorus1", "chorus2"]:
                if step % 8 == 0:  # Much slower for ambient feel - half notes
                    arp_idx = (bar % 2 * 2 + step // 8) % len(arp_pattern)
                    
                    # Different patterns by section
                    if section in ["verse1", "verse2"]:
                        arp_note = root_note + arp_pattern[arp_idx]
                        arp_vol = get_vol(position, 75, 90)
                    else:  # chorus
                        arp_note = root_note + secondary_pattern[arp_idx]
                        arp_vol = get_vol(position, 80, 95)
                    
                    if 0 <= arp_note <= 127:
                        # Much longer notes for ambient feel
                        note_length = 1.9
                        midi.addNote(2, 2, arp_note, beat_time, note_length, arp_vol)
            
            # Simpler patterns in other sections
            elif section == "build":
                if step == 0:  # Just once per bar
                    build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    arp_idx = bar % 4
                    
                    arp_note = root_note + arp_pattern[arp_idx * 4]
                    arp_vol = get_vol(build_progress, 70, 85)
                    
                    if 0 <= arp_note <= 127:
                        # Long sustained notes
                        note_length = 3.9
                        midi.addNote(2, 2, arp_note, beat_time, note_length, arp_vol)
            
            # BASS - much slower for ambient feel
            if step == 0:  # Just on downbeats
                if section != "intro" or (position - sections[section][0]) / (sections[section][1] - sections[section][0]) > 0.3:
                    bass_vol = get_vol(position, 85, 100)
                    bass_note = root_note + current_chord[0] - 24  # 2 octaves down
                    
                    if 0 <= bass_note <= 127:
                        # Skip in early intro, late outro
                        if section == "intro" and (position - sections[section][0]) / (sections[section][1] - sections[section][0]) < 0.3:
                            continue
                        elif section == "outro" and (position - sections[section][0]) / (sections[section][1] - sections[section][0]) > 0.7:
                            if random.random() > 0.5:  # Increasingly sparse
                                continue
                            bass_vol = safe_vol(int(bass_vol * 0.7))  # Quieter
                        
                        # Long sustained notes for ambient feel
                        note_length = 3.9
                        midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
        
        # DRONE PERCUSSION - Track 3
        # Add drone notes with chord-based voicings
        # Only add new drone at the start of drone segments
        # We'll use 8-bar drone segments for continuity
        if bar % 8 == 0:  # Start a new drone every 8 bars
            # Different drone sounds for different sections
            drone_vol = 0  # Default to no drone
            drone_chord = []  # List to hold multiple drone notes (chord)
            drone_length = 32.0  # 8 bars duration for sustained drone
            
            if section == "intro":
                # Start with a present drone from the beginning
                drone_vol = get_vol(position, 50, 65)
                # Use root and fifth (G-D dyad)
                drone_chord = [43, 50]  # G2, D3
            
            elif section in ["verse1", "verse2"]:
                # Full chord for verses
                drone_vol = get_vol(position, 60, 75)
                # Use the current chord tones spread across octaves
                if chord_index == 0:  # G major
                    drone_chord = [43, 50, 55, 62]  # G2, D3, G3, D4
                elif chord_index == 1:  # F major
                    drone_chord = [41, 48, 53, 60]  # F2, C3, F3, C4
                elif chord_index == 2:  # E major
                    drone_chord = [40, 47, 52, 59]  # E2, B2, E3, B3
                else:  # D major
                    drone_chord = [38, 45, 50, 57]  # D2, A2, D3, A3
            
            elif section in ["chorus1", "chorus2"]:
                # Richer chord structure for chorus
                drone_vol = get_vol(position, 65, 80)
                # Use extended chord tones
                if chord_index == 0:  # Gmaj7
                    drone_chord = [43, 47, 50, 55, 62]  # G2, B2, D3, G3, D4
                elif chord_index == 1:  # Fmaj7
                    drone_chord = [41, 45, 48, 53, 60]  # F2, A2, C3, F3, C4 
                elif chord_index == 2:  # Emaj7
                    drone_chord = [40, 44, 47, 52, 59]  # E2, G#2, B2, E3, B3
                else:  # Dmaj7
                    drone_chord = [38, 42, 45, 50, 57]  # D2, F#2, A2, D3, A3
            
            elif section == "build":
                # Building tension in drone
                section_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                drone_vol = get_vol(section_progress, 55, 75)
                # Gradually add notes as we build
                if section_progress < 0.5:
                    # Use root and fifth only
                    if chord_index == 0:  # G
                        drone_chord = [43, 50]  # G2, D3
                    elif chord_index == 1:  # F
                        drone_chord = [41, 48]  # F2, C3
                    elif chord_index == 2:  # E
                        drone_chord = [40, 47]  # E2, B2
                    else:  # D
                        drone_chord = [38, 45]  # D2, A2
                else:
                    # Add third for full triad
                    if chord_index == 0:  # G
                        drone_chord = [43, 47, 50]  # G2, B2, D3
                    elif chord_index == 1:  # F
                        drone_chord = [41, 45, 48]  # F2, A2, C3
                    elif chord_index == 2:  # E
                        drone_chord = [40, 44, 47]  # E2, G#2, B2
                    else:  # D
                        drone_chord = [38, 42, 45]  # D2, F#2, A2
            
            elif section == "outro":
                # Fading drone
                fade_factor = 1.0 - ((position - 0.85) / 0.15)
                drone_vol = safe_vol(int(get_vol(position, 60, 75) * fade_factor))
                # Simplify to perfect fifth
                if chord_index == 0:  # G
                    drone_chord = [43, 50]  # G2, D3
                elif chord_index == 1:  # F
                    drone_chord = [41, 48]  # F2, C3
                elif chord_index == 2:  # E
                    drone_chord = [40, 47]  # E2, B2
                else:  # D
                    drone_chord = [38, 45]  # D2, A2
            
            # Add all the drone chord notes if volume is set
            if drone_vol > 0:
                # Add each note of the chord with slight volume variations
                for i, note in enumerate(drone_chord):
                    note_vol = safe_vol(drone_vol - (i * 4))  # Decrease volume slightly for upper notes
                    midi.addNote(3, 9, note, time, drone_length, note_vol)
                
                # Occasionally add a dissonant note or additional overtone for texture
                if section in ["chorus2"] and bar % 16 == 8:
                    # Add a note from another key for harmonic interest
                    if chord_index == 0:  # In G major context
                        tension_note = 44  # Add an Ab/G# for color
                    elif chord_index == 1:  # In F major context
                        tension_note = 42  # Add an F#/Gb for color
                    else:
                        tension_note = drone_chord[0] + 1  # Semitone above root
                    
                    midi.addNote(3, 9, tension_note, time, drone_length, drone_vol - 25)
    
    # Create output directory
    os.makedirs("output/remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_all_to_all_ambient(bpm=30, length_minutes=4.0):
    """Generate an ambient version of 'All to All' by Broken Social Scene"""
    
    try:
        # Changed to G major
        root_note = 55  # G3
        key_name = 'G'
        
        now = datetime.now()
        filename = f"output/remixes/ALL_TO_ALL_AMBIENT_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_all_to_all_ambient(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created ambient version of All to All in {key_name} at {bpm} BPM")
            return filename
        else:
            print("Failed to create track.")
            return None
    
    except Exception as e:
        print(f"Error in generation: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting All to All ambient version generation...")
    selected_bpm = 30  # Extremely slow for ambient feel
    filename = generate_all_to_all_ambient(bpm=selected_bpm, length_minutes=4.0)
    if filename:
        print(f"Track created successfully: {filename}")
    else:
        print("Failed to create track.")