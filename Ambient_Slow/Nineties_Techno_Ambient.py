from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_90s_ambient_style(output_file: str, length_minutes: float = 5.0, root_note: int = 48, bpm: int = 32):
    """
    Create a MIDI file inspired by 90s techno but transformed into a 32 BPM ambient style
    with drone elements instead of percussion.
    
    Uses the same basic structure as the original script but adapted for ambient feel.
    All instruments are within the 1-20 range for compatibility.
    
    Root note 48 = C3 (Common key for ambient tracks)
    """
    # Create a MIDI file with 4 tracks - using format 1 as in the original
    midi = MIDIFile(4, file_format=1)
    
    # Force 32 BPM for ambient feel
    tempo = bpm
    
    # Initialize all tracks with tempo - as in the original
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping - all within range 1-20
    midi.addProgramChange(0, 0, 0, 4)     # Track 0: Electric Piano (Device ch 1)
    midi.addProgramChange(1, 1, 0, 11)    # Track 1: Vibraphone (Device ch 2) for bass drones
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Piano (Device ch 3)
    midi.addProgramChange(3, 3, 0, 19)    # Track 3: Church Organ (Device ch 4) for drone textures
    
    # Calculate total bars for track length
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {tempo} BPM...")
    
    # Minimalist chord progression - same as original but with 7ths for ambient richness
    chord_progression = [
        [0, 3, 7, 10],      # Cm7
        [0, 3, 7, 10],      # Cm7 again
        [-2, 2, 5, 9],      # Bbmaj7
        [-2, 2, 5, 9]       # Bbmaj7 again
    ]
    
    # Drone voicings - simplified for sustained drones
    drone_voicings = [
        [0, 7, 15],         # C, G, Bb (root, fifth, minor seventh)
        [0, 7, 15],         # C, G, Bb (root, fifth, minor seventh)
        [-2, 5, 14],        # Bb, F, A (root, fifth, major seventh)
        [-2, 5, 14]         # Bb, F, A (root, fifth, major seventh)
    ]
    
    # Bass pattern adapted from original acid pattern but will be used sparingly
    bass_pattern = [
        0, 0, 0, 0, 0, 0, 0, 3,
        5, 3, 0, 0, -2, 0, 3, 5
    ]
    
    # Sparse piano pattern for ambient feel
    piano_pattern = [
        1, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 1, 0, 0, 0
    ]
    
    # Track structure - adapted for ambient flow
    sections = {
        "emergence": (0.0, 0.15),     # Gradual introduction of elements
        "expansion": (0.15, 0.30),    # First textural field
        "deepening": (0.30, 0.50),    # Fullest textures
        "plateau": (0.50, 0.65),      # Sustained rich textures
        "transition": (0.65, 0.80),   # Shift in texture
        "reduction": (0.80, 0.95),    # Gradual removal of elements
        "dissolution": (0.95, 1.0)    # Final fade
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
    
    # Log progress every 8 bars for ambient
    print(f"Starting generation of {total_bars} bars...")
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_section(position)
        
        # Log progress every 8 bars
        if bar % 8 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Get current chord and drone based on progression
        chord_index = bar % 4
        current_chord = chord_progression[chord_index]
        current_drone = drone_voicings[chord_index]
        
        # DRONE ELEMENTS - Track 3 - replacing percussion with ambient textures
        if bar % 8 == 0:  # New drone with each chord change
            drone_vol = get_vol(position, 45, 70)
            
            # Root note drone
            drone_note = root_note + current_drone[0] - 12  # Root, one octave down
            if 0 <= drone_note <= 127:
                # Long sustained drone
                drone_length = 32.0  # 8 bars
                midi.addNote(3, 3, drone_note, time, drone_length, drone_vol)
            
            # Fifth above root
            fifth_note = root_note + current_drone[1] - 12
            if 0 <= fifth_note <= 127:
                # Slightly offset entry for texture
                midi.addNote(3, 3, fifth_note, time + 0.5, 31.5, drone_vol - 10)
            
            # Seventh for harmonic color
            if section not in ["emergence", "dissolution"]:
                seventh_note = root_note + current_drone[2] - 24  # Two octaves down for depth
                if 0 <= seventh_note <= 127:
                    midi.addNote(3, 3, seventh_note, time + 1.0, 30.0, drone_vol - 15)
        
        # Add drone variations
        if bar % 4 == 2 and section not in ["emergence", "dissolution"]:
            variation_vol = get_vol(position, 35, 60)
            
            # Add high register drone elements
            for interval in [12, 19, 24]:  # Octave, octave+fifth, two octaves
                if random.random() > 0.6:  # Randomize for organic feel
                    var_note = root_note + current_chord[random.randint(0, len(current_chord)-1)] + interval
                    if 0 <= var_note <= 127:
                        # Random timing and duration for organic feel
                        entry_time = time + random.uniform(0, 2)
                        note_length = 4.0 + random.uniform(0, 4)
                        note_vol = variation_vol - interval//4  # Quieter at higher octaves
                        midi.addNote(3, 3, var_note, entry_time, note_length, note_vol)
        
        # Add piano chords - much more sparse for ambient feel
        for step in range(16):
            if piano_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                # Different intensities for different sections
                if section == "emergence":
                    piano_vol = get_vol(position * 3, 40, 60)  # Gradual emergence
                elif section in ["deepening", "plateau"]:
                    piano_vol = get_vol(position, 50, 70)
                elif section == "dissolution":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    piano_vol = safe_vol(int(get_vol(position, 35, 55) * fade_factor))
                else:
                    piano_vol = get_vol(position, 45, 65)
                
                # Add piano chord with longer sustain for ambient feel
                for note_idx, note in enumerate(current_chord):
                    piano_note = root_note + note + 12  # Up an octave
                    if 0 <= piano_note <= 127:
                        note_vol = safe_vol(piano_vol - (note_idx * 5))
                        # Much longer notes for ambient feel
                        midi.addNote(2, 2, piano_note, beat_time, 2.0 + random.uniform(0, 1.0), note_vol)
                
        # BASS ELEMENTS - transformed from acid bass to sustained drone bass
        if bar % 8 == 0:  # New bass note with each chord change
            bass_vol = get_vol(position, 55, 75)
            
            # Different handling per section
            if section == "emergence":
                if position > 0.05:  # Start after initial drone established
                    bass_note = root_note + current_chord[0] - 24  # Root, two octaves down
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, time, 31.9, bass_vol)
            
            elif section == "dissolution":
                fade_factor = 1.0 - ((position - 0.95) / 0.05)
                bass_vol = safe_vol(int(bass_vol * fade_factor))
                bass_note = root_note + current_chord[0] - 24
                if 0 <= bass_note <= 127:
                    midi.addNote(1, 1, bass_note, time, 32.0 * fade_factor, bass_vol)
            
            else:  # All other sections
                # Main bass note
                bass_note = root_note + current_chord[0] - 24
                if 0 <= bass_note <= 127:
                    midi.addNote(1, 1, bass_note, time, 31.9, bass_vol)
        
        # Add subtle bass movement
        if bar % 8 == 4 and section not in ["emergence", "dissolution"]:
            bass_vol = get_vol(position, 45, 65)
            
            # Use one note from the original acid pattern but sustain it
            bass_idx = 2 * (bar % 4)  # Use the pattern sparingly
            bass_note = root_note + bass_pattern[bass_idx] - 12  # One octave down
            
            if 0 <= bass_note <= 127:
                # Long notes for ambient feel
                midi.addNote(1, 1, bass_note, time, 15.9, bass_vol - 10)
        
        # MELODIC ELEMENTS - Sparse, ambient interpretations of the original synth riff
        # Only add melodic elements occasionally
        if (bar % 4 == 1 or bar % 4 == 3) and random.random() > 0.5:
            
            # Different melodic handling per section
            if section == "emergence":
                # Very sparse hints only
                if bar % 16 == 8 and position > 0.08:
                    melody_vol = get_vol(position * 2, 40, 55)
                    
                    # Just a couple notes
                    melody_note = root_note + current_chord[0] + 12
                    if 0 <= melody_note <= 127:
                        entry_time = time + random.uniform(0, 1.0)
                        note_length = 2.0 + random.uniform(0, 1.0)
                        midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol)
            
            elif section == "expansion":
                # Slightly more melody but still sparse
                if bar % 8 == 2:
                    melody_vol = get_vol(position, 45, 60)
                    
                    # Select a few chord tones
                    for note_idx in [0, 2]:  # Root and fifth
                        melody_note = root_note + current_chord[note_idx] + 12
                        if 0 <= melody_note <= 127:
                            entry_time = time + (note_idx * 1.5) + random.uniform(0, 0.5)
                            note_length = 1.5 + random.uniform(0, 1.0)
                            note_vol = safe_vol(melody_vol - random.randint(0, 8))
                            midi.addNote(0, 0, melody_note, entry_time, note_length, note_vol)
            
            elif section in ["deepening", "plateau"]:
                # Richest melodic content, but still ambient-appropriate
                if bar % 4 == 1:
                    melody_vol = get_vol(position, 55, 70)
                    
                    # More notes but still spacious
                    chord_tones = current_chord.copy()
                    random.shuffle(chord_tones)  # Randomize the order for interest
                    for idx, note in enumerate(chord_tones):
                        melody_note = root_note + note + 12
                        if 0 <= melody_note <= 127:
                            entry_time = time + (idx * 0.75) + random.uniform(0, 0.5)
                            note_length = 1.2 + random.uniform(0, 1.0)
                            note_vol = safe_vol(melody_vol - random.randint(0, 12))
                            midi.addNote(0, 0, melody_note, entry_time, note_length, note_vol)
                    
                    # Occasional higher octave notes
                    if bar % 8 == 0:
                        high_note = root_note + current_chord[0] + 24
                        if 0 <= high_note <= 127:
                            midi.addNote(0, 0, high_note, time + 2.0, 2.0, melody_vol - 15)
            
            elif section == "transition":
                # Transitional material - shifting focus
                if bar % 6 == 0:
                    melody_vol = get_vol(position, 50, 65)
                    
                    # Arpeggiated chord tones
                    for idx, note in enumerate(current_chord):
                        melody_note = root_note + note + 12
                        if 0 <= melody_note <= 127:
                            entry_time = time + (idx * 0.75)
                            note_length = 2.0 + random.uniform(0, 1.0)
                            midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol)
            
            elif section == "reduction":
                # Gradually reducing melodic elements
                if bar % 8 == 0:
                    melody_vol = get_vol(position, 45, 60)
                    
                    # Just a couple widely spaced notes
                    melody_note = root_note + current_chord[0] + 12
                    if 0 <= melody_note <= 127:
                        entry_time = time
                        note_length = 4.0  # Very long notes
                        midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol)
                        
                    # Add fifth after delay
                    melody_note = root_note + current_chord[2] + 12
                    if 0 <= melody_note <= 127:
                        entry_time = time + 2.0
                        note_length = 2.0
                        midi.addNote(0, 0, melody_note, entry_time, note_length, melody_vol - 10)
            
            elif section == "dissolution":
                # Final fading hints
                if bar % 8 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    melody_vol = safe_vol(int(get_vol(position, 40, 55) * fade_factor))
                    
                    # Just root note as final reminder
                    melody_note = root_note + current_chord[0] + 12
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, time, 4.0 * fade_factor, melody_vol)
    
    # Create output directory
    os.makedirs("output/ambient_remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_ambient_tracks(num_tracks: int = 3):
    """Generate multiple ambient tracks in various keys"""
    
    # Common ambient keys
    root_note_options = [48, 50, 52, 53, 55]  # C3, D3, E3, F3, G3
    
    note_names = {
        48: 'C', 50: 'D', 52: 'E', 53: 'F', 55: 'G'
    }
    
    # Fixed at 32 BPM for ambient feel
    bpm = 32
    
    try:
        for i in range(num_tracks):
            root = random.choice(root_note_options)
            key_name = note_names[root]
            now = datetime.now()
            filename = f"output/ambient_remixes/90S_AMBIENT_{i+1:03d}_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
            
            success = create_90s_ambient_style(filename, length_minutes=5.0, root_note=root, bpm=bpm)
            if success:
                print(f"Created 90s-inspired ambient track {i+1} in {key_name} at {bpm} BPM")
            else:
                print(f"Failed to create track {i+1}")
    
    except Exception as e:
        print(f"Error in generate_ambient_tracks: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting 90s-inspired ambient track generation...")
    generate_ambient_tracks(3)
    print("Generation complete!")