from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_with_or_without_you_ambient(output_file: str, bpm: int = 32, length_minutes: float = 5.5, root_note: int = 43):
    """
    Create an ambient meditation version of "With or Without You" at 32 BPM.
    
    Features ambient meditation elements:
    - Extremely slow tempo at 32 BPM for deep relaxation
    - Extended chord progressions spanning multiple bars
    - Drone elements replacing percussion
    - Subtle melodic hints from the original melody
    - Spacious, evolving atmospheric textures
    
    Root note 43 = G2 (Lower register of original key for depth and warmth)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping for ambient meditation feel
    midi.addProgramChange(0, 0, 0, 95)    # Track 0: Melodic elements - Pad 7 (Halo)
    midi.addProgramChange(1, 1, 0, 89)    # Track 1: Bass drone - Pad 1 (New Age)
    midi.addProgramChange(2, 2, 0, 52)    # Track 2: Harmonic pads - Choir Aahs
    midi.addProgramChange(3, 3, 0, 99)    # Track 3: Drone elements (replacing percussion) - Atmosphere
    
    # Calculate total bars
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {tempo} BPM...")
    
    # With or Without You chord progression - preserved but extended
    chord_progression = [
        [0, 4, 7, 11],      # Gmaj7 (G, B, D, F#)
        [3, 7, 10, 14],     # Bbmaj7 (Bb, D, F, A)
        [5, 9, 12, 16],     # Cmaj7 (C, E, G, B)
        [-2, 2, 5, 9]       # Fmaj7 (F, A, C, E)
    ]
    
    # Simplified voicings for drones
    drone_voicings = [
        [0, 7, 11],         # G, D, F# (root, fifth, major seventh)
        [3, 10, 14],        # Bb, F, A (root, fifth, major seventh)
        [5, 12, 16],        # C, G, B (root, fifth, major seventh)
        [-2, 5, 9]          # F, C, E (root, fifth, major seventh)
    ]
    
    # Subtle melodic fragments inspired by the original
    melodic_fragments = [
        [7, 7, 7, 4, 4, 4, 0],
        [10, 10, 7, 7, 3, 3, 3],
        [12, 9, 9, 5, 5, 5, 2],
        [9, 5, 5, 2, 2, -2, -2]
    ]
    
    # Meditation flow structure
    sections = {
        "emergence": (0.0, 0.15),      # Gradual awakening
        "awareness": (0.15, 0.35),     # First textural field
        "deepening": (0.35, 0.55),     # Main meditation plateau
        "expansion": (0.55, 0.75),     # Broader consciousness
        "integration": (0.75, 0.90),   # Bringing together elements
        "release": (0.90, 1.0)         # Gentle dissolution
    }
    
    def get_section(pos):
        """Determine which section the current position is in"""
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "release"
    
    def safe_vol(vol):
        """Ensure volume is within valid MIDI range (0-127)"""
        return max(0, min(127, int(vol)))
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position in the track"""
        return safe_vol(int(start + (pos * (end - start))))
    
    def is_valid_note(note):
        """Check if a note is in valid MIDI range"""
        return 0 <= note <= 127
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_section(position)
        
        # Log progress every 5 bars
        if bar % 5 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Extended chord progressions - 10 bars per chord for deep ambient feel
        chord_index = (bar // 10) % len(chord_progression)
        current_chord = chord_progression[chord_index]
        current_drone = drone_voicings[chord_index]
        
        # DRONE ELEMENTS - Track 3 - replacing percussion with continuous textures
        if bar % 10 == 0:  # New drone with each chord change
            drone_vol = get_vol(position, 40, 65)
            
            # Root note drone
            drone_note = root_note + current_drone[0] - 12  # Lower octave
            if is_valid_note(drone_note):
                # Very long sustained drone
                drone_length = 40.0  # 10 bars
                midi.addNote(3, 3, drone_note, time, drone_length, drone_vol)
            
            # Fifth above for harmony
            fifth_note = root_note + current_drone[1] - 12
            if is_valid_note(fifth_note):
                # Slightly delayed entry
                midi.addNote(3, 3, fifth_note, time + 2.0, 38.0, drone_vol - 8)
            
            # Seventh for color
            if section not in ["emergence", "release"]:
                seventh_note = root_note + current_drone[2] - 12
                if is_valid_note(seventh_note):
                    # Further delayed entry
                    midi.addNote(3, 3, seventh_note, time + 4.0, 36.0, drone_vol - 12)
        
        # Add drone variations for evolving texture
        if bar % 5 == 2 and section not in ["emergence", "release"]:
            variation_vol = get_vol(position, 35, 55)
            
            # Add higher register drone elements
            for interval in [12, 19, 24]:  # Octave, octave+fifth, two octaves
                if random.random() > 0.4:  # Randomize for organic feel
                    note_idx = random.randint(0, len(current_chord)-1)
                    var_note = root_note + current_chord[note_idx] + interval
                    if is_valid_note(var_note):
                        # Random timing and duration
                        entry_time = time + random.uniform(0, 3.0)
                        note_length = 3.0 + random.uniform(0, 5.0)
                        note_vol = variation_vol - (interval // 4)
                        midi.addNote(3, 3, var_note, entry_time, note_length, note_vol)
        
        # HARMONIC PADS - Track 2 - choir-like atmosphere
        if bar % 10 == 0:  # New pad with each chord change
            pad_vol = get_vol(position, 50, 70)
            
            # Different handling per section
            if section == "emergence":
                # Minimal pads emerging
                for note_idx, note in enumerate(current_chord[:2]):  # Just root and third
                    pad_note = root_note + note
                    if is_valid_note(pad_note):
                        # Gradual entries
                        entry_offset = note_idx * 2.0
                        note_length = 38.0 - entry_offset
                        note_vol = safe_vol(pad_vol - (note_idx * 8))
                        midi.addNote(2, 2, pad_note, time + entry_offset, note_length, note_vol)
            
            elif section in ["awareness", "deepening"]:
                # Fuller texture
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if is_valid_note(pad_note):
                        # Staggered entries
                        entry_offset = note_idx * 1.5
                        note_length = 38.5 - entry_offset
                        note_vol = safe_vol(pad_vol - (note_idx * 6))
                        midi.addNote(2, 2, pad_note, time + entry_offset, note_length, note_vol)
            
            elif section == "expansion":
                # Richest texture
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if is_valid_note(pad_note):
                        note_vol = safe_vol(pad_vol - (note_idx * 4))
                        midi.addNote(2, 2, pad_note, time, 40.0, note_vol)
                    
                    # Add octave doubling for selected notes
                    if note_idx < 2:  # Just root and third
                        upper_pad = pad_note + 12
                        if is_valid_note(upper_pad):
                            # Delayed entry
                            midi.addNote(2, 2, upper_pad, time + 2.0, 38.0, note_vol - 12)
            
            elif section == "integration":
                # Blended approach
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if is_valid_note(pad_note):
                        # Varied entries
                        entry_offset = note_idx * random.uniform(0.5, 1.5)
                        note_length = 39.0 - entry_offset
                        note_vol = safe_vol(pad_vol - (note_idx * 5))
                        midi.addNote(2, 2, pad_note, time + entry_offset, note_length, note_vol)
            
            elif section == "release":
                # Fading texture
                fade_factor = 1.0 - ((position - 0.90) / 0.10)
                pad_vol = safe_vol(int(pad_vol * fade_factor))
                
                # Simplified chord
                for note_idx, note in enumerate(current_chord[:3]):
                    pad_note = root_note + note
                    if is_valid_note(pad_note):
                        note_vol = safe_vol(pad_vol - (note_idx * 7))
                        note_length = 40.0 * fade_factor
                        midi.addNote(2, 2, pad_note, time, note_length, note_vol)
        
        # BASS DRONE - Track 1 - deep foundation
        if bar % 10 == 0:  # Change with harmony
            bass_vol = get_vol(position, 55, 75)
            
            # Root bass note
            bass_note = root_note + current_chord[0] - 24  # Two octaves down
            if is_valid_note(bass_note):
                midi.addNote(1, 1, bass_note, time, 40.0, bass_vol)
            
            # Add fifth interval for support
            if section != "emergence":
                fifth_note = root_note + current_chord[2] - 24  # Fifth, two octaves down
                if is_valid_note(fifth_note):
                    # Slightly delayed entry
                    midi.addNote(1, 1, fifth_note, time + 3.0, 37.0, bass_vol - 12)
        
        # Add subtle bass movement at midpoint of each 10-bar phrase
        if bar % 10 == 5 and section not in ["emergence", "release"]:
            bass_vol = get_vol(position, 45, 65)
            
            # Movement to another chord tone
            if section in ["awareness", "integration"]:
                movement_idx = 1  # Third
            else:
                movement_idx = 3  # Seventh
            
            movement_note = root_note + current_chord[movement_idx] - 12  # One octave down
            if is_valid_note(movement_note):
                midi.addNote(1, 1, movement_note, time, 10.0, bass_vol - 5)
        
        # MELODIC ELEMENTS - Track 0 - distant echoes of the original melody
        
        # Different melodic handling per section
        if section == "emergence":
            # Occasional hints only
            if bar % 20 == 15:
                melody_vol = get_vol(position * 3, 40, 55)
                
                # Just a few notes
                fragment = melodic_fragments[chord_index]
                for idx in [0, 3, 6]:  # First, middle, last
                    melody_note = root_note + fragment[idx % len(fragment)]
                    if is_valid_note(melody_note):
                        # Widely spaced notes
                        entry_time = time + (idx * 1.0)
                        note_length = 2.0 + random.uniform(0, 1.0)
                        midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol)
        
        elif section in ["awareness", "deepening"]:
            # Sparse melodic elements
            if bar % 10 >= 7:  # Last few bars of each chord
                melody_vol = get_vol(position, 45, 60)
                
                fragment = melodic_fragments[chord_index]
                # Every other note for spaciousness
                for idx in range(0, len(fragment), 2):
                    if random.random() > 0.3:  # Some randomness
                        melody_note = root_note + fragment[idx]
                        if is_valid_note(melody_note):
                            entry_time = time + (idx * 0.7) + random.uniform(0, 0.4)
                            note_length = 1.8 + random.uniform(0, 1.2)
                            note_vol = safe_vol(melody_vol - random.randint(0, 10))
                            midi.addNote(0, 0, melody_note, entry_time, note_length, note_vol)
        
        elif section == "expansion":
            # More present melody but still spacious
            if bar % 5 == 2:  # Specific bars for melodic focus
                melody_vol = get_vol(position, 50, 65)
                
                fragment = melodic_fragments[chord_index]
                for idx, note in enumerate(fragment):
                    if random.random() > 0.3:  # Some randomness
                        melody_note = root_note + note
                        if is_valid_note(melody_note):
                            entry_time = time + (idx * 0.6) + random.uniform(0, 0.3)
                            note_length = 1.5 + random.uniform(0, 1.0)
                            note_vol = safe_vol(melody_vol - (idx % 3) * 4)
                            midi.addNote(0, 0, melody_note, entry_time, note_length, note_vol)
        
        elif section == "integration":
            # More defined melody
            if bar % 10 == 3 or bar % 10 == 8:  # Specific points in progression
                melody_vol = get_vol(position, 50, 65)
                
                fragment = melodic_fragments[chord_index]
                
                # More coherent phrasing
                for idx in range(len(fragment)):
                    if idx % 2 == (1 if bar % 10 == 8 else 0):  # Alternating patterns
                        melody_note = root_note + fragment[idx]
                        if is_valid_note(melody_note):
                            entry_time = time + (idx * 0.5)
                            note_length = 1.2 + random.uniform(0, 0.8)
                            midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol)
        
        elif section == "release":
            # Final fading elements
            if bar % 10 == 0:
                fade_factor = 1.0 - ((position - 0.90) / 0.10)
                melody_vol = safe_vol(int(get_vol(position, 40, 55) * fade_factor))
                
                # Just root and fifth
                root_note_melody = root_note + current_chord[0]
                fifth_note_melody = root_note + current_chord[2]
                
                if is_valid_note(root_note_melody):
                    midi.addNote(0, 0, root_note_melody, time, 4.0 * fade_factor, melody_vol)
                if is_valid_note(fifth_note_melody):
                    midi.addNote(0, 0, fifth_note_melody, time + 2.5, 2.5 * fade_factor, melody_vol - 8)
    
    # Create output directory
    os.makedirs("output/ambient_remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_with_or_without_you_ambient(bpm=32, length_minutes=5.5):
    """Generate a 32 BPM ambient meditation version of 'With or Without You'"""
    
    try:
        # Using original G major key but in lower register
        root_note = 43  # G2
        key_name = 'G'
        
        now = datetime.now()
        filename = f"output/ambient_remixes/WITH_OR_WITHOUT_YOU_AMBIENT_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_with_or_without_you_ambient(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created 'With or Without You' ambient meditation track in {key_name} at {bpm} BPM")
            return filename
        else:
            print("Failed to create ambient track.")
            return None
    
    except Exception as e:
        print(f"Error in generate_ambient_track: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting 'With or Without You' ambient meditation generation...")
    filename = generate_with_or_without_you_ambient(bpm=32, length_minutes=5.5)
    if filename:
        print(f"Ambient meditation track created successfully: {filename}")
    else:
        print("Failed to create ambient track.")