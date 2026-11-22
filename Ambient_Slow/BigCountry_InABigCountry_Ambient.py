from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_big_country_ambient(output_file: str, length_minutes: float = 5.0, root_note: int = 45):
    """
    Create a 32 BPM ambient reinterpretation of "In A Big Country" by Big Country.
    
    Features ambient elements:
    - Slow, expansive pace at 32 BPM
    - Extended chord progressions spanning multiple bars
    - Drone textures replacing percussion
    - Atmospheric pads and subtle melodic references to the original
    
    Root note 45 = A2 (Similar to original key but in a lower register for depth)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = 32  # Slow ambient tempo
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping for ambient feel
    midi.addProgramChange(0, 0, 0, 16)    # Track 0: Melodic elements (Device ch 1) - Hammond Organ
    midi.addProgramChange(1, 1, 0, 12)    # Track 1: Bass drone (Device ch 2) - Vibraphone
    midi.addProgramChange(2, 2, 0, 19)    # Track 2: Pads/Texture (Device ch 3) - Church Organ
    midi.addProgramChange(3, 3, 0, 4)     # Track 3: Drone Elements (Device ch 4) - Electric Piano
    
    # Calculate total bars
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {tempo} BPM...")
    
    # Chord progression - reimagined for ambient in original key
    chord_progression = [
        [0, 4, 7, 11],     # Amaj7 (A, C#, E, G#)
        [5, 9, 12, 16],    # Dmaj7 (D, F#, A, C#)
        [-2, 2, 5, 9],     # Gmaj7 (G, B, D, F#)
        [-5, -1, 2, 7]     # Em7 (E, G, B, D)
    ]
    
    # Simpler voicings for drones
    drone_progression = [
        [0, 7, 16],        # A, E, C# (Root, 5th, 3rd+octave)
        [5, 12, 21],       # D, A, F# (Root, 5th, 3rd+octave)
        [-2, 5, 14],       # G, D, B (Root, 5th, 3rd+octave)
        [-5, 2, 11]        # E, B, G (Root, 5th, 3rd+octave)
    ]
    
    # Fragments inspired by Big Country's melodic themes
    melodic_fragments = [
        [0, 2, 4, 7, 4, 2, 0],
        [5, 7, 9, 12, 9, 7, 5],
        [7, 9, 12, 7, 4, 2, 0],
        [0, 4, 7, 9, 7, 4, 0]
    ]
    
    # Song structure repurposed for ambient flow
    sections = {
        "emergence": (0.0, 0.15),      # Gradual introduction of elements
        "expanse1": (0.15, 0.30),      # First textural field
        "transition1": (0.30, 0.45),   # Slow transformation
        "expanse2": (0.45, 0.60),      # Second textural field
        "deepening": (0.60, 0.75),     # Richest textural density
        "transition2": (0.75, 0.90),   # Second transformation
        "dissolution": (0.90, 1.0)     # Gradual fade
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
        
        # Extended chord progressions - 8 bars per chord for ambient feel
        chord_index = (bar // 8) % len(chord_progression)
        current_chord = chord_progression[chord_index]
        current_drone = drone_progression[chord_index]
        
        # DRONE ELEMENTS - Track 3 - replacing percussion with continuous textures
        if bar % 8 == 0:  # Start a new drone every 8 bars
            drone_vol = get_vol(position, 45, 75)
            
            # Root note drone with long duration
            drone_note = root_note + current_drone[0] - 12  # Lower octave
            if is_valid_note(drone_note):
                # Very long drone notes
                drone_length = 32.0  # 8 bars
                midi.addNote(3, 3, drone_note, time, drone_length, drone_vol)
            
            # Add fifth above - fundamental drone interval
            fifth_note = root_note + current_drone[1] - 12
            if is_valid_note(fifth_note):
                midi.addNote(3, 3, fifth_note, time, 32.0, drone_vol - 8)
        
        # Add drone variations every 4 bars for evolving texture
        if bar % 4 == 2:
            drone_vol = get_vol(position, 40, 70)
            # Higher register drone elements
            for note in current_drone[1:]:
                tone_note = root_note + note
                if is_valid_note(tone_note):
                    # Staggered entries for textural interest
                    offset = random.uniform(0, 1.5)
                    midi.addNote(3, 3, tone_note, time + offset, 16.0 - offset, drone_vol - 15)
        
        # PADS/TEXTURE - Track 2 - expanding on the original pad concept
        if bar % 8 == 0:  # New pad chord every 8 bars
            # Different pad handling per section
            if section == "emergence":
                # Gradually building pads
                section_progress = position / 0.15
                pad_vol = get_vol(section_progress, 40, 65)
                
                # Start with just root and fifth
                for note_idx, note in enumerate(current_chord[:2]):
                    pad_note = root_note + note
                    if is_valid_note(pad_note):
                        note_vol = safe_vol(pad_vol - (note_idx * 5))
                        # Long sustained notes
                        midi.addNote(2, 2, pad_note, time, 32.0, note_vol)
            
            elif section in ["expanse1", "expanse2"]:
                # Fuller pad texture
                pad_vol = get_vol(position, 55, 75)
                
                # Extended chord voicings
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if is_valid_note(pad_note):
                        note_vol = safe_vol(pad_vol - (note_idx * 4))
                        # Staggered entries for more organic feel
                        entry_offset = note_idx * 0.5
                        midi.addNote(2, 2, pad_note, time + entry_offset, 31.0 - entry_offset, note_vol)
            
            elif section == "deepening":
                # Richest texture with additional octave doublings
                pad_vol = get_vol(position, 60, 80)
                
                for note_idx, note in enumerate(current_chord):
                    # Main note
                    pad_note = root_note + note
                    if is_valid_note(pad_note):
                        note_vol = safe_vol(pad_vol - (note_idx * 3))
                        midi.addNote(2, 2, pad_note, time, 32.0, note_vol)
                    
                    # Octave above for added richness
                    if note_idx < 2:  # Just root and fifth doubled
                        upper_note = pad_note + 12
                        if is_valid_note(upper_note):
                            midi.addNote(2, 2, upper_note, time + 1.0, 30.0, note_vol - 12)
            
            elif section in ["transition1", "transition2"]:
                # More sparse, focused on movement between chords
                pad_vol = get_vol(position, 50, 70)
                
                for note_idx, note in enumerate(current_chord[1:]):  # Skip root, emphasized in bass
                    pad_note = root_note + note
                    if is_valid_note(pad_note):
                        note_vol = safe_vol(pad_vol - (note_idx * 5))
                        midi.addNote(2, 2, pad_note, time, 32.0, note_vol)
            
            elif section == "dissolution":
                # Gradually fading texture
                fade_progress = (position - 0.90) / 0.10
                fade_factor = 1.0 - fade_progress
                pad_vol = safe_vol(int(get_vol(position, 45, 65) * fade_factor))
                
                # Reduced voicing as we fade
                for note_idx, note in enumerate(current_chord[:3]):  # Reduced notes
                    pad_note = root_note + note
                    if is_valid_note(pad_note):
                        note_vol = safe_vol(pad_vol - (note_idx * 6))
                        midi.addNote(2, 2, pad_note, time, 32.0 * fade_factor, note_vol)
        
        # Additional pad layers for texture at bar midpoints
        if bar % 4 == 2 and section != "emergence":
            pad_vol = get_vol(position, 40, 60)
            
            # Add subtle high register elements
            high_note = root_note + current_chord[1] + 12  # Third up an octave
            if is_valid_note(high_note):
                midi.addNote(2, 2, high_note, time, 8.0, pad_vol - 10)
        
        # BASS DRONE - Track 1 - sustained bass foundation
        if bar % 8 == 0:  # New bass foundation with each chord
            bass_vol = get_vol(position, 60, 85)
            
            # Root bass note
            bass_note = root_note + current_chord[0] - 24  # Two octaves down
            if is_valid_note(bass_note):
                # Long sustained bass
                midi.addNote(1, 1, bass_note, time, 32.0, bass_vol)
                
                # Add fifth for harmonic support
                fifth_note = root_note + current_chord[2] - 24  # Fifth, two octaves down
                if is_valid_note(fifth_note):
                    midi.addNote(1, 1, fifth_note, time + 2.0, 30.0, bass_vol - 15)
        
        # Add subtle bass movement at midpoint of each 8-bar phrase
        if bar % 8 == 4 and section not in ["emergence", "dissolution"]:
            bass_vol = get_vol(position, 50, 75)
            
            # Move to another chord tone
            movement_note = root_note + current_chord[0] - 12  # Root, one octave down
            if is_valid_note(movement_note):
                midi.addNote(1, 1, movement_note, time, 16.0, bass_vol - 5)
        
        # MELODIC ELEMENTS - Track 0 - subtle references to original themes
        # Spread across different points in bar for ambient feel
        
        # Different melodic handling per section
        if section == "emergence":
            # Very sparse hints in emerging section
            if bar % 8 == 6 and random.random() > 0.5:
                melody_vol = get_vol(position * 2.5, 40, 65)
                
                # Choose a few sparse notes from first fragment
                for note_idx in [0, 3, 6]:  # First, middle, last
                    melody_note = root_note + melodic_fragments[0][note_idx] + 12
                    if is_valid_note(melody_note):
                        # Widely spaced notes
                        entry_time = time + note_idx * 0.5
                        note_length = 2.0 + random.uniform(0, 1.0)
                        note_vol = safe_vol(melody_vol - random.randint(0, 10))
                        midi.addNote(0, 0, melody_note, entry_time, note_length, note_vol)
        
        elif section in ["expanse1", "expanse2"]:
            # Occasional melodic phrases
            if bar % 8 >= 5:  # Last few bars of each chord
                melody_vol = get_vol(position, 55, 75)
                
                # Select fragment matching current chord
                fragment = melodic_fragments[chord_index]
                
                # Space out notes for ambient feel
                for note_idx in range(0, len(fragment), 2):
                    if random.random() > 0.3:  # Random element to pattern
                        melody_note = root_note + fragment[note_idx] + 12
                        if is_valid_note(melody_note):
                            entry_time = time + (note_idx * 0.5)
                            note_length = 1.5 + random.uniform(0, 1.5)
                            note_vol = safe_vol(melody_vol - random.randint(0, 15))
                            midi.addNote(0, 0, melody_note, entry_time, note_length, note_vol)
        
        elif section == "deepening":
            # Most developed melodic content
            if bar % 4 >= 2:  # Second half of each 4-bar unit
                melody_vol = get_vol(position, 60, 80)
                
                # More complete melodic statements
                fragment = melodic_fragments[chord_index]
                for note_idx, note in enumerate(fragment):
                    if random.random() > 0.2:  # Some randomness
                        melody_note = root_note + note + 12
                        if is_valid_note(melody_note):
                            # Somewhat closer together but still spacious
                            entry_time = time + (note_idx * 0.4)
                            note_length = 1.2 + random.uniform(0, 1.0)
                            note_vol = safe_vol(melody_vol - random.randint(0, 12))
                            midi.addNote(0, 0, melody_note, entry_time, note_length, note_vol)
                
                # Occasional higher register doubling
                if bar % 8 == 7:
                    harmony_note = root_note + fragment[0] + 24  # Octave above
                    if is_valid_note(harmony_note):
                        midi.addNote(0, 0, harmony_note, time, 3.0, melody_vol - 20)
        
        elif section in ["transition1", "transition2"]:
            # Transitional melodic material
            if bar % 8 == 3 or bar % 8 == 7:  # Specific points in progression
                melody_vol = get_vol(position, 50, 70)
                
                # Current and next fragment for transition
                current_idx = chord_index
                next_idx = (chord_index + 1) % len(melodic_fragments)
                
                # Mix elements from both fragments
                for i in range(3):  # Just a few notes
                    # From current fragment
                    current_note = root_note + melodic_fragments[current_idx][i*2] + 12
                    if is_valid_note(current_note):
                        entry_time = time + (i * 1.0)
                        midi.addNote(0, 0, current_note, entry_time, 2.0, melody_vol - i*5)
                    
                    # From next fragment (if in second half of transition)
                    if bar % 8 == 7:
                        next_note = root_note + melodic_fragments[next_idx][i*2] + 12
                        if is_valid_note(next_note):
                            entry_time = time + 2.0 + (i * 0.5)
                            midi.addNote(0, 0, next_note, entry_time, 1.5, melody_vol - 10 - i*3)
        
        elif section == "dissolution":
            # Fading melodic hints
            if bar % 8 == 0 and random.random() > 0.5:
                fade_factor = 1.0 - ((position - 0.90) / 0.10)
                melody_vol = safe_vol(int(get_vol(position, 45, 65) * fade_factor))
                
                # Just a couple widely spaced notes
                fragment = melodic_fragments[chord_index]
                for idx in [0, 3, 6]:  # First, middle, last notes
                    if random.random() > 0.4:
                        melody_note = root_note + fragment[idx] + 12
                        if is_valid_note(melody_note):
                            entry_time = time + (idx * 0.6)
                            note_length = (2.0 + random.uniform(0, 1.0)) * fade_factor
                            midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol)
    
    # Create output directory
    os.makedirs("output/ambient_remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_big_country_ambient(bpm=32, length_minutes=5.0):
    """Generate a 32 BPM ambient reinterpretation of 'In A Big Country'"""
    
    try:
        # Using lower A for more depth in ambient context
        root_note = 45  # A2
        key_name = 'A'
        
        now = datetime.now()
        filename = f"output/ambient_remixes/BIG_COUNTRY_AMBIENT_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_big_country_ambient(filename, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created Big Country ambient reinterpretation in {key_name} at {bpm} BPM")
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
    print("Starting Big Country ambient reinterpretation generation...")
    filename = generate_big_country_ambient(bpm=32, length_minutes=5.0)
    if filename:
        print(f"Ambient track created successfully: {filename}")
    else:
        print("Failed to create ambient track.")