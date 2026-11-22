from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_boogie_oogie_ambient(output_file: str, bpm: int = 32, length_minutes: float = 4.5, root_note: int = 48):
    """
    Create an ambient reinterpretation of "Boogie Oogie Oogie" by A Taste of Honey.
    
    Features ambient elements:
    - Slow, meditative tempo at 32 BPM
    - Extended chord progressions spanning multiple bars
    - Drone elements replacing percussion
    - Subtle melodic references to the original theme
    - Spacious, atmospheric textures
    
    Root note 48 = C3 (Lower register of original key for depth)
    BPM set to 32 for ambient character
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping for ambient feel
    midi.addProgramChange(0, 0, 0, 15)    # Track 0: Melodic elements (Device ch 1) - Tubular Bells
    midi.addProgramChange(1, 1, 0, 12)    # Track 1: Bass drone (Device ch 2) - Vibraphone 
    midi.addProgramChange(2, 2, 0, 7)     # Track 2: Harmonic elements (Device ch 3) - Harpsichord
    midi.addProgramChange(3, 3, 0, 19)    # Track 3: Drone Elements (Device ch 4) - Church Organ
    
    # Calculate total bars
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # Boogie Oogie Oogie chord progression (simplified and extended for ambient)
    chord_progression = [
        [0, 3, 7, 10],      # Cm7 (C, Eb, G, Bb)
        [0, 3, 7, 10],      # Cm7 (C, Eb, G, Bb)
        [-5, -1, 2, 5],     # G7 (G, B, D, F)
        [-5, -1, 2, 5]      # G7 (G, B, D, F)
    ]
    
    # Simplified chord voicings for drones
    drone_voicings = [
        [0, 7, 10],         # C, G, Bb (root, fifth, seventh)
        [0, 7, 10],         # C, G, Bb (root, fifth, seventh)
        [-5, 2, 5],         # G, D, F (root, fifth, seventh)
        [-5, 2, 5]          # G, D, F (root, fifth, seventh)
    ]
    
    # Melodic fragments based on Boogie Oogie Oogie's themes
    main_theme = [
        0, 3, 7, 3, 0, 3, 7, 3,
        0, 3, 7, 3, 0, -2, -3, -5
    ]
    
    secondary_theme = [
        7, 10, 12, 10, 7, 3, 0, -2,
        0, 3, 7, 10, 7, 3, 0, -5
    ]
    
    # Structure for ambient flow
    sections = {
        "emergence": (0.0, 0.12),      # Gradual introduction
        "first_theme": (0.12, 0.25),   # First melodic hints
        "expansion": (0.25, 0.40),     # Textural development
        "plateau": (0.40, 0.60),       # Full harmonic texture
        "reflection": (0.60, 0.75),    # Second theme exploration
        "return": (0.75, 0.90),        # Return to first theme
        "dissolution": (0.90, 1.0)     # Gentle fade
    }
    
    def get_section(pos):
        """Determine which section the current position is in"""
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "dissolution"
    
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
        
        # Log progress every 8 bars
        if bar % 8 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Extended chord progressions - 8 bars per chord for ambient feel
        chord_index = (bar // 8) % len(chord_progression)
        current_chord = chord_progression[chord_index]
        current_drone = drone_voicings[chord_index]
        
        # DRONE ELEMENTS - Track 3 - replacing percussion with continuous textures
        if bar % 8 == 0:  # New drone with each chord change
            drone_vol = get_vol(position, 45, 70)
            
            # Root note drone
            drone_note = root_note + current_drone[0] - 12  # One octave down
            if 0 <= drone_note <= 127:
                # Very long notes for drone effect
                drone_length = 32.0  # 8 bars
                midi.addNote(3, 3, drone_note, time, drone_length, drone_vol)
            
            # Fifth interval for harmonic depth
            fifth_note = root_note + current_drone[1] - 12
            if 0 <= fifth_note <= 127:
                midi.addNote(3, 3, fifth_note, time + 1.0, 31.0, drone_vol - 10)
            
            # Seventh for harmonic color
            if section not in ["emergence", "dissolution"]:
                seventh_note = root_note + current_drone[2] - 12
                if 0 <= seventh_note <= 127:
                    midi.addNote(3, 3, seventh_note, time + 2.0, 30.0, drone_vol - 15)
        
        # Add drone variations
        if bar % 4 == 2 and section not in ["emergence", "dissolution"]:
            variation_vol = get_vol(position, 40, 65)
            
            # Higher register drone tones for textural interest
            for interval in [12, 19, 24]:  # Octave, octave+fifth, two octaves
                if random.random() > 0.5:  # Randomize for organic feel
                    var_note = root_note + current_chord[random.randint(0, len(current_chord)-1)] + interval
                    if 0 <= var_note <= 127:
                        entry_time = time + random.uniform(0, 2.0)
                        note_length = 4.0 + random.uniform(0, 4.0)
                        note_vol = variation_vol - (interval // 4)
                        midi.addNote(3, 3, var_note, entry_time, note_length, note_vol)
        
        # HARMONIC ELEMENTS - Track 2 - sustained harmonies
        if bar % 8 == 0:  # Change with chord progression
            harmony_vol = get_vol(position, 50, 75)
            
            # Different handling per section
            if section == "emergence":
                # Minimal harmonies appearing
                for note_idx, note in enumerate(current_chord[:2]):  # Just root and third
                    chord_note = root_note + note
                    if 0 <= chord_note <= 127:
                        note_vol = safe_vol(harmony_vol - (note_idx * 8))
                        # Staggered entries
                        entry_offset = note_idx * 2.0
                        note_length = 30.0 - entry_offset
                        midi.addNote(2, 2, chord_note, time + entry_offset, note_length, note_vol)
            
            elif section in ["first_theme", "expansion"]:
                # Developing harmonies
                for note_idx, note in enumerate(current_chord):
                    chord_note = root_note + note
                    if 0 <= chord_note <= 127:
                        note_vol = safe_vol(harmony_vol - (note_idx * 6))
                        # Staggered entries for textural interest
                        entry_offset = note_idx * 1.5
                        note_length = 30.0 - entry_offset
                        midi.addNote(2, 2, chord_note, time + entry_offset, note_length, note_vol)
            
            elif section == "plateau":
                # Richest harmonies
                for note_idx, note in enumerate(current_chord):
                    chord_note = root_note + note
                    if 0 <= chord_note <= 127:
                        note_vol = safe_vol(harmony_vol - (note_idx * 4))
                        midi.addNote(2, 2, chord_note, time, 32.0, note_vol)
                    
                    # Add octave doubling for selected notes
                    if note_idx < 2:  # Root and third
                        upper_note = chord_note + 12
                        if 0 <= upper_note <= 127:
                            midi.addNote(2, 2, upper_note, time + 2.0, 30.0, note_vol - 15)
            
            elif section in ["reflection", "return"]:
                # Sustaining harmonies with slight variations
                for note_idx, note in enumerate(current_chord):
                    chord_note = root_note + note
                    if 0 <= chord_note <= 127:
                        note_vol = safe_vol(harmony_vol - (note_idx * 5))
                        entry_offset = note_idx * 1.0
                        note_length = 31.0 - entry_offset
                        midi.addNote(2, 2, chord_note, time + entry_offset, note_length, note_vol)
            
            elif section == "dissolution":
                # Fading harmonies
                fade_factor = 1.0 - ((position - 0.90) / 0.10)
                harmony_vol = safe_vol(int(harmony_vol * fade_factor))
                
                for note_idx, note in enumerate(current_chord[:3]):  # Reduced chord
                    chord_note = root_note + note
                    if 0 <= chord_note <= 127:
                        note_vol = safe_vol(harmony_vol - (note_idx * 7))
                        note_length = 32.0 * fade_factor
                        midi.addNote(2, 2, chord_note, time, note_length, note_vol)
        
        # Add harmonic variations
        if bar % 4 == 2 and section in ["plateau", "reflection"]:
            harmony_vol = get_vol(position, 45, 65)
            
            # Additional harmonic touches
            for note_idx in [1, 3]:  # Third and seventh for color
                if note_idx < len(current_chord):
                    variation_note = root_note + current_chord[note_idx] + 12  # Up an octave
                    if 0 <= variation_note <= 127:
                        midi.addNote(2, 2, variation_note, time + random.uniform(0, 1.0),
                                     8.0 + random.uniform(0, 2.0), harmony_vol - 10)
        
        # BASS DRONE - Track 1 - sustained bass foundation
        if bar % 8 == 0:  # Change with chord
            bass_vol = get_vol(position, 55, 80)
            
            # Root note as primary bass
            bass_note = root_note + current_chord[0] - 24  # Two octaves down
            if 0 <= bass_note <= 127:
                midi.addNote(1, 1, bass_note, time, 32.0, bass_vol)
            
            # Add fifth below if in range
            if section not in ["emergence"]:
                fifth_below = bass_note - 7
                if 0 <= fifth_below <= 127:
                    midi.addNote(1, 1, fifth_below, time + 2.0, 30.0, bass_vol - 15)
        
        # Add subtle bass movement midway through chord
        if bar % 8 == 4 and section not in ["emergence", "dissolution"]:
            bass_vol = get_vol(position, 45, 70)
            
            # Movement to another chord tone
            bass_note = root_note + current_chord[2] - 24  # Fifth, two octaves down
            if 0 <= bass_note <= 127:
                midi.addNote(1, 1, bass_note, time, 6.0, bass_vol)
        
        # MELODIC ELEMENTS - Track 0 - references to original theme at ambient pace
        
        # Different melodic handling per section
        if section == "emergence":
            # Very sparse hints
            if bar % 8 == 6:
                melody_vol = get_vol(position * 3, 40, 60)
                
                # Just a couple notes from theme
                for idx in [0, 7]:
                    theme_note = root_note + main_theme[idx]
                    if 0 <= theme_note <= 127:
                        entry_time = time + idx * 0.5
                        note_length = 2.0 + random.uniform(0, 1.0)
                        midi.addNote(0, 0, theme_note, entry_time, note_length, melody_vol)
        
        elif section == "first_theme":
            # First clear reference to theme
            if bar % 4 == 0 or bar % 4 == 2:
                melody_vol = get_vol(position, 50, 70)
                
                # Spaced out notes from main theme
                start_idx = 0 if bar % 8 < 4 else 8  # First or second half
                for offset, idx in enumerate(range(start_idx, start_idx+8, 2)):  # Every other note
                    if idx < len(main_theme):
                        theme_note = root_note + main_theme[idx]
                        if 0 <= theme_note <= 127:
                            entry_time = time + offset * 0.8
                            note_length = 1.5 + random.uniform(0, 0.8)
                            note_vol = safe_vol(melody_vol - random.randint(0, 10))
                            midi.addNote(0, 0, theme_note, entry_time, note_length, note_vol)
        
        elif section == "expansion":
            # More developed melodic content
            if bar % 4 <= 2:  # First 3 bars of each 4-bar unit
                melody_vol = get_vol(position, 55, 75)
                
                start_idx = (bar % 8) * 2  # Cycle through theme
                for offset, idx in enumerate(range(start_idx, start_idx+6, 2)):
                    idx = idx % len(main_theme)  # Wrap around
                    theme_note = root_note + main_theme[idx]
                    if 0 <= theme_note <= 127:
                        entry_time = time + offset * 0.7
                        note_length = 1.2 + random.uniform(0, 0.6)
                        note_vol = safe_vol(melody_vol - random.randint(0, 8))
                        midi.addNote(0, 0, theme_note, entry_time, note_length, note_vol)
        
        elif section == "plateau":
            # Fullest melodic expression
            if bar % 4 == 0 or bar % 4 == 2:
                melody_vol = get_vol(position, 60, 80)
                
                # Clear theme statements
                start_idx = 0 if bar % 8 < 4 else 8
                for offset, idx in enumerate(range(start_idx, start_idx+8, 2)):
                    theme_note = root_note + main_theme[idx % len(main_theme)]
                    if 0 <= theme_note <= 127:
                        entry_time = time + offset * 0.6
                        note_length = 1.0 + random.uniform(0, 0.5)
                        midi.addNote(0, 0, theme_note, entry_time, note_length, melody_vol)
                
                # Occasional upper register doubling
                if bar % 8 == 6:
                    for idx in [0, 4]:
                        high_note = root_note + main_theme[idx] + 12
                        if 0 <= high_note <= 127:
                            entry_time = time + idx * 0.5
                            midi.addNote(0, 0, high_note, entry_time, 1.2, melody_vol - 12)
        
        elif section == "reflection":
            # Secondary theme exploration
            if bar % 4 <= 2:
                melody_vol = get_vol(position, 55, 75)
                
                # Use secondary theme
                for offset, idx in enumerate(range(0, 16, 3)):  # Widely spaced notes
                    idx = idx % len(secondary_theme)
                    theme_note = root_note + secondary_theme[idx]
                    if 0 <= theme_note <= 127:
                        entry_time = time + offset * 0.9
                        note_length = 1.8 + random.uniform(0, 0.8)
                        note_vol = safe_vol(melody_vol - random.randint(0, 10))
                        midi.addNote(0, 0, theme_note, entry_time, note_length, note_vol)
        
        elif section == "return":
            # Return to first theme
            if bar % 4 <= 2:
                melody_vol = get_vol(position, 55, 75)
                
                # Clear statement of main theme fragments
                start_idx = bar % 16  # Cycle through different entry points
                for offset, idx in enumerate(range(start_idx, start_idx+8, 2)):
                    idx = idx % len(main_theme)
                    theme_note = root_note + main_theme[idx]
                    if 0 <= theme_note <= 127:
                        entry_time = time + offset * 0.6
                        note_length = 1.2 + random.uniform(0, 0.6)
                        midi.addNote(0, 0, theme_note, entry_time, note_length, melody_vol)
        
        elif section == "dissolution":
            # Final fading melodic elements
            if bar % 4 == 0:
                fade_factor = 1.0 - ((position - 0.90) / 0.10)
                melody_vol = safe_vol(int(get_vol(position, 45, 65) * fade_factor))
                
                # Just root movement and key notes
                theme_note1 = root_note + main_theme[0]
                theme_note2 = root_note + main_theme[7]
                
                if 0 <= theme_note1 <= 127:
                    note_length = 2.0 * fade_factor
                    midi.addNote(0, 0, theme_note1, time, note_length, melody_vol)
                if 0 <= theme_note2 <= 127:
                    note_length = 1.5 * fade_factor
                    midi.addNote(0, 0, theme_note2, time + 2.0, note_length, melody_vol - 10)
    
    # Create output directory
    os.makedirs("output/ambient_remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_boogie_oogie_ambient(bpm=32, length_minutes=4.5):
    """Generate a 32 BPM ambient reinterpretation of 'Boogie Oogie Oogie'"""
    
    try:
        # Using lower register of original key
        root_note = 48  # C3
        key_name = 'Cm'
        
        now = datetime.now()
        filename = f"output/ambient_remixes/BOOGIE_OOGIE_OOGIE_AMBIENT_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_boogie_oogie_ambient(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created Boogie Oogie Oogie ambient reinterpretation in {key_name} at {bpm} BPM")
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
    print("Starting Boogie Oogie Oogie ambient reinterpretation generation...")
    filename = generate_boogie_oogie_ambient(bpm=32, length_minutes=4.5)
    if filename:
        print(f"Ambient track created successfully: {filename}")
    else:
        print("Failed to create ambient track.")