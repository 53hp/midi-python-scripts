from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_perfect_beat_ambient(output_file: str, bpm: int = 30, length_minutes: float = 4.0, root_note: int = 48):
    """
    Create an ambient version inspired by Bronski Beat's "Hit That Perfect Beat" at 30 BPM.
    
    Features:
    - Extremely slow ambient feel with sustained notes
    - Uses same instrument numbers as original
    - 4 tracks with assigned MIDI channels
    - 4 minute length
    - File format 1
    - BPM set to 30 (extremely slow for ambient feel)
    - Chord drones instead of beats on track 3
    - Converted to C major for warmer tonality
    
    Root note 48 = C3
    """
    # Create a MIDI file with 4 tracks in format 1 as requested
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    # Using instrument numbers under 20 for all tracks (except drums) as requested
    midi.addProgramChange(0, 0, 0, 11)    # Track 0: Music Box (Device ch 1)
    midi.addProgramChange(1, 1, 0, 4)     # Track 1: Electric Piano (Device ch 2)
    midi.addProgramChange(2, 2, 0, 19)    # Track 2: Church Organ (Device ch 3)
    # Track 3: Originally Drums (Device ch 10) - now used for drones
    
    # Calculate total bars for track length
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # Key progression transposed to C major
    chord_progression = [
        [0, 4, 7],      # C major (C, E, G)
        [0, 4, 7],      # C major (C, E, G)
        [5, 9, 12],     # F major (F, A, C)
        [5, 9, 12]      # F major (F, A, C)
    ]
    
    # Extended chord progression
    extended_progression = [
        [0, 4, 7, 11],    # Cmaj7 (C, E, G, B)
        [0, 4, 7, 11],    # Cmaj7 (C, E, G, B)
        [5, 9, 12, 16],   # Fmaj7 (F, A, C, E)
        [5, 9, 12, 16]    # Fmaj7 (F, A, C, E)
    ]
    
    # Melodic pattern adapted to major key
    main_melody = [
        0, 4, 7, 11, 12, 11, 7, 4,
        0, 4, 7, 11, 12, 11, 7, 4
    ]
    
    # Alternative melodic pattern for variation
    alt_melody = [
        7, 11, 12, 16, 12, 11, 7, 11,
        12, 11, 7, 4, 0, 4, 7, 4
    ]
    
    # Bass pattern with characteristic feel (maintained but longer notes)
    bass_pattern = [
        0, 0, 0, 0, 0, 0, 0, 0, 
        0, 0, 0, 0, 0, 0, 0, 0
    ]
    
    # Octave jumping bass pattern for intensity
    octave_bass_pattern = [
        0, 12, 0, 12, 0, 12, 0, 12,
        0, 12, 0, 12, 0, 12, 0, 12
    ]
    
    # Rhythm pattern for stabs - preserved but notes will be longer
    stab_pattern = [
        1, 0, 1, 0, 1, 0, 1, 0,
        1, 0, 1, 0, 1, 0, 1, 0
    ]
    
    # Track structure
    sections = {
        "intro": (0.0, 0.15),        # Minimal elements
        "verse1": (0.15, 0.30),      # First verse
        "chorus1": (0.30, 0.45),     # First chorus
        "break": (0.45, 0.55),       # Breakdown
        "verse2": (0.55, 0.70),      # Second verse
        "chorus2": (0.70, 0.90),     # Extended chorus
        "outro": (0.90, 1.0)         # Fade-out
    }
    
    def get_section(pos):
        """Determine which section the current position is in"""
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "outro"
    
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
        
        # Get current chord based on progression
        chord_idx = bar % len(chord_progression)
        current_chord = chord_progression[chord_idx]
        # Use extended chords for some sections
        if section in ["break", "outro", "chorus2"]:
            current_chord = extended_progression[chord_idx]
        
        # DRONE PERCUSSION - Track 3
        # Add drone notes with chord-based voicings
        # Only add new drone at the start of drone segments
        if bar % 8 == 0:  # Start a new drone every 8 bars
            # Different drone sounds for different sections
            drone_vol = 0  # Default to no drone
            drone_chord = []  # List to hold multiple drone notes (chord)
            drone_length = 32.0  # 8 bars duration for sustained drone
            
            if section == "intro":
                # Start with a present drone from the beginning
                drone_vol = get_vol(position, 50, 65)
                # Use root and fifth (C-G dyad)
                drone_chord = [36, 43]  # C2, G2
            
            elif section in ["verse1", "verse2"]:
                # Full chord for verses
                drone_vol = get_vol(position, 60, 75)
                # Use the current chord tones spread across octaves
                if chord_idx < 2:  # C major sections
                    drone_chord = [36, 40, 43, 48]  # C2, E2, G2, C3
                else:  # F major sections
                    drone_chord = [41, 45, 48, 53]  # F2, A2, C3, F3
            
            elif section in ["chorus1", "chorus2"]:
                # Richer chord structure for chorus
                drone_vol = get_vol(position, 65, 80)
                # Use extended chord tones
                if chord_idx < 2:  # Cmaj7 sections
                    drone_chord = [36, 40, 43, 47, 52, 55]  # C2, E2, G2, B2, E3, G3
                else:  # Fmaj7 sections
                    drone_chord = [41, 45, 48, 52, 57, 60]  # F2, A2, C3, E3, A3, C4
            
            elif section == "break":
                # More complex drone for break section
                drone_vol = get_vol(position, 65, 80)
                
                # Add tension by using slightly dissonant tones
                if chord_idx < 2:  # C major context
                    drone_chord = [36, 40, 43, 47, 49]  # C2, E2, G2, B2, C#3 (tension note)
                else:  # F major context
                    drone_chord = [41, 45, 48, 52, 54]  # F2, A2, C3, E3, F#3 (tension note)
            
            elif section == "outro":
                # Fading drone
                fade_factor = 1.0 - ((position - 0.90) / 0.10)
                drone_vol = safe_vol(int(get_vol(position, 60, 75) * fade_factor))
                # Simpler chord structure
                if chord_idx < 2:  # C context
                    drone_chord = [36, 43, 48]  # C2, G2, C3
                else:  # F context
                    drone_chord = [41, 48, 53]  # F2, C3, F3
            
            # Add all the drone chord notes if volume is set
            if drone_vol > 0:
                # Add each note of the chord with slight volume variations
                for i, note in enumerate(drone_chord):
                    note_vol = safe_vol(drone_vol - (i * 4))  # Decrease volume slightly for upper notes
                    midi.addNote(3, 9, note, time, drone_length, note_vol)
                
                # Occasionally add an overtone for additional color
                if section in ["chorus2"] and bar % 16 == 8:
                    # Add a harmonic or tension note
                    if chord_idx < 2:  # In C major context
                        color_note = 50  # D3 for added 9th color
                    else:  # In F major context
                        color_note = 55  # G3 for added 9th color
                    
                    midi.addNote(3, 9, color_note, time, drone_length, drone_vol - 25)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # MUSIC BOX (Track 0) - Main melodic elements
            # Preserving the original note density but with longer durations
            if section == "intro":
                # Sparse elements in intro
                if position > 0.05 and step % 8 == 0:  # Sparse notes
                    box_vol = get_vol(position * 4, 60, 80)
                    
                    # Simple repeating note
                    note_idx = step // 8 % len(current_chord)
                    box_note = root_note + current_chord[note_idx] + 12
                    
                    if 0 <= box_note <= 127:
                        # Longer note for ambient feel
                        midi.addNote(0, 0, box_note, beat_time, 1.9, box_vol)
            
            elif section in ["verse1", "verse2"]:
                # Melodic pattern in verses - same pattern but longer notes
                if step % 2 == 0:  # 8th notes
                    box_vol = get_vol(position, 75, 90)
                    
                    melody_idx = step // 2 % len(main_melody)
                    melody_offset = main_melody[melody_idx]
                    
                    # Map to current chord
                    note_offset = min(current_chord, key=lambda x: abs(x - (melody_offset % 12)))
                    box_note = root_note + note_offset + (12 * (melody_offset // 12))
                    
                    if 0 <= box_note <= 127:
                        # Much longer notes for ambient feel
                        midi.addNote(0, 0, box_note, beat_time, 0.9, box_vol)
            
            elif section in ["chorus1", "chorus2"]:
                # More active pattern in chorus - preserved but with longer notes
                if step % 2 == 0:  # 8th notes
                    box_vol = get_vol(position, 85, 100)
                    
                    if bar % 2 == 0:
                        melody_idx = step // 2 % len(main_melody)
                        melody_offset = main_melody[melody_idx]
                    else:
                        melody_idx = step // 2 % len(alt_melody)
                        melody_offset = alt_melody[melody_idx]
                    
                    # Map to current chord
                    note_offset = min(current_chord, key=lambda x: abs(x - (melody_offset % 12)))
                    box_note = root_note + note_offset + (12 * (melody_offset // 12))
                    
                    if 0 <= box_note <= 127:
                        # Longer notes but still shorter than verse for contrast
                        midi.addNote(0, 0, box_note, beat_time, 0.8, box_vol)
            
            elif section == "break":
                # Sparser pattern in break - preserved
                if step % 4 == 0:  # Quarter notes
                    box_vol = get_vol(position, 70, 85)
                    
                    note_idx = (bar % 2) * 2 + (step // 4)
                    box_note = root_note + current_chord[note_idx % len(current_chord)] + 12
                    
                    if 0 <= box_note <= 127:
                        # Very sustained notes for break atmosphere
                        midi.addNote(0, 0, box_note, beat_time, 1.9, box_vol)
            
            elif section == "outro":
                # Fading melodic elements - preserved
                if step % 2 == 0:  # 8th notes
                    # Calculate fade
                    fade_factor = 1.0 - ((position - 0.90) / 0.10)
                    box_vol = safe_vol(int(get_vol(position, 70, 85) * fade_factor))
                    
                    melody_idx = step // 2 % len(main_melody)
                    box_note = root_note + main_melody[melody_idx % len(main_melody)] + 12
                    
                    if 0 <= box_note <= 127:
                        # Longer sustained notes
                        midi.addNote(0, 0, box_note, beat_time, 0.9, box_vol)
            
            # ELECTRIC PIANO (Track 1) - Rhythmic chords/stabs
            # Preserving the stab pattern but with longer sustained notes
            if stab_pattern[step] == 1:
                # Different handling per section
                if section in ["verse1", "verse2", "chorus1", "chorus2"]:
                    # Main stab pattern
                    piano_vol = get_vol(position, 75, 90)
                    
                    # Use just root and fifth for cleaner sound
                    for note_idx in [0, 2]:
                        if note_idx < len(current_chord):
                            piano_note = root_note + current_chord[note_idx]
                            if 0 <= piano_note <= 127:
                                note_vol = safe_vol(piano_vol - (note_idx * 5))
                                # Longer sustained chord tones
                                midi.addNote(1, 1, piano_note, beat_time, 0.8, note_vol)
                
                elif section == "break" and step % 4 == 0:  # Sparser in break
                    piano_vol = get_vol(position, 65, 80)
                    
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            # Very long notes in break
                            midi.addNote(1, 1, piano_note, beat_time, 1.9, note_vol)
                
                elif section == "intro" and position > 0.10:
                    # Build up in latter half of intro
                    piano_vol = get_vol((position - 0.10) * 5, 60, 75)
                    
                    # Just root to start
                    piano_note = root_note + current_chord[0]
                    if 0 <= piano_note <= 127:
                        # Longer notes
                        midi.addNote(1, 1, piano_note, beat_time, 0.9, piano_vol)
                
                elif section == "outro":
                    # Fading stabs
                    fade_factor = 1.0 - ((position - 0.90) / 0.10)
                    piano_vol = safe_vol(int(get_vol(position, 70, 85) * fade_factor))
                    
                    for note_idx, note in enumerate(current_chord[:2]):  # Just root and third
                        piano_note = root_note + note
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            # Sustained fading notes
                            midi.addNote(1, 1, piano_note, beat_time, 0.9, note_vol)
            
            # CHURCH ORGAN (Track 2) - Higher pitched elements
            # Preserving the pattern but with longer sustain
            if section in ["chorus1", "chorus2"]:
                # High energy synth line in chorus - preserved pattern
                if step % 4 == 0:  # Quarter notes to start
                    synth_vol = get_vol(position, 80, 95)
                    
                    # High octave melody
                    melody_idx = step // 4 % 4
                    synth_note = root_note + main_melody[melody_idx * 4] + 24  # 2 octaves up
                    
                    if 0 <= synth_note <= 127:
                        # Very sustained notes
                        midi.addNote(2, 2, synth_note, beat_time, 1.9, synth_vol)
            
            elif section in ["verse2"] and step % 8 == 0:
                # Occasional high synth accents - preserved
                synth_vol = get_vol(position, 75, 90)
                
                # Simple high note
                synth_note = root_note + current_chord[step // 8 % len(current_chord)] + 24
                
                if 0 <= synth_note <= 127:
                    # Very sustained
                    midi.addNote(2, 2, synth_note, beat_time, 3.9, synth_vol)
            
            elif section == "break" and step % 8 == 0:
                # Atmospheric high notes - preserved
                synth_vol = get_vol(position, 70, 85)
                
                # Extended chord tones
                chord_idx = step // 8 % len(current_chord)
                synth_note = root_note + current_chord[chord_idx] + 24
                
                if 0 <= synth_note <= 127:
                    # Even longer notes for atmosphere
                    midi.addNote(2, 2, synth_note, beat_time, 3.9, synth_vol)
            
            # BASS - Slower ambient bass with same pattern structure
            
            # Different bass patterns per section
            if section == "intro":
                # Simple bass from the beginning
                if step % 4 == 0:  # Quarter notes
                    bass_vol = get_vol(position * 2 + 0.5, 80, 95)  # Start with decent volume
                    bass_note = root_note + current_chord[0] - 12  # Root note, down an octave
                    
                    if 0 <= bass_note <= 127:
                        # Long sustained notes for ambient feel
                        midi.addNote(1, 1, bass_note, beat_time, 1.9, bass_vol)
            
            elif section in ["verse1", "verse2"]:
                # Original 16th note pattern preserved but with longer notes
                if step % 4 == 0:  # Reduced to quarter notes for ambient feel
                    bass_vol = get_vol(position, 85, 100)
                    
                    # Use pattern
                    bass_offset = bass_pattern[step]
                    bass_note = root_note + current_chord[0] + bass_offset - 12
                    
                    if 0 <= bass_note <= 127:
                        # Long sustained notes
                        midi.addNote(1, 1, bass_note, beat_time, 1.9, bass_vol)
            
            elif section in ["chorus1", "chorus2"]:
                # Octave jumping bass in chorus - preserved pattern but slower
                if step % 2 == 0 and step % 4 == 0:  # Reduced to quarter notes
                    bass_vol = get_vol(position, 90, 105)
                    
                    # Use octave pattern
                    bass_idx = step // 2 % len(octave_bass_pattern)
                    octave_offset = octave_bass_pattern[bass_idx]
                    
                    bass_note = root_note + current_chord[0] + (octave_offset - 12)
                    
                    if 0 <= bass_note <= 127:
                        # Longer notes for ambient feel
                        midi.addNote(1, 1, bass_note, beat_time, 1.9, bass_vol)
            
            elif section == "break":
                # Sparser bass in breakdown - preserved structure
                if step % 4 == 0:  # Quarter notes
                    bass_vol = get_vol(position, 75, 90)
                    bass_note = root_note + current_chord[0] - 12
                    
                    if 0 <= bass_note <= 127:
                        # Very long notes during break
                        midi.addNote(1, 1, bass_note, beat_time, 3.9, bass_vol)
            
            elif section == "outro":
                # Fading bass pattern - preserved structure
                if step % 2 == 0 and step % 4 == 0:  # Reduced to quarter notes
                    fade_factor = 1.0 - ((position - 0.90) / 0.10)
                    bass_vol = safe_vol(int(get_vol(position, 85, 100) * fade_factor))
                    
                    bass_note = root_note + current_chord[0] - 12
                    
                    if 0 <= bass_note <= 127:
                        # Long sustained notes
                        midi.addNote(1, 1, bass_note, beat_time, 1.9, bass_vol)
    
    # Create output directory
    os.makedirs("output/remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_perfect_beat_ambient(bpm=30, length_minutes=4.0):
    """Generate an ambient version inspired by Bronski Beat's 'Hit That Perfect Beat'"""
    
    try:
        # Changed to C major for ambient warmth
        root_note = 48  # C3
        key_name = 'C'
        
        now = datetime.now()
        filename = f"output/remixes/PERFECT_BEAT_AMBIENT_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_perfect_beat_ambient(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created ambient Bronski Beat inspired version in {key_name} at {bpm} BPM")
            return filename
        else:
            print("Failed to create ambient version.")
            return None
    
    except Exception as e:
        print(f"Error in generate_ambient: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting Bronski Beat inspired ambient version generation...")
    filename = generate_perfect_beat_ambient(bpm=30, length_minutes=4.0)
    if filename:
        print(f"Ambient version created successfully: {filename}")
    else:
        print("Failed to create ambient version.")