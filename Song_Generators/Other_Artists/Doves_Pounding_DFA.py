from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_doves_pounding_style(output_file: str, bpm: int = 128, length_minutes: float = 4.5, root_note: int = 52):
    """
    Create a MIDI track inspired by The Doves' "Pounding"
    
    Parameters:
    output_file (str): Path for the output MIDI file
    bpm (int): Tempo in beats per minute (128 BPM works well for this driving style)
    length_minutes (float): Length of the track in minutes
    root_note (int): Root note for the song (52 = E3, similar to original key)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)  # Format 1 as requested
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping as required
    midi.addProgramChange(0, 0, 0, 81)    # Track 0: Lead Synth (Device ch 1)
    midi.addProgramChange(1, 1, 0, 38)    # Track 1: Synth Bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Piano (Device ch 3)
    # Track 3: Drums (Device ch 10)
    
    # Calculate total bars based on song length and tempo
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # Define chord progression inspired by the track
    # Using E minor as the key (similar to original)
    chord_progression = [
        [0, 3, 7],      # E minor (E, G, B)
        [0, 4, 7],      # E major (E, G#, B)
        [-2, 2, 5],     # D major (D, F#, A)
        [-5, -1, 2]     # B minor (B, D, F#)
    ]
    
    # Alternate chord progression for bridge/development
    alt_chord_progression = [
        [0, 3, 7, 10],  # Em7 (E, G, B, D)
        [-2, 2, 5, 9],  # Dmaj7 (D, F#, A, C#)
        [-5, -1, 2, 7], # Bm7 (B, D, F#, A)
        [-7, -3, 0, 4]  # Amaj7 (A, C#, E, G#)
    ]
    
    # Main bassline pattern - inspired by the driving bassline in "Pounding"
    bass_pattern = [
        0, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, 2, 3
    ]
    
    # Alternative bass pattern for variation
    alt_bass_pattern = [
        0, 2, 3, 5, 7, 5, 3, 2,
        0, 0, 0, 0, 0, 0, 2, 3
    ]
    
    # Piano/texture pattern
    piano_pattern = [
        1, 0, 0, 0, 0, 0, 1, 0,
        0, 0, 1, 0, 0, 0, 0, 0
    ]
    
    # Lead melodic pattern inspired by the track
    lead_pattern = [
        7, 7, 10, 7, 5, 5, 7, 5,
        3, 3, 5, 3, 0, 0, 3, 5
    ]
    
    # Song structure
    sections = {
        "intro": (0.0, 0.15),        # Building intro
        "verse1": (0.15, 0.30),      # First verse
        "chorus1": (0.30, 0.45),     # First chorus
        "verse2": (0.45, 0.60),      # Second verse
        "chorus2": (0.60, 0.75),     # Second chorus
        "bridge": (0.75, 0.85),      # Bridge/development section
        "chorus3": (0.85, 0.97),     # Final chorus
        "outro": (0.97, 1.0)         # Brief outro
    }
    
    def get_section(pos):
        """Determine which section the current position is in"""
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "outro"
    
    def safe_vol(vol):
        """Ensure volume is within valid MIDI range (0-127) and is an integer"""
        # Force conversion to integer first, then clamp to valid range
        return max(0, min(127, int(vol)))
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position in the track"""
        return safe_vol(start + (pos * (end - start)))
    
    # Helper function to check if a note is in valid MIDI range
    def is_valid_note(note):
        return 0 <= note <= 127
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_section(position)
        
        # Log progress every 20 bars
        if bar % 20 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Get current chord based on section
        chord_index = bar % 4
        if section == "bridge":
            current_chord = alt_chord_progression[chord_index]
        else:
            current_chord = chord_progression[chord_index]
        
        # Add piano/atmospheric elements (Track 2)
        for step in range(16):
            if piano_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                # Different piano/texture approach for each section
                if section == "intro":
                    # Building atmospheric texture
                    if bar > total_bars * 0.05:  # Start after initial drums
                        piano_vol = get_vol(position * 2, 60, 75)  # Gradual increase
                        for note_idx, note in enumerate(current_chord):
                            octave_shift = 12 if note_idx % 2 == 0 else 24  # Spread across octaves
                            piano_note = root_note + note + octave_shift
                            if is_valid_note(piano_note):
                                note_vol = safe_vol(piano_vol - (note_idx * 5))
                                midi.addNote(2, 2, piano_note, beat_time, 1.5, note_vol)  # Long notes
                
                elif section in ["verse1", "verse2"]:
                    # Organ-like sustained chords
                    piano_vol = get_vol(position, 65, 80)
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if is_valid_note(piano_note):
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.5, note_vol)
                
                elif section in ["chorus1", "chorus2", "chorus3"]:
                    # Fuller, more driving piano elements
                    piano_vol = get_vol(position, 75, 90)
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if is_valid_note(piano_note):
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.3, note_vol)
                
                elif section == "bridge":
                    # Atmospheric, expansive chords
                    piano_vol = get_vol(position, 70, 85)
                    for note_idx, note in enumerate(current_chord):
                        octave_shift = 0 if note_idx < 2 else 12
                        piano_note = root_note + note + octave_shift
                        if is_valid_note(piano_note):
                            note_vol = safe_vol(piano_vol - (note_idx * 4))
                            midi.addNote(2, 2, piano_note, beat_time, 1.0, note_vol)
                
                elif section == "outro":
                    # Final resolution
                    fade_factor = 1.0 - ((position - 0.97) / 0.03)
                    piano_vol = safe_vol(get_vol(position, 70, 85) * fade_factor)
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if is_valid_note(piano_note):
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.8, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # LEAD ELEMENTS (Track 0)
            if section == "intro":
                # Sparse atmospheric elements in intro
                if bar > total_bars * 0.08 and step % 8 == 0:
                    lead_idx = (bar % 2 * 4 + step // 8) % 4
                    lead_note = root_note + lead_pattern[lead_idx * 2] + 12
                    lead_vol = get_vol(position, 70, 85)
                    if is_valid_note(lead_note):
                        midi.addNote(0, 0, lead_note, beat_time, 0.6, lead_vol)
            
            elif section in ["verse1", "verse2"]:
                # Melodic elements during verses
                if step % 4 == 0:
                    lead_idx = (bar * 4 + step // 4) % len(lead_pattern)
                    lead_note = root_note + lead_pattern[lead_idx] + 12
                    lead_vol = get_vol(position, 75, 90)
                    if is_valid_note(lead_note):
                        midi.addNote(0, 0, lead_note, beat_time, 0.4, lead_vol)
            
            elif section in ["chorus1", "chorus2", "chorus3"]:
                # More prominent lead elements in chorus
                if step % 2 == 0:  # 8th notes for more movement
                    lead_idx = (bar * 8 + step // 2) % len(lead_pattern)
                    lead_note = root_note + lead_pattern[lead_idx] + 12
                    lead_vol = get_vol(position, 80, 95)
                    if is_valid_note(lead_note):
                        midi.addNote(0, 0, lead_note, beat_time, 0.3, lead_vol)
            
            elif section == "bridge":
                # Atmospheric, textural elements
                if step % 4 == 0:
                    lead_idx = bar % 4
                    chord_tone = current_chord[lead_idx % len(current_chord)]
                    lead_note = root_note + chord_tone + 24  # Two octaves up
                    lead_vol = get_vol(position, 70, 85)
                    if is_valid_note(lead_note):
                        midi.addNote(0, 0, lead_note, beat_time, 0.8, lead_vol)
            
            elif section == "outro":
                # Echo elements of main theme
                if step % 4 == 0:
                    fade_factor = 1.0 - ((position - 0.97) / 0.03)
                    lead_idx = step // 4 % 4
                    lead_note = root_note + lead_pattern[lead_idx * 4] + 12
                    lead_vol = safe_vol(get_vol(position, 70, 85) * fade_factor)
                    if is_valid_note(lead_note):
                        midi.addNote(0, 0, lead_note, beat_time, 0.4, lead_vol)
            
            # BASS - the driving force (Track 1)
            bass_on_beat = False
            bass_note = 0
            bass_vol = 0
            
            # Different bass patterns for different sections
            if section == "intro":
                # Gradually introducing the bass
                if bar > total_bars * 0.05:  # Start after a short drum intro
                    if step % 2 == 0:  # 8th notes
                        bass_idx = step // 2 % 8
                        if bass_idx == 0 or bar > total_bars * 0.1:  # Start with just downbeats, then full
                            bass_note = root_note + bass_pattern[bass_idx * 2] - 12
                            bass_vol = get_vol(position * 1.5, 80, 100)  # Gradual volume increase
                            bass_on_beat = True
            
            elif section in ["verse1", "verse2"]:
                # Main driving bass pattern
                if step % 2 == 0:  # 8th notes
                    bass_idx = step // 2 % len(bass_pattern)
                    bass_offset = bass_pattern[bass_idx]
                    
                    # Adjust for current chord
                    if bass_offset == 0:
                        bass_note = root_note + current_chord[0] - 12  # Root of chord
                    else:
                        bass_note = root_note + bass_offset - 12
                    
                    bass_vol = get_vol(position, 90, 105)
                    bass_on_beat = True
            
            elif section in ["chorus1", "chorus2", "chorus3"]:
                # More driving, varied bass for chorus
                if step % 2 == 0:  # 8th notes
                    # Alternate between patterns for interest
                    if bar % 2 == 0:
                        bass_idx = step // 2 % len(bass_pattern)
                        bass_offset = bass_pattern[bass_idx]
                    else:
                        bass_idx = step // 2 % len(alt_bass_pattern)
                        bass_offset = alt_bass_pattern[bass_idx]
                    
                    # Adjust for current chord
                    if bass_offset == 0:
                        bass_note = root_note + current_chord[0] - 12
                    else:
                        bass_note = root_note + bass_offset - 12
                    
                    bass_vol = get_vol(position, 95, 110)
                    bass_on_beat = True
            
            elif section == "bridge":
                # Simpler, more atmospheric bass
                if step % 4 == 0:  # Quarter notes
                    bass_note = root_note + current_chord[0] - 12
                    bass_vol = get_vol(position, 85, 100)
                    bass_on_beat = True
            
            elif section == "outro":
                # Final phrase
                if step % 2 == 0:
                    fade_factor = 1.0 - ((position - 0.97) / 0.03)
                    bass_note = root_note + current_chord[0] - 12
                    bass_vol = safe_vol(get_vol(position, 85, 100) * fade_factor)
                    bass_on_beat = True
            
            # Add the bass note
            if bass_on_beat and is_valid_note(bass_note):
                # Adjust articulation for different sections
                if section in ["chorus1", "chorus2", "chorus3"]:
                    note_length = 0.24  # Slightly longer and fuller for chorus
                elif section == "bridge":
                    note_length = 0.35  # Even longer for bridge
                else:
                    note_length = 0.22  # Standard for verse
                
                midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # DRUMS (Track 3) - driving rock beat like in "Pounding"
            
            # Kick drum patterns
            kick_on_beat = False
            if section == "intro":
                # Building kick pattern
                if bar < total_bars * 0.05:
                    # Just quarter notes at first
                    if step % 4 == 0:
                        kick_on_beat = True
                else:
                    # Add syncopation as intro builds
                    if step % 4 == 0 or (bar > total_bars * 0.1 and step % 8 == 6):
                        kick_on_beat = True
            
            elif section in ["verse1", "verse2"]:
                # Standard rock beat with some variation
                if step % 4 == 0 or step % 8 == 6:
                    kick_on_beat = True
            
            elif section in ["chorus1", "chorus2", "chorus3"]:
                # More driving kick pattern
                if step % 4 == 0 or step % 4 == 3:  # More frequent kicks
                    kick_on_beat = True
            
            elif section == "bridge":
                # Simpler pattern
                if step % 4 == 0:
                    kick_on_beat = True
            
            elif section == "outro":
                # Final beats
                if step % 4 == 0:
                    kick_on_beat = True
            
            if kick_on_beat:
                kick_vol = get_vol(position, 100, 115)  # Prominent kick
                if section == "outro":
                    fade_factor = 1.0 - ((position - 0.97) / 0.03)
                    kick_vol = safe_vol(kick_vol * fade_factor)
                midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Snare pattern - strong backbeat
            if step in [4, 12]:  # Standard backbeat
                snare_on = False
                snare_vol = 0
                
                if section == "intro" and bar > total_bars * 0.03:
                    snare_on = True
                    snare_vol = get_vol(position, 90, 105)
                elif section in ["verse1", "verse2", "chorus1", "chorus2", "chorus3"]:
                    snare_on = True
                    # Extra strong in choruses
                    if section.startswith("chorus"):
                        snare_vol = get_vol(position, 100, 115)
                    else:
                        snare_vol = get_vol(position, 95, 110)
                elif section == "bridge":
                    snare_on = True
                    snare_vol = get_vol(position, 90, 105)
                elif section == "outro":
                    snare_on = True
                    fade_factor = 1.0 - ((position - 0.97) / 0.03)
                    snare_vol = safe_vol(get_vol(position, 95, 110) * fade_factor)
                
                if snare_on:
                    midi.addNote(3, 9, 40, beat_time, 0.2, snare_vol)
            
            # Hi-hat pattern - driving 8th notes with accents
            hat_on_beat = False
            hat_vel = 0
            
            if section == "intro":
                if step % 2 == 0:  # 8th notes
                    hat_on_beat = True
                    hat_vel = get_vol(position, 75, 90)
            
            elif section in ["verse1", "verse2"]:
                if step % 2 == 0:
                    hat_on_beat = True
                    if step % 4 == 0:
                        hat_vel = get_vol(position, 85, 100)  # Accented downbeats
                    else:
                        hat_vel = get_vol(position, 75, 90)
            
            elif section in ["chorus1", "chorus2", "chorus3"]:
                # Faster for more energy
                hat_on_beat = True
                if step % 4 == 0:
                    hat_vel = get_vol(position, 90, 105)
                else:
                    hat_vel = get_vol(position, 80, 95)
            
            elif section == "bridge":
                if step % 2 == 0:
                    hat_on_beat = True
                    hat_vel = get_vol(position, 70, 85)
            
            elif section == "outro":
                if step % 2 == 0:
                    hat_on_beat = True
                    fade_factor = 1.0 - ((position - 0.97) / 0.03)
                    hat_vel = safe_vol(get_vol(position, 75, 90) * fade_factor)
            
            if hat_on_beat:
                midi.addNote(3, 9, 42, beat_time, 0.1, hat_vel)
            
            # Add open hi-hat for accents
            if section in ["chorus1", "chorus2", "chorus3"] and step % 4 == 2:
                open_hat_vol = get_vol(position, 80, 95)
                midi.addNote(3, 9, 46, beat_time, 0.2, open_hat_vol)
            
            # Add crash cymbal at important transitions
            if (step == 0 and 
                ((section == "chorus1" and bar == int(total_bars * 0.30)) or
                 (section == "chorus2" and bar == int(total_bars * 0.60)) or
                 (section == "chorus3" and bar == int(total_bars * 0.85)))):
                crash_vol = get_vol(position, 100, 115)
                midi.addNote(3, 9, 49, beat_time, 0.5, crash_vol)  # Crash cymbal
            
            # Tom fills at section transitions
            if ((section == "verse1" and position > 0.29) or
                (section == "verse2" and position > 0.59) or
                (section == "bridge" and position > 0.84)) and bar % 4 == 3 and step >= 8:
                fill_vol = get_vol(position, 90, 105)
                if step == 8:
                    midi.addNote(3, 9, 48, beat_time, 0.1, fill_vol)  # High tom
                elif step == 10:
                    midi.addNote(3, 9, 47, beat_time, 0.1, fill_vol)  # Mid tom
                elif step == 12:
                    midi.addNote(3, 9, 45, beat_time, 0.1, fill_vol)  # Mid-low tom
                elif step == 14:
                    midi.addNote(3, 9, 43, beat_time, 0.1, fill_vol)  # Low tom
    
    # Create output directory
    os.makedirs("output/bands", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_doves_pounding_style(bpm=128, length_minutes=4.5):
    """Generate a track in the style of The Doves' "Pounding"""
    
    try:
        # E minor key works well for this style
        root_note = 52  # E3
        key_name = 'Em'
        
        now = datetime.now()
        filename = f"output/bands/DOVES_POUNDING_STYLE_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_doves_pounding_style(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created Doves 'Pounding'-style track in {key_name} at {bpm} BPM")
            return filename
        else:
            print("Failed to create track.")
            return None
    
    except Exception as e:
        print(f"Error in generate_track: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

# Generate track with your preferred BPM
if __name__ == "__main__":
    print("Starting Doves 'Pounding'-style track generation...")
    # 128 BPM captures the driving energy of the original
    selected_bpm = 128  # Other options: 118, 122, or 138
    filename = generate_doves_pounding_style(bpm=selected_bpm, length_minutes=4.5)
    if filename:
        print(f"Track created successfully: {filename}")
    else:
        print("Failed to create track.")