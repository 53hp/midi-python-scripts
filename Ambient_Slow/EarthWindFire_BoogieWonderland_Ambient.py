from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_boogie_wonderland_ambient(output_file: str, bpm: int = 32, length_minutes: float = 5.0, root_note: int = 45):
    """
    Create an ambient meditation version of "Boogie Wonderland" at 32 BPM.
    
    Features ambient meditation elements:
    - Extremely slow tempo at 32 BPM for deep relaxation
    - Extended chord progressions spanning multiple bars
    - Drone elements replacing percussion
    - Subtle melodic references to the original theme
    - Spacious, atmospheric textures
    
    Root note 45 = A2 (Lower register of original key for depth and grounding)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping for ambient meditation feel
    midi.addProgramChange(0, 0, 0, 15)    # Track 0: Melodic elements - Tubular Bells
    midi.addProgramChange(1, 1, 0, 14)    # Track 1: Bass drone - Tubular Bells
    midi.addProgramChange(2, 2, 0, 19)    # Track 2: Harmonic pads - Church Organ
    midi.addProgramChange(3, 3, 0, 95)    # Track 3: Drone elements (replacing percussion) - Pad 7 (Halo)
    
    # Calculate total bars
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {tempo} BPM...")
    
    # Boogie Wonderland chord progression adapted to ambient
    # Based on the original Am - Em - Dm - Em progression but with added 7ths
    chord_progression = [
        [0, 3, 7, 10],      # Am7 (A, C, E, G)
        [7, 10, 14, 17],    # Em7 (E, G, B, D)
        [5, 8, 12, 15],     # Dm7 (D, F, A, C)
        [7, 10, 14, 17]     # Em7 (E, G, B, D)
    ]
    
    # Simplified drone voicings
    drone_voicings = [
        [0, 7, 10],        # A, E, G (root, fifth, minor seventh)
        [7, 14, 17],       # E, B, D (root, fifth, minor seventh)
        [5, 12, 15],       # D, A, C (root, fifth, minor seventh)
        [7, 14, 17]        # E, B, D (root, fifth, minor seventh)
    ]
    
    # Melodic fragments based on Boogie Wonderland's themes
    melodic_fragments = [
        [0, 3, 7, 10, 7, 3, 0],
        [7, 10, 14, 17, 14, 10, 7],
        [5, 8, 12, 15, 12, 8, 5],
        [0, 3, 7, 12, 7, 3, 0]
    ]
    
    # Song structure reimagined for meditation flow
    sections = {
        "emergence": (0.0, 0.15),      # Gradual introduction of elements
        "expansion": (0.15, 0.30),     # First textural development
        "floating": (0.30, 0.50),      # Main meditative plateau
        "deepening": (0.50, 0.70),     # Deeper immersion
        "reflection": (0.70, 0.85),    # Subtle variation
        "dissolution": (0.85, 1.0)     # Gentle fade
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
        
        # Log progress every 5 bars
        if bar % 5 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Extended chord progressions - 8 bars per chord for meditation depth
        chord_index = (bar // 8) % len(chord_progression)
        current_chord = chord_progression[chord_index]
        current_drone = drone_voicings[chord_index]
        
        # DRONE ELEMENTS - Track 3 - replacing percussion with ambient drones
        if bar % 8 == 0:  # New drone with each chord change
            drone_vol = get_vol(position, 40, 65)
            
            # Root note drone
            drone_note = root_note + current_drone[0] - 12  # Root, one octave down
            if 0 <= drone_note <= 127:
                # Long sustained drone
                drone_length = 32.0  # 8 bars duration
                midi.addNote(3, 3, drone_note, time, drone_length, drone_vol)
            
            # Add fifth and seventh intervals for harmonic richness
            for i in range(1, len(current_drone)):
                drone_tone = root_note + current_drone[i] - 12
                if 0 <= drone_tone <= 127:
                    # Staggered entries for textural interest
                    entry_offset = i * 1.0
                    tone_length = 32.0 - entry_offset
                    tone_vol = safe_vol(drone_vol - (i * 5))
                    midi.addNote(3, 3, drone_tone, time + entry_offset, tone_length, tone_vol)
        
        # Add drone variations
        if bar % 4 == 2 and section not in ["emergence", "dissolution"]:
            variation_vol = get_vol(position, 35, 55)
            
            # Add subtle overtones to the drone
            for interval in [12, 19, 24]:  # Octave, octave+fifth, two octaves
                if random.random() > 0.4:  # Randomize for organic feel
                    var_note = root_note + current_chord[random.randint(0, len(current_chord)-1)] + interval
                    if 0 <= var_note <= 127:
                        # Random timing and duration for texture
                        entry_time = time + random.uniform(0, 2.0)
                        note_length = 4.0 + random.uniform(0, 4.0)
                        midi.addNote(3, 3, var_note, entry_time, note_length, variation_vol - (interval // 4))
        
        # HARMONIC PADS - Track 2 - atmospheric pads
        if bar % 8 == 0:  # Change with chord progressions
            pad_vol = get_vol(position, 50, 70)
            
            # Different handling per section
            if section == "emergence":
                # Gradual introduction of harmony
                for note_idx, note in enumerate(current_chord[:2]):  # Just root and third initially
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        # Staggered entries
                        entry_offset = note_idx * 2.0
                        note_length = 30.0 - entry_offset
                        note_vol = safe_vol(pad_vol - (note_idx * 8))
                        midi.addNote(2, 2, pad_note, time + entry_offset, note_length, note_vol)
            
            elif section in ["expansion", "floating"]:
                # Fuller harmonic texture
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        # Staggered entries
                        entry_offset = note_idx * 1.0
                        note_length = 31.0 - entry_offset
                        note_vol = safe_vol(pad_vol - (note_idx * 5))
                        midi.addNote(2, 2, pad_note, time + entry_offset, note_length, note_vol)
            
            elif section == "deepening":
                # Richest harmonic texture
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 3))
                        midi.addNote(2, 2, pad_note, time, 32.0, note_vol)
                    
                    # Add octave doubling for selected notes
                    if note_idx < 2:  # Root and third
                        upper_pad = pad_note + 12
                        if 0 <= upper_pad <= 127:
                            midi.addNote(2, 2, upper_pad, time + 2.0, 30.0, note_vol - 12)
            
            elif section == "reflection":
                # Slightly varied harmonic approach
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        # More randomized entries
                        entry_offset = note_idx * random.uniform(0.5, 1.5)
                        note_length = 31.0 - entry_offset
                        note_vol = safe_vol(pad_vol - (note_idx * 6))
                        midi.addNote(2, 2, pad_note, time + entry_offset, note_length, note_vol)
            
            elif section == "dissolution":
                # Fading texture
                fade_factor = 1.0 - ((position - 0.85) / 0.15)
                pad_vol = safe_vol(int(pad_vol * fade_factor))
                
                for note_idx, note in enumerate(current_chord[:3]):  # Reduced voicing
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 7))
                        note_length = 32.0 * fade_factor
                        midi.addNote(2, 2, pad_note, time, note_length, note_vol)
        
        # BASS DRONE - Track 1 - deep foundation
        if bar % 8 == 0:  # Change with harmony
            bass_vol = get_vol(position, 55, 75)
            
            # Root bass note
            bass_note = root_note + current_chord[0] - 24  # Two octaves down
            if 0 <= bass_note <= 127:
                midi.addNote(1, 1, bass_note, time, 32.0, bass_vol)
            
            # Add fifth for support
            if section != "emergence":
                fifth_note = root_note + current_chord[2] - 24  # Fifth, two octaves down
                if 0 <= fifth_note <= 127:
                    midi.addNote(1, 1, fifth_note, time + 4.0, 28.0, bass_vol - 15)
        
        # Add subtle bass movement
        if bar % 8 == 4 and section not in ["emergence", "dissolution"]:
            bass_vol = get_vol(position, 45, 65)
            
            # Movement to another chord tone
            if section in ["floating", "reflection"]:
                movement_idx = 1  # Move to third
            else:
                movement_idx = 3  # Move to seventh
                
            movement_note = root_note + current_chord[movement_idx % len(current_chord)] - 12
            if 0 <= movement_note <= 127:
                midi.addNote(1, 1, movement_note, time, 8.0, bass_vol)
        
        # MELODIC ELEMENTS - Track 0 - subtle fragments of original melody
        
        # Different melodic handling per section
        if section == "emergence":
            # Very sparse hints
            if bar % 16 == 12:  # Occasional hints only
                melody_vol = get_vol(position * 3, 40, 55)
                
                # Just a couple key notes
                for idx in [0, 3, 6]:  # First, middle, last
                    fragment = melodic_fragments[chord_index]
                    melody_note = root_note + fragment[idx % len(fragment)]
                    if 0 <= melody_note <= 127:
                        entry_time = time + (idx * 0.8)
                        note_length = 2.0 + random.uniform(0, 1.0)
                        midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol)
        
        elif section in ["expansion", "floating"]:
            # More defined but still spacious melody
            if bar % 8 >= 5:  # Last few bars of each chord cycle
                melody_vol = get_vol(position, 45, 65)
                
                fragment = melodic_fragments[chord_index]
                for idx in range(0, len(fragment), 2):  # Every other note for spaciousness
                    if random.random() > 0.3:  # Randomize for organic feel
                        melody_note = root_note + fragment[idx]
                        if 0 <= melody_note <= 127:
                            entry_time = time + (idx * 0.6) + random.uniform(0, 0.3)
                            note_length = 1.5 + random.uniform(0, 1.0)
                            note_vol = safe_vol(melody_vol - random.randint(0, 10))
                            midi.addNote(0, 0, melody_note, entry_time, note_length, note_vol)
        
        elif section == "deepening":
            # Most defined melodic content
            if bar % 4 == 2:  # Specific points for melodic focus
                melody_vol = get_vol(position, 50, 70)
                
                fragment = melodic_fragments[chord_index]
                for idx, note in enumerate(fragment):
                    if random.random() > 0.25:  # Some randomness
                        melody_note = root_note + note
                        if 0 <= melody_note <= 127:
                            entry_time = time + (idx * 0.5) + random.uniform(0, 0.2)
                            note_length = 1.2 + random.uniform(0, 0.8)
                            midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol - (idx % 4) * 3)
                
                # Occasional octave doubling
                if bar % 8 == 6:
                    high_note = root_note + fragment[0] + 12
                    if 0 <= high_note <= 127:
                        midi.addNote(0, 0, high_note, time + 1.0, 3.0, melody_vol - 15)
        
        elif section == "reflection":
            # Varied approach to melodic elements
            if bar % 8 >= 4:
                melody_vol = get_vol(position, 45, 65)
                
                # Use different fragment for variety
                alt_idx = (chord_index + 2) % len(melodic_fragments)
                fragment = melodic_fragments[alt_idx]
                
                for idx in [0, 3, 5]:  # Specific notes only
                    melody_note = root_note + fragment[idx % len(fragment)]
                    if 0 <= melody_note <= 127:
                        entry_time = time + (idx * 0.7) + random.uniform(0, 0.4)
                        note_length = 1.8 + random.uniform(0, 1.2)
                        midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol)
        
        elif section == "dissolution":
            # Final fading elements
            if bar % 8 == 0:
                fade_factor = 1.0 - ((position - 0.85) / 0.15)
                melody_vol = safe_vol(int(get_vol(position, 40, 60) * fade_factor))
                
                # Just root and fifth for simplicity
                root_note_melody = root_note + current_chord[0]
                fifth_note_melody = root_note + current_chord[2]
                
                if 0 <= root_note_melody <= 127:
                    midi.addNote(0, 0, root_note_melody, time, 3.0 * fade_factor, melody_vol)
                if 0 <= fifth_note_melody <= 127:
                    midi.addNote(0, 0, fifth_note_melody, time + 2.0, 2.0 * fade_factor, melody_vol - 8)
    
    # Create output directory
    os.makedirs("output/ambient_remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_boogie_wonderland_ambient(bpm=32, length_minutes=5.0):
    """Generate a 32 BPM ambient meditation version of 'Boogie Wonderland'"""
    
    try:
        # Using A minor but in a lower register for deeper meditation feel
        root_note = 45  # A2
        key_name = 'Am'
        
        now = datetime.now()
        filename = f"output/ambient_remixes/BOOGIE_WONDERLAND_AMBIENT_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_boogie_wonderland_ambient(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created Boogie Wonderland ambient meditation track in {key_name} at {bpm} BPM")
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
    print("Starting Boogie Wonderland ambient meditation generation...")
    filename = generate_boogie_wonderland_ambient(bpm=32, length_minutes=5.0)
    if filename:
        print(f"Ambient meditation track created successfully: {filename}")
    else:
        print("Failed to create ambient track.")