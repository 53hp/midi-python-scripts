from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_ready_for_floor_ambient(output_file: str, length_minutes: float = 4.0, root_note: int = 47):
    """
    Create a 32 BPM ambient reinterpretation of "Ready for the Floor" by Hot Chip.
    
    Features ambient elements:
    - Slow, meditative tempo at 32 BPM
    - Extended chord progressions spanning multiple bars
    - Drone elements replacing percussion
    - Subtle melodic references to the original theme
    - Spacious, atmospheric textures
    
    Root note 47 = B2 (Similar to original key but in a lower register for depth)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = 32  # Slow ambient tempo
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping for ambient feel
    midi.addProgramChange(0, 0, 0, 18)    # Track 0: Melodic elements (Device ch 1) - Rock Organ
    midi.addProgramChange(1, 1, 0, 14)    # Track 1: Bass drone (Device ch 2) - Tubular Bells
    midi.addProgramChange(2, 2, 0, 5)     # Track 2: Pads/Texture (Device ch 3) - Electric Piano
    midi.addProgramChange(3, 3, 0, 11)    # Track 3: Drone Elements (Device ch 4) - Vibraphone
    
    # Calculate total bars
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {tempo} BPM...")
    
    # Extended chord progression - based on Ready for the Floor but with jazz extensions
    chord_progression = [
        [0, 4, 7, 11],     # Bmaj7 (B, D#, F#, A#)
        [7, 11, 14, 17],   # F#maj7 (F#, A#, C#, E#)
        [9, 12, 16, 19],   # G#m7 (G#, B, D#, F#)
        [4, 8, 11, 16]     # Emaj7 (E, G#, B, D#)
    ]
    
    # Simplified voicings for drones
    drone_progression = [
        [0, 7, 16],     # B, F#, A# (Root, 5th, 7th)
        [7, 14, 23],    # F#, C#, E# (Root, 5th, 7th)
        [9, 16, 19],    # G#, D#, F# (Root, 5th, 7th)
        [4, 11, 20]     # E, B, D# (Root, 5th, 7th)
    ]
    
    # Fragments based on Ready for the Floor's melodic themes
    melodic_fragments = [
        [0, 2, 4, 7, 9, 7, 4, 2],
        [4, 7, 9, 11, 12, 11, 9, 7],
        [7, 9, 12, 14, 12, 9, 7, 4],
        [4, 7, 9, 12, 9, 7, 4, 0]
    ]
    
    # Song structure reimagined for ambient flow
    sections = {
        "opening": (0.0, 0.15),      # Gradual unfolding
        "expansion": (0.15, 0.30),   # First textural field
        "floating": (0.30, 0.45),    # Subtle melodic elements
        "deepening": (0.45, 0.65),   # Richest textures
        "reflection": (0.65, 0.80),  # Spacious, contemplative
        "resolution": (0.80, 0.95),  # Return to theme
        "fading": (0.95, 1.0)        # Gradual dissolution
    }
    
    def get_section(pos):
        """Determine which section the current position is in"""
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "fading"
    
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
        
        # Extended chord progressions - 6 bars per chord for ambient feel
        chord_index = (bar // 6) % len(chord_progression)
        current_chord = chord_progression[chord_index]
        current_drone = drone_progression[chord_index]
        
        # DRONE ELEMENTS - Track 3 - replacing percussion with ambient textures
        if bar % 6 == 0:  # Start a new drone layer with each chord change
            drone_vol = get_vol(position, 40, 70)
            
            # Root note drone
            drone_note = root_note + current_drone[0] - 12  # Root, one octave down
            if 0 <= drone_note <= 127:
                # Long sustained drone
                drone_length = 24.0  # 6 bars
                midi.addNote(3, 3, drone_note, time, drone_length, drone_vol)
            
            # Fifth above root
            fifth_note = root_note + current_drone[1] - 12
            if 0 <= fifth_note <= 127:
                # Slightly offset entry for texture
                midi.addNote(3, 3, fifth_note, time + 0.5, 23.5, drone_vol - 10)
                
            # Seventh for harmonic color
            if section not in ["opening", "fading"]:
                seventh_note = root_note + current_drone[2] - 24  # Two octaves down for depth
                if 0 <= seventh_note <= 127:
                    midi.addNote(3, 3, seventh_note, time + 1.0, 22.0, drone_vol - 15)
        
        # Add drone variations
        if bar % 3 == 1 and section not in ["opening", "fading"]:
            variation_vol = get_vol(position, 35, 60)
            
            # Add moving tones in higher register
            for interval in [12, 19, 24]:  # Octave, octave+fifth, two octaves
                if random.random() > 0.4:
                    var_note = root_note + current_chord[random.randint(0, len(current_chord)-1)] + interval
                    if 0 <= var_note <= 127:
                        # Random timing and duration for organic feel
                        entry_time = time + random.uniform(0, 2)
                        note_length = 4.0 + random.uniform(0, 4)
                        note_vol = variation_vol - interval//3  # Quieter at higher octaves
                        midi.addNote(3, 3, var_note, entry_time, note_length, note_vol)
        
        # PADS/TEXTURE - Track 2 - atmospheric pads
        if bar % 6 == 0:  # New pad chord with each harmony change
            pad_vol = get_vol(position, 50, 75)
            
            # Different handling per section
            if section == "opening":
                # Sparse, evolving texture
                for note_idx, note in enumerate(current_chord[:2]):  # Just root and third initially
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        # Gradual entries
                        entry_offset = note_idx * 1.0
                        note_length = 22.0 - entry_offset
                        note_vol = safe_vol(pad_vol - (note_idx * 8))
                        midi.addNote(2, 2, pad_note, time + entry_offset, note_length, note_vol)
            
            elif section in ["expansion", "floating"]:
                # Fuller texture developing
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        # Slight timing variations
                        entry_offset = note_idx * 0.5
                        note_length = 23.0 - entry_offset
                        note_vol = safe_vol(pad_vol - (note_idx * 6))
                        midi.addNote(2, 2, pad_note, time + entry_offset, note_length, note_vol)
            
            elif section == "deepening":
                # Richest harmonic texture
                for note_idx, note in enumerate(current_chord):
                    # Main note
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 4))
                        midi.addNote(2, 2, pad_note, time, 24.0, note_vol)
                    
                    # Some upper octave doubling
                    if note_idx < 2:  # Root and third doubled
                        upper_pad = pad_note + 12
                        if 0 <= upper_pad <= 127:
                            upper_vol = safe_vol(pad_vol - 15 - (note_idx * 5))
                            midi.addNote(2, 2, upper_pad, time + 2.0, 21.0, upper_vol)
            
            elif section in ["reflection", "resolution"]:
                # More spacious, contemplative texture
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        # More variation in timing
                        entry_offset = note_idx * (1.0 + random.uniform(0, 0.5))
                        note_length = 22.0 - entry_offset
                        note_vol = safe_vol(pad_vol - (note_idx * 5))
                        midi.addNote(2, 2, pad_note, time + entry_offset, note_length, note_vol)
            
            elif section == "fading":
                # Gradually dissolving texture
                fade_factor = 1.0 - ((position - 0.95) / 0.05)
                pad_vol = safe_vol(int(pad_vol * fade_factor))
                
                # Reduced chord
                for note_idx, note in enumerate(current_chord[:3]):  # Reduced voicing
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 7))
                        note_length = 24.0 * fade_factor  # Shortening as we fade
                        midi.addNote(2, 2, pad_note, time, note_length, note_vol)
        
        # Add textural variations
        if bar % 6 == 3 and section not in ["opening", "fading"]:
            pad_vol = get_vol(position, 40, 65)
            # Add some color tones
            color_note = root_note + current_chord[random.randint(0, len(current_chord)-1)] + 12
            if 0 <= color_note <= 127:
                midi.addNote(2, 2, color_note, time + random.uniform(0, 1), 
                            8.0 + random.uniform(0, 4), pad_vol - random.randint(5, 15))
        
        # BASS DRONE - Track 1 - sustained harmonic foundation
        if bar % 6 == 0:  # New bass with each chord change
            bass_vol = get_vol(position, 55, 80)
            
            # Main bass note
            bass_note = root_note + current_chord[0] - 24  # Root, two octaves down
            if 0 <= bass_note <= 127:
                # Sustained throughout chord
                midi.addNote(1, 1, bass_note, time, 24.0, bass_vol)
            
            # Add fifth for harmonic support, slightly delayed
            if section != "opening":
                fifth_note = root_note + current_chord[2] - 24  # Fifth, two octaves down
                if 0 <= fifth_note <= 127:
                    midi.addNote(1, 1, fifth_note, time + 2.0, 22.0, bass_vol - 15)
        
        # Add bass movement halfway through chord
        if bar % 6 == 3 and section not in ["opening"]:
            bass_vol = get_vol(position, 45, 70)
            
            # Move to another chord tone
            move_idx = 1 if section == "floating" else (3 if section == "deepening" else 2)
            movement_note = root_note + current_chord[move_idx % len(current_chord)] - 12
            if 0 <= movement_note <= 127:
                midi.addNote(1, 1, movement_note, time, 6.0, bass_vol - 5)
        
        # MELODIC ELEMENTS - Track 0 - subtle references to original theme
        # Different melodic handling per section
        if section == "opening":
            # Very sparse hints
            if bar % 12 == 9:  # Occasional hints only
                melody_vol = get_vol(position * 3, 40, 60)
                
                # Just a few notes from the main melody
                for idx in [0, 4]:  # First, middle
                    melody_note = root_note + melodic_fragments[0][idx]
                    if 0 <= melody_note <= 127:
                        entry_time = time + idx * 0.75
                        note_length = 2.0 + random.uniform(0, 1.0)
                        midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol)
        
        elif section == "expansion":
            # Emerging melodic elements
            if bar % 6 >= 3:  # Second half of each chord
                melody_vol = get_vol(position, 45, 65)
                
                # Fragments of melody
                fragment = melodic_fragments[chord_index]
                for idx in [0, 2, 5]:  # Sparse selection
                    if random.random() > 0.3:
                        melody_note = root_note + fragment[idx]
                        if 0 <= melody_note <= 127:
                            entry_time = time + (idx * 0.5) + random.uniform(0, 0.5)
                            note_length = 1.5 + random.uniform(0, 1.0)
                            midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol)
        
        elif section == "floating":
            # More defined but still spacious melody
            if bar % 3 == 1:  # Specific bars for melodic focus
                melody_vol = get_vol(position, 50, 70)
                
                fragment = melodic_fragments[chord_index]
                # More notes but still spaced
                for idx in range(0, len(fragment), 2):
                    if random.random() > 0.25:
                        melody_note = root_note + fragment[idx]
                        if 0 <= melody_note <= 127:
                            entry_time = time + (idx * 0.4) + random.uniform(0, 0.3)
                            note_length = 1.2 + random.uniform(0, 0.8)
                            midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol)
        
        elif section == "deepening":
            # Most melodically developed section
            if bar % 6 >= 2:  # Last 2/3 of each chord
                melody_vol = get_vol(position, 55, 75)
                
                fragment = melodic_fragments[chord_index]
                # Fuller melodic statements
                for idx, note in enumerate(fragment):
                    if random.random() > 0.2:
                        melody_note = root_note + note
                        if 0 <= melody_note <= 127:
                            entry_time = time + (idx * 0.35) + random.uniform(0, 0.2)
                            note_length = 1.0 + random.uniform(0, 0.7)
                            note_vol = safe_vol(melody_vol - random.randint(0, 10))
                            midi.addNote(0, 0, melody_note, entry_time, note_length, note_vol)
                
                # Occasional higher register echoes
                if bar % 6 == 5 and random.random() > 0.5:
                    high_idx = random.randint(0, len(fragment)-1)
                    high_note = root_note + fragment[high_idx] + 12
                    if 0 <= high_note <= 127:
                        midi.addNote(0, 0, high_note, time + 2.0, 2.0, melody_vol - 15)
        
        elif section == "reflection":
            # More sparse, reflective melodic elements
            if bar % 6 == 2 or bar % 6 == 5:  # Specific points
                melody_vol = get_vol(position, 45, 65)
                
                fragment = melodic_fragments[chord_index]
                # Widely spaced notes
                for idx in [0, 3, 6]:
                    if random.random() > 0.3:
                        melody_note = root_note + fragment[idx]
                        if 0 <= melody_note <= 127:
                            entry_time = time + (idx * 0.6) + random.uniform(0, 0.4)
                            note_length = 1.8 + random.uniform(0, 1.2)
                            midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol)
        
        elif section == "resolution":
            # Return to thematic elements
            if bar % 6 >= 3:  # Second half of each chord
                melody_vol = get_vol(position, 50, 70)
                
                fragment = melodic_fragments[chord_index]
                # Clear but spacious statements of main themes
                for idx in range(0, len(fragment), 2):
                    melody_note = root_note + fragment[idx]
                    if 0 <= melody_note <= 127:
                        entry_time = time + (idx * 0.5)
                        note_length = 1.5 + random.uniform(0, 0.5)
                        midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol)
        
        elif section == "fading":
            # Final dissolution
            if bar % 3 == 0:
                fade_factor = 1.0 - ((position - 0.95) / 0.05)
                melody_vol = safe_vol(int(get_vol(position, 40, 60) * fade_factor))
                
                # Just root and fifth
                root_note_melody = root_note + current_chord[0]
                fifth_note_melody = root_note + current_chord[2]
                
                if 0 <= root_note_melody <= 127:
                    midi.addNote(0, 0, root_note_melody, time, 3.0 * fade_factor, melody_vol)
                if 0 <= fifth_note_melody <= 127:
                    midi.addNote(0, 0, fifth_note_melody, time + 1.5, 1.5 * fade_factor, melody_vol - 10)
    
    # Create output directory
    os.makedirs("output/ambient_remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_ready_ambient_remix(bpm=32, length_minutes=4.0):
    """Generate a 32 BPM ambient reinterpretation of 'Ready for the Floor'"""
    
    try:
        # Using lower B for more ambient depth
        root_note = 47  # B2
        key_name = 'B'
        
        now = datetime.now()
        filename = f"output/ambient_remixes/READY_FOR_THE_FLOOR_AMBIENT_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_ready_for_floor_ambient(filename, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created Ready for the Floor ambient reinterpretation in {key_name} at {bpm} BPM")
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
    print("Starting Ready for the Floor ambient reinterpretation generation...")
    filename = generate_ready_ambient_remix(bpm=32, length_minutes=4.0)
    if filename:
        print(f"Ambient track created successfully: {filename}")
    else:
        print("Failed to create ambient track.")