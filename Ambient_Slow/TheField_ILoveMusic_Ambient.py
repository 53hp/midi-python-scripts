from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_field_ambient_remix(output_file: str, bpm: int = 32, length_minutes: float = 5.0, root_note: int = 45):
    """
    Create an ambient reinterpretation of "I Love Music" inspired by The Field's approach.
    
    Features ambient elements while honoring The Field's aesthetic:
    - Slow, meditative pace at 32 BPM
    - Extended, hypnotic loops with very subtle micro-variations
    - Long, sustained chords and tones
    - Gradual evolutions over extended time
    - Drone elements instead of percussion
    - Spacious atmosphere with implied reverb
    
    Root note 45 = A2 (Lower register of original key for depth)
    BPM set to 32 for ambient character
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping for ambient feel
    midi.addProgramChange(0, 0, 0, 11)    # Track 0: Looped elements (Device ch 1) - Vibraphone
    midi.addProgramChange(1, 1, 0, 14)    # Track 1: Bass drone (Device ch 2) - Tubular Bells
    midi.addProgramChange(2, 2, 0, 19)    # Track 2: Atmosphere (Device ch 3) - Church Organ
    midi.addProgramChange(3, 3, 0, 17)    # Track 3: Drone Elements (Device ch 4) - Drawbar Organ
    
    # Calculate total bars for track length
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # I Love Music chord progression (simplified)
    chord_progression = [
        [0, 4, 7, 11],      # Amaj7 (A, C#, E, G#)
        [5, 9, 12, 16],     # Dmaj7 (D, F#, A, C#)
        [-5, -1, 2, 7],     # E7 (E, G#, B, D)
        [0, 4, 7, 11]       # Amaj7 (A, C#, E, G#)
    ]
    
    # Drone chord voicings - simplified for drone textures
    drone_voicings = [
        [0, 7, 16],         # A, E, G# (root, fifth, seventh)
        [5, 12, 21],        # D, A, C# (root, fifth, seventh)
        [-5, 2, 7],         # E, B, D (root, fifth, seventh)
        [0, 7, 16]          # A, E, G# (root, fifth, seventh)
    ]
    
    # The Field-style melodic loops - preserved but will be played much slower
    sample_loop1 = [
        0, 2, 4, 7, 9, 7, 4, 2,
        0, 2, 4, 7, 9, 7, 4, 2
    ]
    
    # Secondary loop for layering
    sample_loop2 = [
        7, 9, 11, 12, 11, 9, 7, 4,
        7, 9, 11, 12, 11, 9, 7, 4
    ]
    
    # Micro-variation patterns - determine when tiny changes occur
    micro_variation_pattern = [
        0, 0, 0, 1, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, 1, 0
    ]
    
    # Structure - ambient interpretation of The Field's approach
    sections = {
        "emergence": (0.0, 0.10),      # Gradual introduction
        "expansion": (0.10, 0.25),     # First loop development
        "flowering": (0.25, 0.45),     # First extended texture
        "transition": (0.45, 0.55),    # Gradual transformation
        "deepening": (0.55, 0.75),     # Second texture development
        "plateau": (0.75, 0.90),       # Richest textural density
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
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_section(position)
        
        # Log progress every 10 bars
        if bar % 10 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Extended chord progressions - 12 bars per chord for ambient depth
        chord_index = (bar // 12) % len(chord_progression)
        current_chord = chord_progression[chord_index]
        current_drone = drone_voicings[chord_index]
        
        # DRONE ELEMENTS - Track 3 - replacing percussion with drone textures
        if bar % 12 == 0:  # Start new drone with each chord change
            drone_vol = get_vol(position, 45, 70)
            
            # Root note drone
            drone_note = root_note + current_drone[0] - 12  # Lower octave for depth
            if 0 <= drone_note <= 127:
                # Very long drone notes
                drone_length = 48.0  # 12 bars duration
                midi.addNote(3, 3, drone_note, time, drone_length, drone_vol)
            
            # Fifth above root - fundamental drone interval
            fifth_note = root_note + current_drone[1] - 12
            if 0 <= fifth_note <= 127:
                # Slightly delayed entry for texture
                midi.addNote(3, 3, fifth_note, time + 0.5, 47.5, drone_vol - 8)
        
        # Add drone variations - inspired by The Field's subtle changes
        if bar % 6 == 3 and section not in ["emergence", "dissolution"]:
            variation_vol = get_vol(position, 40, 65)
            
            # Higher register drone pulses
            tone_note = root_note + current_drone[2]  # Seventh, normal register
            if 0 <= tone_note <= 127:
                # Staggered entry
                midi.addNote(3, 3, tone_note, time + random.uniform(0, 2.0), 
                             12.0 + random.uniform(0, 4.0), variation_vol - 10)
        
        # ATMOSPHERIC PADS - Track 2 - sustained harmonic backdrop
        if bar % 12 == 0:  # Sync with chord changes
            pad_vol = get_vol(position, 50, 70)
            
            # Different pad textures per section
            if section == "emergence":
                # Minimal texture
                for note_idx, note in enumerate(current_chord[:2]):  # Just root and third
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 7))
                        midi.addNote(2, 2, pad_note, time, 48.0, note_vol)
            
            elif section in ["expansion", "flowering"]:
                # Developing texture
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        # Staggered entries - The Field often uses gradual fades
                        entry_offset = note_idx * 2.0
                        note_length = 46.0 - entry_offset
                        note_vol = safe_vol(pad_vol - (note_idx * 5))
                        midi.addNote(2, 2, pad_note, time + entry_offset, note_length, note_vol)
            
            elif section in ["transition", "deepening"]:
                # Fuller harmonies
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 4))
                        midi.addNote(2, 2, pad_note, time, 48.0, note_vol)
                    
                    # Add octave variation for one note - inspired by The Field's octave shifts
                    if note_idx == 1:  # Add octave to the third
                        upper_note = pad_note + 12
                        if 0 <= upper_note <= 127:
                            midi.addNote(2, 2, upper_note, time + 4.0, 44.0, note_vol - 12)
            
            elif section == "plateau":
                # Richest texture
                for note_idx, note in enumerate(current_chord):
                    # Base note
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 3))
                        midi.addNote(2, 2, pad_note, time, 48.0, note_vol)
                    
                    # Octave doubling for selected notes
                    if note_idx < 2:
                        upper_note = pad_note + 12
                        if 0 <= upper_note <= 127:
                            midi.addNote(2, 2, upper_note, time + 2.0, 46.0, note_vol - 10)
            
            elif section == "dissolution":
                # Fading texture
                fade_factor = 1.0 - ((position - 0.90) / 0.10)
                pad_vol = safe_vol(int(pad_vol * fade_factor))
                
                for note_idx, note in enumerate(current_chord[:3]):  # Reduced voicing
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 6))
                        note_length = 48.0 * fade_factor
                        midi.addNote(2, 2, pad_note, time, note_length, note_vol)
        
        # BASS DRONE - Track 1 - sustained foundation
        if bar % 12 == 0:  # New bass with each chord
            bass_vol = get_vol(position, 55, 75)
            
            # Main bass note - root
            bass_note = root_note + current_chord[0] - 24  # Two octaves down
            if 0 <= bass_note <= 127:
                midi.addNote(1, 1, bass_note, time, 48.0, bass_vol)
            
            # Add fifth for support
            fifth_note = root_note + current_chord[2] - 24  # Fifth, two octaves down
            if 0 <= fifth_note <= 127:
                midi.addNote(1, 1, fifth_note, time + 4.0, 44.0, bass_vol - 12)
        
        # Add minimal bass movement - vaguely reminiscent of The Field's bass progression
        if bar % 12 == 6 and section not in ["emergence"]:
            bass_vol = get_vol(position, 50, 70)
            
            # Move to another chord tone
            move_note = root_note + current_chord[1] - 12  # Third, one octave down
            if 0 <= move_note <= 127:
                midi.addNote(1, 1, move_note, time, 6.0, bass_vol)
        
        # MELODIC LOOPS - Track 0 - The Field's signature loops at ambient pace
        # These elements need to be spread out much more for the ambient tempo
        
        # Choose the appropriate loop for the section
        current_loop = sample_loop1 if section in ["emergence", "expansion", "flowering", "transition"] else sample_loop2
        
        # Different handling per section
        if section == "emergence":
            # Very sparse hints only
            if bar % 6 == 3:
                melody_vol = get_vol(position * 3, 45, 65)
                
                # Just a couple key loop notes
                for idx in [0, 4]:  # First and fifth notes only
                    loop_note = root_note + current_loop[idx] + 12  # Up an octave
                    if 0 <= loop_note <= 127:
                        entry_time = time + idx * 0.5
                        note_length = 1.5 + random.uniform(0, 1.0)
                        midi.addNote(0, 0, loop_note, entry_time, note_length, melody_vol)
        
        elif section in ["expansion", "flowering"]:
            # Clearer loop statements but still spacious
            if bar % 3 == 0:
                melody_vol = get_vol(position, 50, 70)
                
                # Select subset of loop points
                for idx in range(0, 16, 4):  # Every fourth note
                    loop_note = root_note + current_loop[idx] + 12
                    if 0 <= loop_note <= 127:
                        # Much more spaced out timing for ambient feel
                        entry_time = time + (idx * 0.25)
                        note_length = 2.0 + random.uniform(0, 1.5)
                        note_vol = safe_vol(melody_vol - random.randint(0, 10))
                        midi.addNote(0, 0, loop_note, entry_time, note_length, note_vol)
            
            # Add micro-variations inspired by The Field's approach
            if bar % 12 >= 9 and section == "flowering":
                for idx in [2, 6]:
                    if random.random() > 0.6:
                        # Subtle pitch variation
                        variation = random.choice([-1, 1, 2])
                        var_note = root_note + current_loop[idx] + 12 + variation
                        if 0 <= var_note <= 127:
                            entry_time = time + idx * 0.3 + random.uniform(0, 0.5)
                            note_length = 1.5 + random.uniform(0, 1.0)
                            note_vol = get_vol(position, 45, 65)
                            midi.addNote(0, 0, var_note, entry_time, note_length, note_vol)
        
        elif section == "transition":
            # Gradual crossfade between loops - The Field's signature transformation
            transition_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
            
            # First loop fading out
            if transition_progress < 0.7:
                if bar % 3 == 0:
                    fade_factor = 1.0 - (transition_progress / 0.7)
                    melody_vol = safe_vol(int(get_vol(position, 50, 70) * fade_factor))
                    
                    for idx in [0, 4, 8, 12]:
                        loop_note = root_note + sample_loop1[idx] + 12
                        if 0 <= loop_note <= 127:
                            entry_time = time + (idx * 0.25)
                            note_length = 2.0 + random.uniform(0, 1.0)
                            midi.addNote(0, 0, loop_note, entry_time, note_length, melody_vol)
            
            # Second loop fading in
            if transition_progress > 0.3:
                if bar % 3 == 1:
                    fade_factor = min(1.0, (transition_progress - 0.3) / 0.7)
                    melody_vol = safe_vol(int(get_vol(position, 50, 70) * fade_factor))
                    
                    for idx in [0, 4, 8, 12]:
                        loop_note = root_note + sample_loop2[idx] + 12
                        if 0 <= loop_note <= 127:
                            entry_time = time + (idx * 0.25) + 0.5  # Offset slightly
                            note_length = 2.0 + random.uniform(0, 1.0)
                            midi.addNote(0, 0, loop_note, entry_time, note_length, melody_vol)
        
        elif section in ["deepening", "plateau"]:
            # Primary development with both loops
            if bar % 4 <= 2:
                melody_vol = get_vol(position, 55, 75)
                
                # More frequent notes but still ambient
                step_size = 3 if section == "deepening" else 2  # More notes in plateau
                for idx in range(0, 16, step_size):
                    loop_note = root_note + current_loop[idx] + 12
                    if 0 <= loop_note <= 127:
                        entry_time = time + (idx * 0.2)
                        note_length = 1.5 + random.uniform(0, 1.0)
                        note_vol = safe_vol(melody_vol - random.randint(0, 8))
                        midi.addNote(0, 0, loop_note, entry_time, note_length, note_vol)
                
                # Add occasional octave doubling for intensity
                if bar % 8 == 4 and section == "plateau":
                    for idx in [0, 8]:
                        high_note = root_note + current_loop[idx] + 24  # Two octaves up
                        if 0 <= high_note <= 127:
                            entry_time = time + idx * 0.2
                            midi.addNote(0, 0, high_note, entry_time, 2.0, melody_vol - 15)
        
        elif section == "dissolution":
            # Final fading of loops
            if bar % 6 == 0:
                fade_factor = 1.0 - ((position - 0.90) / 0.10)
                melody_vol = safe_vol(int(get_vol(position, 50, 65) * fade_factor))
                
                # Sparse final statements
                for idx in [0, 8]:
                    loop_note = root_note + current_loop[idx] + 12
                    if 0 <= loop_note <= 127:
                        note_length = (2.0 + random.uniform(0, 1.0)) * fade_factor
                        midi.addNote(0, 0, loop_note, time + idx * 0.25, note_length, melody_vol)
    
    # Create output directory
    os.makedirs("output/ambient_remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_field_ambient_remix(bpm=32, length_minutes=5.0):
    """Generate a 32 BPM ambient reinterpretation in the style of The Field"""
    
    try:
        # Using lower A register for more depth
        root_note = 45  # A2
        key_name = 'A'
        
        now = datetime.now()
        filename = f"output/ambient_remixes/FIELD_AMBIENT_REMIX_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_field_ambient_remix(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created ambient reinterpretation in the style of The Field in {key_name} at {bpm} BPM")
            return filename
        else:
            print("Failed to create ambient track.")
            return None
    
    except Exception as e:
        print(f"Error in generate_ambient_remix: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting ambient reinterpretation in The Field style...")
    filename = generate_field_ambient_remix(bpm=32, length_minutes=5.0)
    if filename:
        print(f"Ambient track created successfully: {filename}")
    else:
        print("Failed to create ambient track.")