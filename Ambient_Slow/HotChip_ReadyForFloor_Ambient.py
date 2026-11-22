from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_ready_for_floor_ambient(output_file: str, length_minutes: float = 4.0, root_note: int = 47):
    """
    Create a 32 BPM ambient reinterpretation of "Ready for the Floor" by Hot Chip.
    
    Features ambient elements but retains more original Hot Chip characteristics:
    - Slow, meditative tempo at 32 BPM
    - Extended chord progressions spanning multiple bars
    - Drone elements replacing percussion
    - Clear melodic references to the original themes
    - Electronic textures that echo Hot Chip's distinctive sound
    
    Root note 47 = B2 (Similar to original key but in a lower register for depth)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = 32  # Slow ambient tempo
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping for ambient feel
    # but keeping some electronic character from Hot Chip
    midi.addProgramChange(0, 0, 0, 9)     # Track 0: Melodic elements (Device ch 1) - Glockenspiel
    midi.addProgramChange(1, 1, 0, 16)    # Track 1: Bass drone (Device ch 2) - Hammond Organ
    midi.addProgramChange(2, 2, 0, 5)     # Track 2: Pads/Texture (Device ch 3) - Electric Piano
    midi.addProgramChange(3, 3, 0, 19)    # Track 3: Drone Elements (Device ch 4) - Church Organ
    
    # Calculate total bars
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {tempo} BPM...")
    
    # Chord progression directly from Ready for the Floor but with jazz extensions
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
    
    # Original melody fragments from Ready for the Floor - preserved more intact
    main_melody = [
        0, 2, 4, 7, 9, 7, 4, 2,
        0, 2, 4, 7, 9, 11, 7, 4
    ]
    
    secondary_melody = [
        4, 7, 9, 11, 12, 11, 9, 7,
        4, 7, 9, 11, 12, 9, 7, 4
    ]
    
    # Song structure reimagined for ambient flow
    sections = {
        "opening": (0.0, 0.15),      # Gradual unfolding
        "theme1": (0.15, 0.30),      # First melodic theme
        "expansion": (0.30, 0.45),   # Growth and development
        "deepening": (0.45, 0.65),   # Richest textures
        "theme2": (0.65, 0.80),      # Second melodic theme
        "return": (0.80, 0.95),      # Return to original theme
        "dissolution": (0.95, 1.0)   # Gradual fade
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
        
        # Extended chord progressions - 5 bars per chord for ambient feel
        # but slightly faster changes than typical ambient to retain more Hot Chip character
        chord_index = (bar // 5) % len(chord_progression)
        current_chord = chord_progression[chord_index]
        current_drone = drone_progression[chord_index]
        
        # DRONE ELEMENTS - Track 3 - replacing percussion with ambient textures
        if bar % 5 == 0:  # Start a new drone layer with each chord change
            drone_vol = get_vol(position, 40, 70)
            
            # Root note drone
            drone_note = root_note + current_drone[0] - 12  # Root, one octave down
            if 0 <= drone_note <= 127:
                # Long sustained drone
                drone_length = 20.0  # 5 bars
                midi.addNote(3, 3, drone_note, time, drone_length, drone_vol)
            
            # Fifth above root
            fifth_note = root_note + current_drone[1] - 12
            if 0 <= fifth_note <= 127:
                # Slightly offset entry for texture
                midi.addNote(3, 3, fifth_note, time + 0.5, 19.5, drone_vol - 10)
            
            # Add seventh for Hot Chip's modern electronic feel
            seventh_note = root_note + current_drone[2] - 24  # Two octaves down for depth
            if 0 <= seventh_note <= 127:
                midi.addNote(3, 3, seventh_note, time + 1.0, 19.0, drone_vol - 15)
        
        # Add drone variations that pulse slightly - a subtle nod to Hot Chip's electronic rhythm
        if bar % 5 >= 2 and section not in ["opening", "dissolution"]:
            variation_vol = get_vol(position, 35, 60)
            
            # Rhythmic pulse in higher register
            for pulse in range(2):
                # Select from chord tones
                tone_idx = random.randint(0, len(current_chord)-1)
                var_note = root_note + current_chord[tone_idx] + 12  # Up an octave
                if 0 <= var_note <= 127:
                    # Add slight rhythmic element but still ambient-appropriate
                    entry_time = time + (pulse * 2.0) + random.uniform(0, 0.5)
                    note_length = 1.5 + random.uniform(0, 1.0)
                    note_vol = variation_vol - random.randint(5, 15)
                    midi.addNote(3, 3, var_note, entry_time, note_length, note_vol)
        
        # PADS/TEXTURE - Track 2 - atmospheric electric piano pads
        if bar % 5 == 0:  # New pad chord with each harmony change
            pad_vol = get_vol(position, 50, 75)
            
            # Different handling per section
            if section == "opening":
                # Sparse, evolving texture
                for note_idx, note in enumerate(current_chord[:3]):  # First three notes
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        # Gradual entries
                        entry_offset = note_idx * 1.0
                        note_length = 19.0 - entry_offset
                        note_vol = safe_vol(pad_vol - (note_idx * 8))
                        midi.addNote(2, 2, pad_note, time + entry_offset, note_length, note_vol)
            
            elif section in ["theme1", "expansion"]:
                # Fuller texture developing
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        # Electronic-inspired timing variations - subtle nod to Hot Chip
                        entry_offset = note_idx * 0.5
                        note_length = 19.5 - entry_offset
                        note_vol = safe_vol(pad_vol - (note_idx * 6))
                        midi.addNote(2, 2, pad_note, time + entry_offset, note_length, note_vol)
            
            elif section == "deepening":
                # Richest harmonic texture
                for note_idx, note in enumerate(current_chord):
                    # Main note
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 4))
                        midi.addNote(2, 2, pad_note, time, 20.0, note_vol)
                    
                    # Some upper octave doubling - more electronic character
                    if note_idx < 2:  # Root and third doubled
                        upper_pad = pad_note + 12
                        if 0 <= upper_pad <= 127:
                            upper_vol = safe_vol(pad_vol - 15 - (note_idx * 5))
                            midi.addNote(2, 2, upper_pad, time + 1.5, 18.0, upper_vol)
            
            elif section in ["theme2", "return"]:
                # More defined harmony to support melody
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        # Less random variation - clearer harmony for melody
                        entry_offset = note_idx * 0.4
                        note_length = 19.5 - entry_offset
                        note_vol = safe_vol(pad_vol - (note_idx * 5))
                        midi.addNote(2, 2, pad_note, time + entry_offset, note_length, note_vol)
            
            elif section == "dissolution":
                # Gradually dissolving texture
                fade_factor = 1.0 - ((position - 0.95) / 0.05)
                pad_vol = safe_vol(int(pad_vol * fade_factor))
                
                # Reduced chord
                for note_idx, note in enumerate(current_chord[:3]):  # Reduced voicing
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 7))
                        note_length = 20.0 * fade_factor  # Shortening as we fade
                        midi.addNote(2, 2, pad_note, time, note_length, note_vol)
        
        # Add subtle chord variations mid-phrase for texture
        if bar % 5 == 2 and section not in ["opening", "dissolution"]:
            pad_vol = get_vol(position, 40, 65)
            
            # Add inversions or altered voicings
            for note_idx in [1, 3]:  # Third and seventh
                if note_idx < len(current_chord):
                    color_note = root_note + current_chord[note_idx] + random.choice([0, 12])
                    if 0 <= color_note <= 127:
                        midi.addNote(2, 2, color_note, time + random.uniform(0, 1.0), 
                                     6.0 + random.uniform(0, 2.0), pad_vol - random.randint(5, 15))
        
        # BASS DRONE - Track 1 - Hammond organ for warmer bass character
        if bar % 5 == 0:  # New bass with each chord change
            bass_vol = get_vol(position, 55, 80)
            
            # Main bass note
            bass_note = root_note + current_chord[0] - 24  # Root, two octaves down
            if 0 <= bass_note <= 127:
                # Sustained throughout chord
                midi.addNote(1, 1, bass_note, time, 20.0, bass_vol)
            
            # Add fifth for harmonic support, slightly delayed
            if section != "opening":
                fifth_note = root_note + current_chord[2] - 24  # Fifth, two octaves down
                if 0 <= fifth_note <= 127:
                    midi.addNote(1, 1, fifth_note, time + 1.5, 18.0, bass_vol - 15)
        
        # Add subtle bass movement - a very slowed-down version of Hot Chip's bassline approach
        if bar % 5 == 3 and section not in ["opening"]:
            bass_vol = get_vol(position, 45, 70)
            
            # Use a similar bass movement pattern to the original but at ambient pace
            if section in ["theme1", "return"]:
                # Movement to the fourth (from original bass pattern)
                bass_note = root_note + current_chord[0] - 12 + 5
            else:
                # Movement to the fifth (from original bassline)
                bass_note = root_note + current_chord[0] - 12 + 7
                
            if 0 <= bass_note <= 127:
                midi.addNote(1, 1, bass_note, time, 4.0, bass_vol - 8)
        
        # MELODIC ELEMENTS - Track 0 - clearer references to original Hot Chip melody
        # Using glockenspiel for a more distinct, crystalline sound that cuts through ambient texture
        
        # Different melodic handling per section
        if section == "opening":
            # Sparse, foretelling hints of the melody
            if bar % 10 == 7:  # Occasional glimpses only
                melody_vol = get_vol(position * 3, 40, 60)
                
                # Just a couple notes from main hook
                for idx in [0, 7]:  # First and hook peak notes
                    melody_note = root_note + main_melody[idx] + 12
                    if 0 <= melody_note <= 127:
                        entry_time = time + idx * 0.5
                        note_length = 1.5 + random.uniform(0, 1.0)
                        midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol)
        
        elif section == "theme1":
            # First clear statement of Hook Chip's melody but in ambient style
            if bar % 5 == 1 or bar % 5 == 3:  # Strategic placements
                melody_vol = get_vol(position, 50, 70)
                
                # Use main_melody from original - first half
                start_idx = 0 if bar % 5 == 1 else 8  # First or second phrase
                for offset, idx in enumerate(range(start_idx, start_idx + 8, 2)):  # Skip every other note for space
                    if idx < len(main_melody):
                        melody_note = root_note + main_melody[idx] + 12
                        if 0 <= melody_note <= 127:
                            # Stretched out timing for ambient feel, but preserving melodic contour
                            entry_time = time + (offset * 0.8)
                            note_length = 1.0 + random.uniform(0, 0.5)
                            note_vol = safe_vol(melody_vol - random.randint(0, 10))
                            midi.addNote(0, 0, melody_note, entry_time, note_length, note_vol)
        
        elif section == "expansion":
            # Developing the melody with more harmonic support
            if bar % 5 >= 1:  # Throughout most of the section
                melody_vol = get_vol(position, 55, 75)
                
                # Use fragments but more continuously
                fragment_idx = bar % 2  # Alternate between fragments
                start_idx = fragment_idx * 8
                
                for offset, idx in enumerate(range(start_idx, start_idx + 8, 2)):
                    if idx < len(main_melody):
                        melody_note = root_note + main_melody[idx] + 12
                        if 0 <= melody_note <= 127:
                            entry_time = time + (offset * 0.7) + random.uniform(0, 0.2)
                            note_length = 1.0 + random.uniform(0, 0.8)
                            note_vol = safe_vol(melody_vol - random.randint(0, 12))
                            midi.addNote(0, 0, melody_note, entry_time, note_length, note_vol)
                
                # Add occasional harmony notes
                if bar % 5 == 3 and random.random() > 0.5:
                    harmony_idx = random.randint(0, 7)
                    harm_note = root_note + main_melody[harmony_idx] + 24  # Up an octave
                    if 0 <= harm_note <= 127:
                        midi.addNote(0, 0, harm_note, time + 2.0, 1.5, melody_vol - 20)
        
        elif section == "deepening":
            # Most developed melodic section
            if bar % 5 <= 3:  # First part of each chord
                melody_vol = get_vol(position, 60, 80)
                
                # Clearer Hot Chip melody reference - use both original melodies
                current_melody = main_melody if bar % 10 < 5 else secondary_melody
                for idx, note in enumerate(current_melody):
                    if idx % 2 == 0:  # Still spaced out for ambient feel
                        melody_note = root_note + note + 12
                        if 0 <= melody_note <= 127:
                            # More precise rhythmic placement but still spacious
                            entry_time = time + (idx * 0.3)
                            note_length = 0.8 + random.uniform(0, 0.4)
                            midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol - (idx % 8) * 2)
                
                # Add occasional higher octave doubling - referencing Hot Chip's synth sounds
                if bar % 5 == 2:
                    for high_idx in [0, 4, 7]:  # Key melody notes
                        octave_note = root_note + current_melody[high_idx] + 24
                        if 0 <= octave_note <= 127:
                            entry_time = time + high_idx * 0.3
                            midi.addNote(0, 0, octave_note, entry_time, 0.6, melody_vol - 15)
        
        elif section == "theme2":
            # Second thematic area - focusing on secondary melody
            if bar % 5 >= 1:
                melody_vol = get_vol(position, 55, 75)
                
                # Use secondary melody from original
                for idx, note in enumerate(secondary_melody):
                    if idx % 3 == 0:  # Even more spacious for contrast
                        melody_note = root_note + note + 12
                        if 0 <= melody_note <= 127:
                            entry_time = time + (idx * 0.25) + random.uniform(0, 0.2)
                            note_length = 1.2 + random.uniform(0, 0.6)
                            note_vol = safe_vol(melody_vol - random.randint(0, 10))
                            midi.addNote(0, 0, melody_note, entry_time, note_length, note_vol)
                
                # Occasional harmonic touches
                if bar % 5 == 3:
                    idx1, idx2 = random.sample(range(8), 2)
                    for idx in [idx1, idx2]:
                        harmony_note = root_note + secondary_melody[idx] + random.choice([0, 12])
                        if 0 <= harmony_note <= 127:
                            entry_time = time + 2.0 + random.uniform(0, 1.0)
                            midi.addNote(0, 0, harmony_note, entry_time, 1.0, melody_vol - 20)
        
        elif section == "return":
            # Final statement of main theme - most clearly referencing Hot Chip
            if bar % 5 <= 3:
                melody_vol = get_vol(position, 55, 75)
                
                # Clear but ambient interpretation of main riff
                for idx, note in enumerate(main_melody):
                    if idx % 2 == 0:  # Still spaced for ambient
                        melody_note = root_note + note + 12
                        if 0 <= melody_note <= 127:
                            # More precise rhythm but still ambient
                            entry_time = time + (idx * 0.25)
                            note_length = 0.9 + random.uniform(0, 0.3)
                            midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol)
                
                # Add distinctive hook octave doubling for Hot Chip reference
                if bar % 5 == 2:
                    # Key hook notes doubled
                    for high_idx in [4, 7, 11]:  # Climax part of hook
                        if high_idx < len(main_melody):
                            octave_note = root_note + main_melody[high_idx] + 24
                            if 0 <= octave_note <= 127:
                                midi.addNote(0, 0, octave_note, time + 1.5 + (high_idx * 0.2), 0.7, melody_vol - 12)
        
        elif section == "dissolution":
            # Final fade
            if bar % 2 == 0:
                fade_factor = 1.0 - ((position - 0.95) / 0.05)
                melody_vol = safe_vol(int(get_vol(position, 40, 60) * fade_factor))
                
                # Just the key hook notes
                for idx in [0, 4, 7]:
                    melody_note = root_note + main_melody[idx] + 12
                    if 0 <= melody_note <= 127:
                        note_length = (1.0 + random.uniform(0, 0.5)) * fade_factor
                        midi.addNote(0, 0, melody_note, time + idx * 0.5, note_length, melody_vol)
    
    # Create output directory
    os.makedirs("output/ambient_remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_ready_ambient_remix(bpm=32, length_minutes=4.0):
    """Generate a 32 BPM ambient reinterpretation of 'Ready for the Floor' with more Hot Chip character"""
    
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