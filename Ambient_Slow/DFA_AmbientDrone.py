from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_ambient_drone_remix(output_file: str, bpm: int = 32, length_minutes: float = 5.0, root_note: int = 38):
    """
    Create an ambient drone remix inspired by the original DFA-style track.
    
    Features ambient elements:
    - Slow, meditative pace at 32 BPM
    - Long, sustained chords spanning multiple bars
    - Drone elements instead of percussion
    - Subtle, atmospheric textures
    - Spatial, reverberant feel
    
    Parameters:
    output_file (str): Path for the output MIDI file
    bpm (int): Tempo in beats per minute (32 BPM for ambient feel)
    length_minutes (float): Length of the track in minutes
    root_note (int): Root note for the song (38 = D2, lower for ambient depth)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping for ambient feel
    midi.addProgramChange(0, 0, 0, 15)    # Track 0: Pad/Atmosphere (Device ch 1) - Tubular Bells
    midi.addProgramChange(1, 1, 0, 11)    # Track 1: Bass Drone (Device ch 2) - Vibraphone
    midi.addProgramChange(2, 2, 0, 8)     # Track 2: Harmonic Elements (Device ch 3) - Celesta 
    midi.addProgramChange(3, 3, 0, 6)     # Track 3: Drone Elements (Device ch 4) - Harpsichord
    
    # Calculate total bars based on song length and tempo
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # Chord progression - using more ambient voicings
    chord_progression = [
        [0, 7, 14, 17],    # Dm9 (D, A, E, C)
        [-5, 0, 7, 12],    # Gsus4 (G, D, A, C)
        [-9, -2, 5, 9],    # F6/9 (F, C, D, G)
        [-5, 2, 9, 14]     # G add9 (G, B, F, D)
    ]
    
    # Simplified chord voicings for pads
    pad_chord_progression = [
        [0, 7, 14],       # D5add9 (D, A, E)
        [-5, 0, 7],       # Gsus4 (G, D, A)
        [-9, -2, 5],      # F add9 (F, C, D)
        [-5, 2, 9]        # G add6 (G, B, F)
    ]
    
    # Atmospheric melody fragments
    melody_fragments = [
        [0, 2, 7, 9, 14, 9, 7, 2],
        [7, 12, 14, 19, 14, 12, 7, 2],
        [-5, 0, 2, 7, 9, 7, 2, 0],
        [2, 7, 9, 14, 16, 14, 9, 7]
    ]
    
    # Bass drone pattern - sustained notes
    bass_pattern = [0, -5, -9, -5]  # Root notes from chords
    
    # Track structure - maintain general structure but ambient style
    sections = {
        "intro": (0.0, 0.12),        # Gentle introduction
        "layer1": (0.12, 0.25),      # First textural layer
        "layer2": (0.25, 0.40),      # Second layer addition
        "plateau": (0.40, 0.55),     # Peak textural density
        "reduction": (0.55, 0.70),   # Gradual reduction
        "spacious": (0.70, 0.85),    # More sparse, open texture
        "fadeout": (0.85, 1.0)       # Gradual dissolution
    }
    
    def get_section(pos):
        """Determine which section the current position is in"""
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "fadeout"
    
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
        
        # Get current chord based on section - longer chord duration
        # Each chord lasts 4 bars for ambient feel
        chord_index = (bar // 4) % len(chord_progression)
        current_chord = chord_progression[chord_index]
        current_pad_chord = pad_chord_progression[chord_index]
        
        # DRONE ELEMENTS - Track 3 - replacing percussion
        # Add continuous drone on the root note and fifth
        if bar % 8 == 0:  # Add new drone every 8 bars
            drone_vol = get_vol(position, 40, 70)
            
            # Root note drone
            drone_note = root_note + bass_pattern[chord_index] - 12  # Bass octave
            if 0 <= drone_note <= 127:
                # Very long drone notes
                drone_length = 32.0  # 8 bars at 4 beats per bar
                midi.addNote(3, 3, drone_note, time, drone_length, drone_vol)
            
            # Fifth above for harmonic richness
            fifth_note = drone_note + 7
            if 0 <= fifth_note <= 127:
                midi.addNote(3, 3, fifth_note, time, drone_length, drone_vol - 10)
        
        # Add slight variations in the drone texture
        if bar % 4 == 1 and section not in ["intro", "fadeout"]:
            variation_vol = get_vol(position, 35, 65)
            # Add overtones at different intervals
            for interval in [12, 19, 24]:  # Octave, octave+fifth, two octaves
                overtone = root_note + bass_pattern[chord_index] + interval
                if 0 <= overtone <= 127:
                    # Shorter overtones to create texture
                    midi.addNote(3, 3, overtone, time + random.uniform(0, 2), 
                                 4.0 + random.uniform(0, 2), variation_vol - interval//2)
        
        # BASS - Track 1 - sustained bass drones
        # Add fundamental bass note at the start of each chord
        if bar % 4 == 0:
            bass_vol = get_vol(position, 60, 85)
            bass_note = root_note + bass_pattern[chord_index] - 24  # Two octaves down
            if 0 <= bass_note <= 127:
                # Long sustained bass note
                midi.addNote(1, 1, bass_note, time, 16.0, bass_vol)
        
        # Add subtle bass movement within the chord
        if bar % 4 == 2 and section not in ["intro"]:
            bass_vol = get_vol(position, 50, 75)
            # Move to another chord tone
            bass_note = root_note + current_chord[1] - 24
            if 0 <= bass_note <= 127:
                midi.addNote(1, 1, bass_note, time + 2, 6.0, bass_vol)
        
        # HARMONIC ELEMENTS - Track 2
        # Add main harmonic content with longer durational chords
        if bar % 4 == 0:
            harm_vol = get_vol(position, 55, 80)
            
            # Different handling per section
            if section == "intro":
                # Sparse harmony in intro
                for note_idx, note in enumerate(current_pad_chord[:2]):  # Just root and fifth
                    harm_note = root_note + note + 12
                    if 0 <= harm_note <= 127:
                        note_vol = safe_vol(harm_vol - (note_idx * 7))
                        midi.addNote(2, 2, harm_note, time, 16.0, note_vol)
            
            elif section in ["layer1", "layer2"]:
                # Fuller harmonies as layers build
                for note_idx, note in enumerate(current_chord):
                    harm_note = root_note + note + 12
                    if 0 <= harm_note <= 127:
                        note_vol = safe_vol(harm_vol - (note_idx * 5))
                        # Stagger entry times slightly for texture
                        entry_offset = note_idx * 0.5
                        note_length = 15.0 - entry_offset
                        midi.addNote(2, 2, harm_note, time + entry_offset, note_length, note_vol)
            
            elif section == "plateau":
                # Peak harmonic density
                for note_idx, note in enumerate(current_chord):
                    harm_note = root_note + note + 12
                    if 0 <= harm_note <= 127:
                        note_vol = safe_vol(harm_vol - (note_idx * 4))
                        midi.addNote(2, 2, harm_note, time, 16.0, note_vol)
                    
                    # Add octave doubling for richness
                    if note_idx < 2:  # Just for root and fifth
                        upper_note = harm_note + 12
                        if 0 <= upper_note <= 127:
                            midi.addNote(2, 2, upper_note, time + 1, 14.0, note_vol - 15)
            
            elif section in ["reduction", "spacious"]:
                # Gradually reducing texture
                notes_to_use = 4 if section == "reduction" else 3
                for note_idx, note in enumerate(current_chord[:notes_to_use]):
                    harm_note = root_note + note + 12
                    if 0 <= harm_note <= 127:
                        note_vol = safe_vol(harm_vol - (note_idx * 6))
                        midi.addNote(2, 2, harm_note, time, 16.0, note_vol)
            
            elif section == "fadeout":
                # Fading harmonies
                fade_factor = 1.0 - ((position - 0.85) / 0.15)
                harm_vol = safe_vol(int(harm_vol * fade_factor))
                
                for note_idx, note in enumerate(current_pad_chord):
                    harm_note = root_note + note + 12
                    if 0 <= harm_note <= 127:
                        note_vol = safe_vol(harm_vol - (note_idx * 7))
                        midi.addNote(2, 2, harm_note, time, 16.0 * fade_factor, note_vol)
        
        # Add subtle harmonic variations every other bar
        if bar % 2 == 1 and section not in ["intro", "fadeout"]:
            harm_vol = get_vol(position, 45, 70)
            
            # Choose one or two notes from the chord
            notes_to_add = random.sample(current_chord, min(2, len(current_chord)))
            for note in notes_to_add:
                # Add in higher register for shimmer
                harm_note = root_note + note + 24  # Two octaves up
                if 0 <= harm_note <= 127:
                    # Short decorative notes
                    entry_time = time + random.uniform(0, 3)
                    note_length = 4.0 + random.uniform(0, 2)
                    note_vol = safe_vol(harm_vol - random.randint(5, 15))
                    midi.addNote(2, 2, harm_note, entry_time, note_length, note_vol)
        
        # ATMOSPHERIC ELEMENTS - Track 0
        # Add melodic fragments as atmospheric elements
        if section not in ["intro"] and bar % 4 >= 2:
            atmos_vol = get_vol(position, 50, 75)
            
            # Select fragment based on current chord
            fragment = melody_fragments[chord_index]
            
            # Different handling per section
            if section in ["layer1", "reduction"]:
                # Sparse elements
                for idx in [0, 4]:  # Just a couple notes from the fragment
                    note_offset = fragment[idx]
                    atmos_note = root_note + note_offset + 24  # Two octaves up
                    if 0 <= atmos_note <= 127:
                        entry_time = time + idx * 0.5
                        note_length = 2.0 + random.uniform(0, 1)
                        midi.addNote(0, 0, atmos_note, entry_time, note_length, atmos_vol)
            
            elif section in ["layer2", "spacious"]:
                # More active elements
                for idx in [0, 2, 4, 6]:
                    note_offset = fragment[idx]
                    atmos_note = root_note + note_offset + 24
                    if 0 <= atmos_note <= 127:
                        entry_time = time + idx * 0.5
                        note_length = 1.5 + random.uniform(0, 1)
                        note_vol = safe_vol(atmos_vol - random.randint(0, 10))
                        midi.addNote(0, 0, atmos_note, entry_time, note_length, note_vol)
            
            elif section == "plateau":
                # Most active atmospheric elements
                for idx in range(8):
                    if random.random() > 0.3:  # Randomize for texture
                        note_offset = fragment[idx]
                        atmos_note = root_note + note_offset + 24
                        if 0 <= atmos_note <= 127:
                            entry_time = time + idx * 0.5
                            note_length = 1.0 + random.uniform(0, 2)
                            note_vol = safe_vol(atmos_vol - random.randint(0, 15))
                            midi.addNote(0, 0, atmos_note, entry_time, note_length, note_vol)
            
            elif section == "fadeout":
                # Fading atmospheric elements
                fade_factor = 1.0 - ((position - 0.85) / 0.15)
                atmos_vol = safe_vol(int(atmos_vol * fade_factor))
                
                for idx in [0, 4]:
                    note_offset = fragment[idx]
                    atmos_note = root_note + note_offset + 24
                    if 0 <= atmos_note <= 127:
                        entry_time = time + idx * 0.5
                        note_length = (2.0 + random.uniform(0, 1)) * fade_factor
                        midi.addNote(0, 0, atmos_note, entry_time, note_length, atmos_vol)
    
    # Create output directory
    os.makedirs("output/ambient_remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_ambient_remix():
    """Generate an ambient drone remix in D minor"""
    
    try:
        # Using D as base key but lower register for deeper ambient feel
        root_note = 38  # D2
        key_name = 'Dm'
        bpm = 32  # Slow ambient tempo
        
        now = datetime.now()
        filename = f"output/ambient_remixes/AMBIENT_DRONE_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_ambient_drone_remix(filename, bpm=bpm, length_minutes=5.0, root_note=root_note)
        if success:
            print(f"Created ambient drone remix in {key_name} at {bpm} BPM")
            return filename
        else:
            print("Failed to create remix.")
            return None
    
    except Exception as e:
        print(f"Error in generate_remix: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting ambient drone remix generation...")
    filename = generate_ambient_remix()
    if filename:
        print(f"Remix created successfully: {filename}")
    else:
        print("Failed to create remix.")