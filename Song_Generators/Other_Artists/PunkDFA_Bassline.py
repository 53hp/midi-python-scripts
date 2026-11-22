from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_punk_dfa_bassline(output_file: str, bpm: int = 122, length_minutes: float = 4.0, root_note: int = 50):
    """
    Create a punk-influenced DFA-style bassline inspired by Stereo MCs' "Step It Up"
    with all 4 tracks properly utilized according to specified channel mapping.
    
    Parameters:
    output_file (str): Path for the output MIDI file
    bpm (int): Tempo in beats per minute
    length_minutes (float): Length of the track in minutes
    root_note (int): Root note for the song (50 = D3, works well for punk bass)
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
    # Using D minor as the key
    chord_progression_verse = [
        [0, 3, 7],       # D minor (D, F, A)
        [-2, 1, 5],      # C minor (C, Eb, G)
        [-5, -2, 2],     # A# major (A#, D, F)
        [2, 5, 9]        # F minor (F, Ab, C)
    ]
    
    chord_progression_chorus = [
        [0, 3, 7],       # D minor (D, F, A)
        [5, 8, 12],      # G minor (G, Bb, D)
        [-5, -2, 2],     # A# major (A#, D, F)
        [2, 5, 9]        # F minor (F, Ab, C)
    ]
    
    # Punk-influenced picked bass patterns
    # First pattern - more straight punk style
    punk_bass_pattern1 = [
        0, 0, 0, 0, 3, 3, 3, 3,
        0, 0, 0, 0, 7, 7, 3, 0
    ]
    
    # Second pattern - DFA-influenced with more movement
    dfa_bass_pattern = [
        0, 0, 3, 0, 7, 7, 3, 0,
        0, 0, 3, 0, 7, 3, 0, -2
    ]
    
    # Variation pattern for chorus intensity
    variation_bass_pattern = [
        0, 0, 0, 3, 7, 7, 7, 8,
        7, 5, 3, 0, 3, 5, 7, 5
    ]
    
    # Lead synth pattern - angular, post-punk inspired
    lead_pattern = [
        7, 7, 10, 7, 3, 7, 10, 12,
        7, 7, 10, 7, 3, 0, 3, 7
    ]
    
    # Alternative lead pattern for variation
    alt_lead_pattern = [
        0, 3, 7, 10, 12, 10, 7, 3,
        0, -2, 0, 3, 7, 3, 0, -2
    ]
    
    # Piano stab pattern - DFA disco-punk style
    piano_pattern = [
        1, 0, 0, 0, 1, 0, 0, 0,
        1, 0, 0, 0, 1, 0, 1, 0
    ]
    
    # Song structure - DFA post-punk format
    sections = {
        "intro": (0.0, 0.15),        # Punky bass intro
        "verse1": (0.15, 0.30),      # First verse
        "chorus1": (0.30, 0.45),     # First chorus
        "verse2": (0.45, 0.60),      # Second verse
        "chorus2": (0.60, 0.75),     # Second chorus
        "breakdown": (0.75, 0.85),   # Bass-focused breakdown
        "chorus3": (0.85, 0.95),     # Final chorus
        "outro": (0.95, 1.0)         # Brief outro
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
        if section in ["verse1", "verse2"]:
            current_chord = chord_progression_verse[chord_index]
        else:
            current_chord = chord_progression_chorus[chord_index]
        
        # Add piano/synth stabs (Track 2) - DFA style
        for step in range(16):
            if piano_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                # Different intensities for different sections
                if section == "intro":
                    # Minimal piano in intro
                    if step == 0 and bar % 2 == 0:
                        piano_vol = get_vol(position, 60, 75)
                        for note_idx, note in enumerate(current_chord):
                            piano_note = root_note + note + 12
                            if is_valid_note(piano_note):
                                # Ensure integer volume
                                note_vol = safe_vol(piano_vol - (note_idx * 5))
                                midi.addNote(2, 2, piano_note, beat_time, 0.2, note_vol)
                
                elif section in ["verse1", "verse2"]:
                    # Sparse, punchy stabs in verses
                    piano_vol = get_vol(position, 65, 80)
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if is_valid_note(piano_note):
                            # Ensure integer volume
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.15, note_vol)  # Short for punk feel
                
                elif section in ["chorus1", "chorus2", "chorus3"]:
                    # Fuller stabs in chorus
                    piano_vol = get_vol(position, 75, 90)
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if is_valid_note(piano_note):
                            # Ensure integer volume
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.2, note_vol)
                
                elif section == "breakdown":
                    # Atmospheric pads in breakdown
                    if step == 0:
                        piano_vol = get_vol(position, 60, 75)
                        for note_idx, note in enumerate(current_chord):
                            # Spread chord over octaves
                            octave_shift = 0 if note_idx != 1 else 12
                            piano_note = root_note + note + octave_shift
                            if is_valid_note(piano_note):
                                # Ensure integer volume
                                note_vol = safe_vol(piano_vol - (note_idx * 4))
                                midi.addNote(2, 2, piano_note, beat_time, 2.0, note_vol)  # Longer for atmosphere
                
                elif section == "outro":
                    # Final stabs
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)  # Calculate fade out factor
                    piano_vol = safe_vol(get_vol(position, 70, 85) * fade_factor)  # Apply fade & ensure integer
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if is_valid_note(piano_note):
                            # Ensure integer volume
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.3, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # LEAD SYNTH (Track 0) - angular post-punk lead elements
            if section == "intro":
                # Sparse, atmospheric hints in intro
                if bar > total_bars * 0.05 and step % 8 == 0:
                    lead_idx = (bar % 2 * 4 + step // 8) % 4
                    lead_note = root_note + lead_pattern[lead_idx * 2] + 12  # Up an octave for brightness
                    lead_vol = get_vol(position, 70, 85)
                    if is_valid_note(lead_note):
                        midi.addNote(0, 0, lead_note, beat_time, 0.5, lead_vol)
            
            elif section in ["verse1", "verse2"]:
                # Angular DFA-style lead elements during verses (minimal)
                if step % 8 == 0:
                    lead_idx = (bar * 2 + step // 8) % len(lead_pattern)
                    lead_note = root_note + lead_pattern[lead_idx] + 12
                    lead_vol = get_vol(position, 75, 90)
                    if is_valid_note(lead_note):
                        midi.addNote(0, 0, lead_note, beat_time, 0.3, lead_vol)
            
            elif section in ["chorus1", "chorus2", "chorus3"]:
                # More prominent lead in chorus
                if step % 4 == 0:
                    lead_idx = (bar * 4 + step // 4) % len(alt_lead_pattern)
                    lead_note = root_note + alt_lead_pattern[lead_idx] + 12
                    lead_vol = get_vol(position, 80, 95)
                    if is_valid_note(lead_note):
                        midi.addNote(0, 0, lead_note, beat_time, 0.25, lead_vol)
            
            elif section == "breakdown":
                # Atmospheric, textural lead elements
                if step % 8 == 0:
                    lead_idx = bar % 4
                    # Use chord tones for breakdown
                    chord_tone = current_chord[lead_idx % len(current_chord)]
                    lead_note = root_note + chord_tone + 24  # Two octaves up
                    lead_vol = get_vol(position, 70, 85)
                    if is_valid_note(lead_note):
                        midi.addNote(0, 0, lead_note, beat_time, 1.0, lead_vol)
            
            elif section == "outro":
                # Echo elements of main lead
                if step % 4 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    lead_idx = step // 4 % 4
                    lead_note = root_note + lead_pattern[lead_idx * 4] + 12
                    # Ensure integer volume with fade
                    lead_vol = safe_vol(get_vol(position, 70, 85) * fade_factor)
                    if is_valid_note(lead_note):
                        midi.addNote(0, 0, lead_note, beat_time, 0.4, lead_vol)
            
            # BASS - focus on punk DFA bassline (Track 1)
            bass_on_beat = False
            bass_note = 0
            bass_vol = 0
            
            # Different bass patterns for different sections
            if section == "intro":
                # Simple punk bass intro
                if step % 2 == 0:  # 8th notes
                    bass_idx = step // 2 % 8
                    bass_note = root_note + punk_bass_pattern1[bass_idx] - 12
                    bass_vol = get_vol(position, 90, 105)
                    bass_on_beat = True
            
            elif section in ["verse1", "verse2"]:
                # Main verse pattern - picked punk style
                if step % 2 == 0:  # 8th notes
                    if bar % 2 == 0:  # Alternate between patterns
                        bass_idx = step // 2 % 8
                        bass_offset = punk_bass_pattern1[bass_idx]
                    else:
                        bass_idx = step // 2 % 8
                        bass_offset = dfa_bass_pattern[bass_idx]
                    
                    # Adjust note based on current chord
                    if bass_offset == 0:
                        bass_note = root_note + current_chord[0] - 12  # Root note of chord
                    else:
                        bass_note = root_note + bass_offset - 12
                    
                    bass_vol = get_vol(position, 90, 105)
                    bass_on_beat = True
            
            elif section in ["chorus1", "chorus2", "chorus3"]:
                # More energetic chorus pattern
                if step % 2 == 0:  # 8th notes
                    # Use more varied pattern in chorus
                    bass_idx = step // 2 % 8
                    bass_offset = variation_bass_pattern[bass_idx]
                    
                    # Adjust for current chord
                    if bass_offset == 0:
                        bass_note = root_note + current_chord[0] - 12
                    else:
                        bass_note = root_note + bass_offset - 12
                    
                    # Every 4th note is accented (punk style)
                    if step % 8 == 0:
                        bass_vol = get_vol(position, 100, 120)  # Louder accents
                    else:
                        bass_vol = get_vol(position, 90, 105)
                    
                    bass_on_beat = True
            
            elif section == "breakdown":
                # Focus on bass - more space between notes
                if step % 4 == 0:  # Quarter notes
                    bass_idx = step // 4 % 4
                    
                    # Simpler pattern but with full range of the chord
                    if bass_idx == 0:
                        bass_note = root_note + current_chord[0] - 12  # Root
                    elif bass_idx == 1:
                        bass_note = root_note + current_chord[1] - 12  # Third
                    elif bass_idx == 2:
                        bass_note = root_note + current_chord[2] - 12  # Fifth
                    else:
                        bass_note = root_note + current_chord[0]  # Root octave up
                    
                    bass_vol = get_vol(position, 95, 110)
                    bass_on_beat = True
            
            elif section == "outro":
                # Fade out with simple pattern
                if step % 2 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    bass_note = root_note + current_chord[0] - 12
                    # Ensure integer volume with fade
                    bass_vol = safe_vol(get_vol(position, 85, 100) * fade_factor)
                    bass_on_beat = True
            
            # Add the bass note if needed
            if bass_on_beat and is_valid_note(bass_note):
                # Adjust note length for different articulations
                if section in ["intro", "verse1", "verse2"]:
                    note_length = 0.18  # Shorter, punchier notes for punk feel
                elif section == "breakdown":
                    note_length = 0.3  # Longer notes in breakdown
                else:
                    note_length = 0.22  # Medium for chorus
                
                midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # DRUMS (Track 3) - DFA post-punk style
            
            # Kick drum patterns
            kick_on_beat = False
            if section == "intro":
                # Basic punk kick pattern
                if step % 4 == 0 or (step % 8 == 6 and bar % 2 == 1):
                    kick_on_beat = True
            
            elif section in ["verse1", "verse2"]:
                # Classic punk four-on-the-floor with occasional variation
                if step % 4 == 0 or (bar % 4 == 3 and step % 8 == 6):
                    kick_on_beat = True
            
            elif section in ["chorus1", "chorus2", "chorus3"]:
                # More driving kick pattern
                if step % 4 == 0 or step % 8 == 6:
                    kick_on_beat = True
            
            elif section == "breakdown":
                # Sparser pattern for breakdown
                if step % 8 == 0:
                    kick_on_beat = True
            
            elif section == "outro":
                # Simple pattern fading out
                if step % 4 == 0:
                    kick_on_beat = True
            
            if kick_on_beat:
                kick_vol = get_vol(position, 95, 110)
                # Apply fade out in outro
                if section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    # Ensure integer volume with fade
                    kick_vol = safe_vol(kick_vol * fade_factor)
                midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Hi-hat pattern - punk energy
            if section != "breakdown" or beat_time % 2 == 0:
                hat_on_beat = False
                hat_vel = 0
                
                if section == "intro":
                    if step % 2 == 0:  # 8th notes
                        hat_on_beat = True
                        hat_vel = get_vol(position, 70, 85)
                
                elif section in ["verse1", "verse2"]:
                    if step % 2 == 0:  # 8th notes
                        hat_on_beat = True
                        # Accent certain hi-hats
                        if step % 4 == 0:
                            hat_vel = get_vol(position, 80, 95)
                        else:
                            hat_vel = get_vol(position, 70, 85)
                
                elif section in ["chorus1", "chorus2", "chorus3"]:
                    # Faster hi-hats in chorus
                    hat_on_beat = True
                    if step % 4 == 0:
                        hat_vel = get_vol(position, 85, 100)
                    else:
                        hat_vel = get_vol(position, 75, 90)
                
                elif section == "breakdown":
                    # Sparse hi-hats
                    if step % 4 == 0:
                        hat_on_beat = True
                        hat_vel = get_vol(position, 65, 80)
                
                elif section == "outro":
                    # Fading pattern
                    if step % 2 == 0:
                        hat_on_beat = True
                        fade_factor = 1.0 - ((position - 0.95) / 0.05)
                        # Ensure integer volume with fade
                        hat_vel = safe_vol(get_vol(position, 70, 85) * fade_factor)
                
                if hat_on_beat:
                    midi.addNote(3, 9, 42, beat_time, 0.1, hat_vel)
            
            # Snare pattern
            if step in [4, 12]:  # Standard backbeat
                snare_on = False
                snare_vol = 0
                
                if section == "intro" and bar > total_bars * 0.05:
                    snare_on = True
                    snare_vol = get_vol(position, 80, 95)
                elif section in ["verse1", "verse2", "chorus1", "chorus2", "chorus3"]:
                    snare_on = True
                    snare_vol = get_vol(position, 90, 105)
                elif section == "breakdown" and step == 12:  # Half-time feel
                    snare_on = True
                    snare_vol = get_vol(position, 85, 100)
                elif section == "outro":
                    snare_on = True
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    # Ensure integer volume with fade
                    snare_vol = safe_vol(get_vol(position, 85, 100) * fade_factor)
                
                if snare_on:
                    midi.addNote(3, 9, 40, beat_time, 0.2, snare_vol)
            
            # Tom fills at section transitions
            if bar % 8 == 7 and step >= 12:
                # Only at the end of 8-bar phrases
                if (section in ["verse1", "chorus1", "verse2"] and step >= 12) or \
                   (section == "breakdown" and bar % 4 == 3 and step >= 8):
                    fill_vol = get_vol(position, 85, 100)
                    if step == 12:
                        midi.addNote(3, 9, 48, beat_time, 0.1, fill_vol)  # High tom
                    elif step == 14:
                        midi.addNote(3, 9, 45, beat_time, 0.1, fill_vol)  # Mid tom
                    elif step == 15:
                        midi.addNote(3, 9, 41, beat_time, 0.1, fill_vol)  # Low tom
    
    # Create output directory
    os.makedirs("output/basslines", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_punk_dfa_bassline(bpm=122, length_minutes=4.0):
    """Generate a punk DFA-style bassline track"""
    
    try:
        # D minor is a good key for punk
        root_note = 50  # D3
        key_name = 'Dm'
        
        now = datetime.now()
        filename = f"output/basslines/PUNK_DFA_BASSLINE_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_punk_dfa_bassline(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created punk DFA-style bassline in {key_name} at {bpm} BPM")
            return filename
        else:
            print("Failed to create bassline.")
            return None
    
    except Exception as e:
        print(f"Error in generate_bassline: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

# Generate bassline with your preferred BPM
if __name__ == "__main__":
    print("Starting punk DFA-style bassline generation...")
    # Selecting 122 BPM as it works well for DFA-style, but can be adjusted
    selected_bpm = 122  # Other options: 118, 128, or 138
    filename = generate_punk_dfa_bassline(bpm=selected_bpm, length_minutes=4.0)
    if filename:
        print(f"Bassline created successfully: {filename}")
    else:
        print("Failed to create bassline.")