from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_meditative_doves(output_file: str, bpm: int = 32, length_minutes: float = 10.0, root_note: int = 52):
    """
    Create a MIDI track inspired by The Doves' "Pounding" but transformed into a meditative
    ambient piece with extended chords and drone elements
    
    Parameters:
    output_file (str): Path for the output MIDI file
    bpm (int): Tempo in beats per minute (32 BPM for meditative feel)
    length_minutes (float): Length of the track in minutes
    root_note (int): Root note for the song (52 = E3)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping more suitable for meditation
    midi.addProgramChange(0, 0, 0, 95)    # Track 0: Pad (atmosphere)
    midi.addProgramChange(1, 1, 0, 89)    # Track 1: Warm Pad (bass)
    midi.addProgramChange(2, 2, 0, 94)    # Track 2: Halo Pad (chords)
    midi.addProgramChange(3, 3, 0, 109)   # Track 3: Drone (replaces drums)
    
    # Calculate total bars based on song length and tempo
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # Extended chord progression - using rich, extended chords for meditation
    # Using E minor as the key but with richer extensions
    chord_progression = [
        [0, 3, 7, 10, 14],     # Em9 (E, G, B, D, F#)
        [0, 4, 7, 11, 14],     # EMaj9 (E, G#, B, D#, F#)
        [-2, 2, 5, 9, 12],     # DMaj9 (D, F#, A, C#, E)
        [-5, -1, 2, 7, 10]     # Bm9 (B, D, F#, A, C#)
    ]
    
    # Even more extended chord progression for development sections
    alt_chord_progression = [
        [0, 3, 7, 10, 14, 17],   # Em11 (E, G, B, D, F#, A)
        [-2, 2, 5, 9, 12, 16],   # DMaj11 (D, F#, A, C#, E, G#)
        [-5, -1, 2, 7, 10, 14],  # Bm11 (B, D, F#, A, C#, F#)
        [-7, -3, 0, 4, 7, 11]    # AMaj11 (A, C#, E, G#, B, D#)
    ]
    
    # Drone notes - creating a bed of sound
    drone_notes = [
        root_note - 12,      # E2 (octave below)
        root_note - 5,       # B2 (fifth below)
        root_note + 7,       # B3 (fifth above)
        root_note,           # E3 (root)
        root_note - 17       # A2 (perfect fourth below)
    ]
    
    # Ambient melodic pattern - very sparse
    ambient_pattern = [
        1, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 1, 0, 0, 0, 0
    ]
    
    # Chord pattern - for slow, evolving chord changes
    chord_pattern = [
        1, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, 0, 0
    ]
    
    # Sections for meditation track
    sections = {
        "intro": (0.0, 0.18),        # Gentle intro
        "develop1": (0.18, 0.36),    # First development
        "plateau1": (0.36, 0.54),    # First plateau
        "develop2": (0.54, 0.72),    # Second development
        "plateau2": (0.72, 0.90),    # Second plateau
        "outro": (0.90, 1.0)         # Gentle fade
    }
    
    def get_section(pos):
        """Determine which section the current position is in"""
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "outro"
    
    def safe_vol(vol):
        """Ensure volume is within valid MIDI range (0-127) and is an integer"""
        return max(0, min(127, int(vol)))
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position in the track"""
        return safe_vol(start + (pos * (end - start)))
    
    def is_valid_note(note):
        """Check if a note is in valid MIDI range"""
        return 0 <= note <= 127
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_section(position)
        
        # Log progress every 10 bars
        if bar % 10 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Get current chord based on section - move through chord progression very slowly
        chord_index = (bar // 8) % len(chord_progression)  # Change chord every 8 bars for meditation
        if section in ["develop1", "develop2"]:
            current_chord = alt_chord_progression[chord_index]
        else:
            current_chord = chord_progression[chord_index]
        
        # Add rich pad chords (Track 2)
        for step in range(16):
            if chord_pattern[step] == 1:
                beat_time = time + step * 0.25
                chord_vol = 0
                
                if section == "intro":
                    chord_vol = get_vol(position * 1.5, 45, 60)
                elif section in ["develop1", "develop2"]:
                    build_progress = min(1.0, (position - sections[section][0]) / (sections[section][1] - sections[section][0]))
                    chord_vol = get_vol(position, 50 + int(build_progress * 10), 65)
                elif section in ["plateau1", "plateau2"]:
                    chord_vol = get_vol(position, 55, 70)
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.90) / 0.10)
                    chord_vol = safe_vol(get_vol(position, 50, 65) * fade_factor)
                
                # Add extended chord tones with very long duration
                for note_idx, note in enumerate(current_chord):
                    # Distribute notes across registers for richness
                    octave_shift = 0
                    if note_idx > 2:
                        octave_shift = 12  # Upper extensions go up an octave
                    
                    chord_note = root_note + note + octave_shift
                    if is_valid_note(chord_note):
                        note_vol = safe_vol(chord_vol - (note_idx * 2))  # Gentler volume drop for upper extensions
                        # Very long notes for meditation - overlap chords for continuous sound
                        note_length = 16.0 if section in ["plateau1", "plateau2"] else 12.0
                        midi.addNote(2, 2, chord_note, beat_time, note_length, note_vol)
        
        # Process each 16th note in the bar (though for meditation we'll use fewer triggers)
        for step in range(16):
            beat_time = time + step * 0.25
            
            # ATMOSPHERE PAD (Track 0) - sparse, high register elements
            if ambient_pattern[step] == 1 and bar % 4 == 0:
                # Only play these atmospheric elements occasionally
                atmos_idx = (bar // 4) % len(current_chord)
                atmos_note = root_note + current_chord[atmos_idx] + 24  # Two octaves up
                atmos_vol = 0
                
                if section == "intro":
                    atmos_vol = get_vol(position * 2, 40, 55)
                elif section in ["develop1", "develop2"]:
                    build_progress = min(1.0, (position - sections[section][0]) / (sections[section][1] - sections[section][0]))
                    atmos_vol = get_vol(position, 45 + int(build_progress * 10), 60)
                elif section in ["plateau1", "plateau2"]:
                    atmos_vol = get_vol(position, 50, 65)
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.90) / 0.10)
                    atmos_vol = safe_vol(get_vol(position, 45, 60) * fade_factor)
                
                if is_valid_note(atmos_note):
                    # Very long notes for atmosphere pad
                    note_length = 16.0
                    midi.addNote(0, 0, atmos_note, beat_time, note_length, atmos_vol)
            
            # WARM PAD BASS (Track 1) - replacing the driving bass with warm sustained tones
            if step == 0 and bar % 8 == 0:  # Only change base note every 8 bars
                bass_note = root_note + current_chord[0] - 12  # Root note, octave down
                bass_vol = 0
                
                if section == "intro":
                    if bar > total_bars * 0.05:  # Delay the bass entry
                        bass_vol = get_vol(position * 1.5, 55, 70)
                elif section in ["develop1", "develop2"]:
                    bass_vol = get_vol(position, 60, 75)
                elif section in ["plateau1", "plateau2"]:
                    bass_vol = get_vol(position, 65, 80)
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.90) / 0.10)
                    bass_vol = safe_vol(get_vol(position, 60, 75) * fade_factor)
                
                if bass_vol > 0 and is_valid_note(bass_note):
                    # Very long bass notes for foundation
                    note_length = 32.0  # 8 bars at this slow tempo
                    midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
                    
                    # Occasionally add fifth for richness
                    if bar % 16 == 0:
                        fifth_note = bass_note + 7  # Perfect fifth
                        if is_valid_note(fifth_note):
                            midi.addNote(1, 1, fifth_note, beat_time + 4, note_length - 4, safe_vol(bass_vol - 10))
            
            # DRONE ELEMENTS (Track 3) - replacing the drums with drones
            
            # Add constant drone tones that overlap for continuous sound
            if step == 0 and bar % 12 == 0:  # Add new drone elements periodically
                # Cycle through drone notes
                drone_idx = (bar // 12) % len(drone_notes)
                drone_note = drone_notes[drone_idx]
                drone_vol = 0
                
                if section == "intro":
                    if bar > total_bars * 0.02:  # Start drone early
                        drone_vol = get_vol(position * 2, 40, 55)
                elif section in ["develop1", "develop2"]:
                    drone_vol = get_vol(position, 45, 60)
                elif section in ["plateau1", "plateau2"]:
                    drone_vol = get_vol(position, 50, 65)
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.90) / 0.10)
                    drone_vol = safe_vol(get_vol(position, 45, 60) * fade_factor)
                
                if drone_vol > 0 and is_valid_note(drone_note):
                    # Very long drone notes that overlap
                    note_length = 48.0  # 12 bars at slow tempo for continuous sound
                    midi.addNote(3, 3, drone_note, beat_time, note_length, drone_vol)
                    
                    # Add harmonics for texture
                    if bar % 24 == 0:  # Occasionally add harmonic
                        harmonic_note = drone_note + 12  # Octave up
                        if is_valid_note(harmonic_note):
                            midi.addNote(3, 3, harmonic_note, beat_time + 8, note_length - 8, safe_vol(drone_vol - 15))
            
            # Add secondary drone elements for movement
            if step == 8 and bar % 16 == 8:  # Offset from main drone
                # Use chord tones for the secondary drones
                secondary_idx = (bar // 16) % (len(current_chord) - 1) + 1  # Skip root
                secondary_note = root_note + current_chord[secondary_idx] - 12
                secondary_vol = 0
                
                if section in ["develop1", "develop2", "plateau1", "plateau2"]:
                    secondary_vol = get_vol(position, 40, 55)
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.90) / 0.10)
                    secondary_vol = safe_vol(get_vol(position, 35, 50) * fade_factor)
                
                if secondary_vol > 0 and is_valid_note(secondary_note):
                    # Medium length for secondary drones
                    note_length = 24.0
                    midi.addNote(3, 3, secondary_note, beat_time, note_length, secondary_vol)
    
    # Create output directory
    os.makedirs("output/meditation", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_meditative_doves(bpm=32, length_minutes=10.0):
    """Generate a meditative ambient track inspired by The Doves"""
    
    try:
        # E minor key works well for this style
        root_note = 52  # E3
        key_name = 'Em'
        
        now = datetime.now()
        filename = f"output/meditation/MEDITATIVE_DOVES_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_meditative_doves(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created meditative Doves-inspired track in {key_name} at {bpm} BPM")
            return filename
        else:
            print("Failed to create track.")
            return None
    
    except Exception as e:
        print(f"Error in generate_track: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

# Generate track with meditation tempo
if __name__ == "__main__":
    print("Starting meditative Doves-inspired track generation...")
    # 32 BPM for meditation
    selected_bpm = 32
    filename = generate_meditative_doves(bpm=selected_bpm, length_minutes=10.0)
    if filename:
        print(f"Meditation track created successfully: {filename}")
    else:
        print("Failed to create meditation track.")