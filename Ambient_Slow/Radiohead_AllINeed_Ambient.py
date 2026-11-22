from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_all_i_need_recreation(output_file: str, bpm: int = 30, length_minutes: float = 4.0, root_note: int = 52):
    """
    Create a MIDI recreation of "All I Need" by Radiohead.
    
    Features:
    - Haunting piano chords
    - Deep bass line
    - Atmospheric elements
    - Drone percussion track
    - Building intensity toward the climax
    
    Root note 52 = E3 (changed to E major key)
    BPM set to 30 (extremely slow tempo)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 0)     # Track 0: Piano (Device ch 1)
    midi.addProgramChange(1, 1, 0, 8)     # Track 1: Bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 4)     # Track 2: Rhodes Electric Piano (Device ch 3)
    # Track 3: Drums (Device ch 10) - now used for drone
    
    # Calculate total bars for track length
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # All I Need chord progression (converted to E major)
    chord_progression = [
        [0, 4, 7],      # E major (E, G#, B)
        [0, 4, 7],      # E major (E, G#, B)
        [-2, 2, 5],     # D major (D, F#, A)
        [-4, 0, 3]      # C major (C, E, G)
    ]
    
    # Extended chord progression for more atmospheric sections
    ext_chord_progression = [
        [0, 4, 7, 11],      # Emaj7 (E, G#, B, D#)
        [0, 4, 7, 11],      # Emaj7 (E, G#, B, D#)
        [-2, 2, 5, 9],      # Dmaj7 (D, F#, A, C#)
        [-4, 0, 3, 7]       # Cmaj7 (C, E, G, B)
    ]
    
    # Bass line pattern - inspired by original but in major key
    bass_pattern = [
        0, 0, 0, 0, 4, 4, 4, 4,
        0, 0, 0, 0, 4, 4, 7, 9
    ]
    
    # Alternative bass pattern for variation
    alt_bass_pattern = [
        0, 0, 0, 0, -2, -2, -2, -2,
        -4, -4, -4, -4, 0, 0, 0, 0
    ]
    
    # Piano pattern - characteristic sparse pattern
    piano_pattern = [
        1, 0, 0, 0, 1, 0, 0, 0,
        1, 0, 0, 0, 1, 0, 0, 0
    ]
    
    # More active piano pattern for climax
    active_piano_pattern = [
        1, 0, 1, 0, 1, 0, 1, 0,
        1, 0, 1, 0, 1, 0, 1, 0
    ]
    
    # Track structure - based on the original song
    sections = {
        "intro": (0.0, 0.10),        # Minimal intro
        "verse1": (0.10, 0.30),      # First verse
        "chorus1": (0.30, 0.45),     # First chorus
        "verse2": (0.45, 0.65),      # Second verse
        "chorus2": (0.65, 0.80),     # Second chorus
        "buildup": (0.80, 0.90),     # Building to climax
        "climax": (0.90, 0.97),      # Intense piano climax
        "outro": (0.97, 1.0)         # Brief fade out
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
        
        # Get current chord based on progression and section
        chord_index = bar % len(chord_progression)
        current_chord = chord_progression[chord_index]
        
        # Use extended chords for more atmospheric sections
        if section in ["chorus1", "chorus2", "buildup", "climax"]:
            current_chord = ext_chord_progression[chord_index]
        
        # PIANO/RHODES - Track 0 and Track 2
        for step in range(16):
            # Choose pattern based on section
            if section in ["climax", "buildup"]:
                current_pattern = active_piano_pattern
            else:
                current_pattern = piano_pattern
                
            if current_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                # Different intensities for different sections
                if section == "intro":
                    # Gentle intro piano
                    piano_vol = get_vol(position, 60, 75)
                    # No rhodes in intro
                    rhodes_vol = 0
                elif section in ["verse1", "verse2"]:
                    # Characteristic sparse piano
                    piano_vol = get_vol(position, 70, 85)
                    rhodes_vol = get_vol(position, 50, 65)
                elif section in ["chorus1", "chorus2"]:
                    # Fuller sound in chorus
                    piano_vol = get_vol(position, 75, 90)
                    rhodes_vol = get_vol(position, 60, 75)
                elif section == "buildup":
                    # Building intensity
                    section_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    piano_vol = get_vol(section_progress, 75, 95)
                    rhodes_vol = get_vol(section_progress, 65, 85)
                elif section == "climax":
                    # Strong, intense piano
                    piano_vol = get_vol(position, 95, 110)
                    rhodes_vol = get_vol(position, 85, 100)
                else:  # outro
                    # Fading out
                    fade_factor = 1.0 - ((position - 0.97) / 0.03)
                    piano_vol = safe_vol(int(get_vol(position, 70, 85) * fade_factor))
                    rhodes_vol = safe_vol(int(get_vol(position, 60, 75) * fade_factor))
                
                # Add piano chord
                for note_idx, note in enumerate(current_chord):
                    # Main piano
                    piano_note = root_note + note
                    if 0 <= piano_note <= 127:
                        note_vol = safe_vol(piano_vol - (note_idx * 5))
                        note_length = 0.4 if section != "climax" else 0.3  # Shorter, more urgent in climax
                        midi.addNote(0, 0, piano_note, beat_time, note_length, note_vol)
                    
                    # Rhodes - offset timing slightly for texture
                    if rhodes_vol > 0:
                        rhodes_note = root_note + note + 12  # Up an octave
                        if 0 <= rhodes_note <= 127:
                            note_vol = safe_vol(rhodes_vol - (note_idx * 5))
                            timing_offset = random.uniform(-0.01, 0.01)  # Slight humanization
                            note_length = 0.5  # Longer sustain for rhodes
                            midi.addNote(2, 2, rhodes_note, beat_time + timing_offset, note_length, note_vol)
        
        # Process each 8th note in the bar for bass
        for step in range(8):
            beat_time = time + step * 0.5
            
            # BASS - Track 1
            if section == "intro":
                # Minimal bass in intro
                if step % 2 == 0:  # Quarter notes
                    bass_vol = get_vol(position, 70, 85)
                    bass_note = root_note + current_chord[0] - 12  # Root note, down an octave
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.45, bass_vol)
            
            elif section in ["verse1", "verse2", "chorus1", "chorus2"]:
                # Main bass pattern
                bass_vol = get_vol(position, 80, 95)
                
                # Choose pattern based on section
                if section in ["verse1", "verse2"]:
                    bass_idx = step % len(bass_pattern) // 2
                    bass_offset = bass_pattern[bass_idx * 2]
                else:  # choruses - use alternative pattern
                    bass_idx = step % len(alt_bass_pattern) // 2
                    bass_offset = alt_bass_pattern[bass_idx * 2]
                
                # Calculate actual note
                bass_note = root_note + bass_offset - 12
                if 0 <= bass_note <= 127:
                    note_length = 0.45  # Slightly detached
                    midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            elif section == "buildup":
                # Gradually intensifying bass
                section_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                bass_vol = get_vol(section_progress, 85, 105)
                
                # Increasing note density as we build
                if section_progress < 0.5:
                    # Sparse at first
                    if step % 2 == 0:
                        bass_note = root_note + current_chord[0] - 12
                        if 0 <= bass_note <= 127:
                            midi.addNote(1, 1, bass_note, beat_time, 0.45, bass_vol)
                else:
                    # More notes as we build
                    bass_idx = step % len(bass_pattern) // 2
                    bass_offset = bass_pattern[bass_idx * 2]
                    bass_note = root_note + bass_offset - 12
                    if 0 <= bass_note <= 127:
                        note_length = 0.4
                        midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            elif section == "climax":
                # Strong bass in climax
                bass_vol = get_vol(position, 100, 115)
                bass_idx = step % 4
                bass_offset = [0, 0, -2, -4][bass_idx]  # Simplified pattern for climax
                bass_note = root_note + bass_offset - 12
                if 0 <= bass_note <= 127:
                    note_length = 0.45
                    midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            elif section == "outro":
                # Fading bass
                if step % 2 == 0:
                    fade_factor = 1.0 - ((position - 0.97) / 0.03)
                    bass_vol = safe_vol(int(get_vol(position, 80, 95) * fade_factor))
                    bass_note = root_note + current_chord[0] - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.45, bass_vol)
        
        # DRONE PERCUSSION - Track 3
        # Add drone notes at the start of each bar
        # Drone starts from the very beginning
            # Different drone sounds for different sections
            drone_vol = 0  # Default to no drone
            drone_note = 40  # Choose a low E drone note (adjusted for key change)
            drone_length = 4.0  # Full bar length for drone
            
            if section == "intro":
                # Start with a more present drone from the beginning
                drone_vol = get_vol(position, 50, 65)
            elif section in ["verse1", "verse2"]:
                # Constant drone in verses
                drone_vol = get_vol(position, 50, 65)
            elif section in ["chorus1", "chorus2"]:
                # Stronger drone in chorus
                drone_vol = get_vol(position, 60, 75)
            elif section == "buildup":
                # Intensifying drone
                section_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                drone_vol = get_vol(section_progress, 65, 85)
                # Add oscillating effect by using two drone notes
                if bar % 2 == 1:
                    drone_note = 47  # Use a higher note for alternating bars (B1)
            elif section == "climax":
                # Intense drone in climax
                drone_vol = get_vol(position, 75, 95)
                # Add layered drones for richer texture
                midi.addNote(3, 9, 40, time, drone_length, drone_vol - 10)  # Lower layer (E1)
                drone_note = 64  # Higher drone layer (E4)
            elif section == "outro":
                # Fading drone
                fade_factor = 1.0 - ((position - 0.97) / 0.03)
                drone_vol = safe_vol(int(get_vol(position, 60, 75) * fade_factor))
            
            # Add the main drone note if volume is set
            if drone_vol > 0:
                midi.addNote(3, 9, drone_note, time, drone_length, drone_vol)
                
                # Add occasional harmonic overtones to the drone for texture
                if bar % 4 == 0 or section in ["chorus1", "chorus2", "climax"]:
                    overtone_vol = safe_vol(drone_vol - 20)
                    overtone_note = drone_note + 7  # Perfect 5th overtone (B)
                    if 0 <= overtone_note <= 127:
                        midi.addNote(3, 9, overtone_note, time, drone_length, overtone_vol)
    
    # Create output directory
    os.makedirs("output/recreations", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_all_i_need_recreation(bpm=30, length_minutes=4.0):
    """Generate a MIDI recreation of 'All I Need' by Radiohead"""
    
    try:
        # Changed to E major
        root_note = 52  # E3
        key_name = 'E'
        
        now = datetime.now()
        filename = f"output/recreations/ALL_I_NEED_RECREATION_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_all_i_need_recreation(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created All I Need recreation in {key_name} at {bpm} BPM")
            return filename
        else:
            print("Failed to create recreation.")
            return None
    
    except Exception as e:
        print(f"Error in generate_recreation: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting All I Need recreation generation...")
    # Changed to extremely slow tempo of 30 BPM
    selected_bpm = 30
    filename = generate_all_i_need_recreation(bpm=selected_bpm, length_minutes=4.0)
    if filename:
        print(f"Recreation created successfully: {filename}")
    else:
        print("Failed to create recreation.")