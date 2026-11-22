from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_all_i_need_recreation(output_file: str, bpm: int = 108, length_minutes: float = 4.0, root_note: int = 53):
    """
    Create a MIDI recreation of "All I Need" by Radiohead.
    
    Features:
    - Haunting piano chords
    - Deep bass line
    - Atmospheric elements
    - Subtle percussion
    - Building intensity toward the climax
    
    Root note 53 = F3 (approximation of original key)
    BPM set to 108 (increased from original tempo)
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
    # Track 3: Drums (Device ch 10)
    
    # Calculate total bars for track length
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # All I Need chord progression (approximated)
    chord_progression = [
        [0, 3, 7],      # F minor (F, Ab, C)
        [0, 3, 7],      # F minor (F, Ab, C)
        [-2, 2, 5],     # Eb major (Eb, G, Bb)
        [-4, 0, 3]      # Db major (Db, F, Ab)
    ]
    
    # Extended chord progression for more atmospheric sections
    ext_chord_progression = [
        [0, 3, 7, 10],      # Fm7 (F, Ab, C, Eb)
        [0, 3, 7, 10],      # Fm7 (F, Ab, C, Eb)
        [-2, 2, 5, 9],      # Ebmaj7 (Eb, G, Bb, D)
        [-4, 0, 3, 7]       # Dbmaj7 (Db, F, Ab, C)
    ]
    
    # Bass line pattern - inspired by original
    bass_pattern = [
        0, 0, 0, 0, 3, 3, 3, 3,
        0, 0, 0, 0, 3, 3, 5, 7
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
        
        # Process each 16th note for drums
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS - Track 3
            
            # Soft kick drum
            if step % 8 == 0:  # Sparse kick pattern
                kick_vol = 0  # Default to no kick
                
                if section in ["verse1", "verse2"]:
                    # Minimal kicks in verses
                    kick_vol = get_vol(position, 65, 80)
                elif section in ["chorus1", "chorus2"]:
                    # Slightly stronger in chorus
                    kick_vol = get_vol(position, 70, 85)
                elif section == "buildup":
                    # Building intensity
                    section_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    if section_progress > 0.5 or step == 0:  # More kicks in latter half
                        kick_vol = get_vol(section_progress, 75, 90)
                elif section == "climax":
                    # Strong in climax
                    kick_vol = get_vol(position, 90, 105)
                
                if kick_vol > 0:
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Snare/rim - characteristic subtle pattern
            if section not in ["intro", "outro"] and step in [4, 12]:
                snare_vol = 0  # Default to no snare
                
                if section in ["verse1", "verse2"]:
                    # Subtle in verses
                    snare_vol = get_vol(position, 60, 75)
                elif section in ["chorus1", "chorus2"]:
                    # More present in chorus
                    snare_vol = get_vol(position, 70, 85)
                elif section == "buildup":
                    # Building
                    section_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    snare_vol = get_vol(section_progress, 75, 90)
                elif section == "climax":
                    # Strong in climax
                    snare_vol = get_vol(position, 85, 100)
                
                if snare_vol > 0:
                    # Use rim shot for verses and choruses, snare for buildup and climax
                    if section in ["verse1", "verse2", "chorus1", "chorus2"]:
                        midi.addNote(3, 9, 37, beat_time, 0.1, snare_vol)  # Rim shot
                    else:
                        midi.addNote(3, 9, 40, beat_time, 0.2, snare_vol)  # Snare
            
            # Hi-hats - subtle pattern
            if section not in ["intro", "outro"] and step % 4 == 2:
                hat_vol = 0
                
                if section in ["verse1", "verse2"]:
                    # Subtle in verses
                    hat_vol = get_vol(position, 50, 65)
                elif section in ["chorus1", "chorus2"]:
                    # More present in chorus
                    hat_vol = get_vol(position, 60, 75)
                elif section == "buildup":
                    # Building
                    section_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    hat_vol = get_vol(section_progress, 65, 80)
                elif section == "climax":
                    # Present in climax
                    hat_vol = get_vol(position, 75, 90)
                
                if hat_vol > 0:
                    midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)  # Closed hat
            
            # Additional percussion for climax
            if section == "climax" and step % 2 == 1:
                # Add ride cymbal on offbeats for extra energy
                ride_vol = get_vol(position, 70, 85)
                midi.addNote(3, 9, 51, beat_time, 0.1, ride_vol)  # Ride cymbal
            
            # Glockenspiel-like sounds for climax
            if section == "climax" and step % 4 == 3:
                glock_vol = get_vol(position, 75, 90)
                # Use high notes for bell-like sound
                glock_note = root_note + current_chord[0] + 24  # 2 octaves up from root
                if 0 <= glock_note <= 127:
                    midi.addNote(2, 2, glock_note, beat_time, 0.2, glock_vol)
    
    # Create output directory
    os.makedirs("output/recreations", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_all_i_need_recreation(bpm=108, length_minutes=4.0):
    """Generate a MIDI recreation of 'All I Need' by Radiohead"""
    
    try:
        # Original key approximation
        root_note = 53  # F3
        key_name = 'Fm'
        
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
    # Requested tempo (faster than original)
    selected_bpm = 108
    filename = generate_all_i_need_recreation(bpm=selected_bpm, length_minutes=4.0)
    if filename:
        print(f"Recreation created successfully: {filename}")
    else:
        print("Failed to create recreation.")