from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_big_country_remix(output_file: str, length_minutes: float = 5.0, root_note: int = 57):
    """
    Create a 128 BPM early 2000s house remix of "In A Big Country" by Big Country.
    
    Features early 2000s house elements: four-on-the-floor beat, filtered synths,
    pumping bassline, and rolling rhythms while adapting the song's iconic guitar riffs.
    
    Root note 57 = A3 (Similar to original key)
    BPM set to 128 as requested for house style
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = 128  # Early 2000s house tempo
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 81)    # Track 0: Lead Synth (Device ch 1)
    midi.addProgramChange(1, 1, 0, 38)    # Track 1: Bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 91)    # Track 2: Pad/Strings (Device ch 3) 
    # Track 3: Drums (Device ch 10)
    
    # Calculate total bars
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # Chord progression based on In A Big Country
    chord_progression = [
        [0, 4, 7],       # A major (A, C#, E)
        [5, 9, 12],      # D major (D, F#, A)
        [-2, 2, 5],      # G major (G, B, D)
        [0, 4, 7]        # A major again
    ]
    
    # Extended progression for variation
    extended_progression = [
        [0, 4, 7],       # A major
        [5, 9, 12],      # D major
        [-2, 2, 5],      # G major
        [-5, -1, 2]      # E major
    ]
    
    # Main lead pattern based on the iconic guitar riff
    main_riff = [
        0, 2, 4, 7, 4, 2, 0, -5,
        0, 2, 4, 7, 9, 7, 4, 2
    ]
    
    # Secondary riff for the chorus
    chorus_riff = [
        7, 9, 12, 9, 7, 4, 7, 9,
        7, 4, 7, 9, 7, 4, 2, 0
    ]
    
    # Arpeggio pattern for build sections - early 2000s style
    arp_pattern = [
        0, 4, 7, 12, 7, 4, 0, 4,
        7, 12, 7, 4, 0, -5, 0, 4
    ]
    
    # Early 2000s pumping bassline pattern
    bass_pattern = [
        0, 0, 0, 0, 0, 0, 0, 0,
        5, 5, 5, 5, -2, -2, -2, -2
    ]
    
    # Shorter, punchier bass pattern for verses
    verse_bass_pattern = [
        0, -999, 0, -999, 0, -999, 0, -999,
        5, -999, 5, -999, -2, -999, -2, -999
    ]
    
    # House pad pattern - long sustained chords
    pad_pattern = [
        1, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, 0, 0
    ]
    
    # Hi-hat pattern with early 2000s rolling feel
    hihat_pattern = [
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7,
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7
    ]
    
    # Song structure - early 2000s house format
    sections = {
        "intro": (0.0, 0.15),       # Filter-heavy intro
        "verse1": (0.15, 0.30),     # First verse
        "arp_build": (0.30, 0.40),  # Arpeggio build section
        "chorus1": (0.40, 0.55),    # First chorus with full elements
        "break": (0.55, 0.70),      # Early 2000s breakdown
        "verse2": (0.70, 0.80),     # Second verse
        "chorus2": (0.80, 0.95),    # Extended chorus
        "outro": (0.95, 1.0)        # Filtered outro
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
    
    def is_valid_note(note):
        """Check if a note is in valid MIDI range"""
        return 0 <= note <= 127
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_section(position)
        
        # Log progress every 20 bars
        if bar % 20 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Alternate between chord progressions for variation
        if section in ["chorus1", "chorus2"]:
            chord_index = bar % len(extended_progression)
            current_chord = extended_progression[chord_index]
        else:
            chord_index = bar % len(chord_progression)
            current_chord = chord_progression[chord_index]
        
        # Add pads/strings - characteristic of early 2000s house
        for step in range(16):
            if pad_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                # Different pad sounds for different sections
                if section == "intro":
                    # Filtered pads in intro
                    pad_vol = get_vol(position * 2, 60, 75)
                    for note_idx, note in enumerate(current_chord):
                        pad_note = root_note + note + 12  # Up an octave
                        if is_valid_note(pad_note):
                            note_vol = safe_vol(pad_vol - (note_idx * 3))
                            # Full bar pad notes
                            midi.addNote(2, 2, pad_note, beat_time, 4.0, note_vol)
                
                elif section in ["verse1", "verse2"]:
                    # Medium pads in verses
                    pad_vol = get_vol(position, 65, 80)
                    for note_idx, note in enumerate(current_chord):
                        pad_note = root_note + note + 12
                        if is_valid_note(pad_note):
                            note_vol = safe_vol(pad_vol - (note_idx * 3))
                            midi.addNote(2, 2, pad_note, beat_time, 4.0, note_vol)
                
                elif section in ["chorus1", "chorus2"]:
                    # Brighter, fuller pads in chorus - early 2000s style
                    pad_vol = get_vol(position, 70, 85)
                    for note_idx, note in enumerate(current_chord):
                        pad_note = root_note + note + 12
                        if is_valid_note(pad_note):
                            note_vol = safe_vol(pad_vol - (note_idx * 3))
                            midi.addNote(2, 2, pad_note, beat_time, 4.0, note_vol)
                
                elif section == "break":
                    # Filter sweep style pads in breakdown
                    pad_vol = get_vol(position, 60, 75)
                    
                    # Spread chord over wider range for break section
                    octave_shifts = [0, 12, 24]
                    for note_idx, note in enumerate(current_chord):
                        if note_idx < len(octave_shifts):
                            pad_note = root_note + note + octave_shifts[note_idx]
                            if is_valid_note(pad_note):
                                note_vol = safe_vol(pad_vol - (note_idx * 5))
                                midi.addNote(2, 2, pad_note, beat_time, 4.0, note_vol)
                
                elif section == "arp_build":
                    # Subtle pad foundation for arpeggio section
                    pad_vol = get_vol(position, 55, 70)  # Softer to let arps shine
                    for note_idx, note in enumerate(current_chord):
                        if note_idx < 2:  # Just root and third for lighter texture
                            pad_note = root_note + note + 12
                            if is_valid_note(pad_note):
                                note_vol = safe_vol(pad_vol - (note_idx * 3))
                                midi.addNote(2, 2, pad_note, beat_time, 4.0, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS - Early 2000s house beat
            
            # Four-on-the-floor kick drum - essential house element
            if step % 4 == 0:  # Quarter notes
                kick_vol = get_vol(position, 100, 120)  # Strong kicks in 2000s house
                
                if section == "intro" and bar < 4:
                    # Filtered kicks in early intro
                    if bar % 2 == 0:  # Every other bar only
                        midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol - 15)
                elif section == "break" and bar % 2 == 1:
                    # Half time in breakdown
                    if step == 0:
                        midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol - 10)
                else:
                    # Full kicks elsewhere
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Early 2000s house typically had busy hi-hat patterns
            if section != "intro" or bar > 2:  # Start hi-hats after a few bars
                # 16th note hi-hats - characteristic of early 2000s
                hat_vol = safe_vol(int(hihat_pattern[step] * get_vol(position, 70, 95)))
                midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)
                
                # Open hi-hats on offbeats
                if step % 4 == 2 and section not in ["intro", "break"]:
                    open_hat_vol = get_vol(position, 65, 90)
                    midi.addNote(3, 9, 46, beat_time, 0.2, open_hat_vol)
                
                # Add 32nd note hats in choruses for that 2000s rolling feel
                if section in ["chorus1", "chorus2"] and step % 2 == 1 and random.random() > 0.5:
                    roll_vol = get_vol(position, 60, 80)
                    midi.addNote(3, 9, 42, beat_time + 0.125, 0.1, roll_vol)
            
            # Snare/Clap - early 2000s used layered clap and snare
            if step in [4, 12]:
                snare_vol = get_vol(position, 90, 110)
                
                if section == "intro" and bar < 8:
                    # No snares in early intro
                    pass
                elif section == "break" and bar % 2 == 0:
                    # Sparse snares in breakdown
                    if step == 4:  # Only on beat 2
                        midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol - 10)
                else:
                    # Layer snare and clap - very 2000s house
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)  # Snare
                    midi.addNote(3, 9, 39, beat_time + 0.01, 0.2, snare_vol - 10)  # Clap slightly delayed
            
            # BASS - 2000s pumping bassline
            if section == "intro":
                # Filtered bass in intro, coming in gradually
                if bar > 4 and step % 4 == 0:  # Quarter notes after first 4 bars
                    bass_vol = get_vol(position * 2, 70, 90)
                    bass_note = root_note + current_chord[0] - 12
                    if is_valid_note(bass_note):
                        midi.addNote(1, 1, bass_note, beat_time, 0.4, bass_vol)
            
            elif section == "break":
                # Minimal bass in breakdown
                if step % 8 == 0:  # Sparse notes
                    bass_vol = get_vol(position, 70, 85)
                    bass_note = root_note + current_chord[0] - 12
                    if is_valid_note(bass_note):
                        midi.addNote(1, 1, bass_note, beat_time, 0.5, bass_vol)
            
            elif section == "arp_build":
                # Steady bass to support the arpeggios
                if step % 4 == 0:  # Quarter notes
                    bass_vol = get_vol(position, 80, 95)
                    bass_note = root_note + current_chord[0] - 12
                    if is_valid_note(bass_note):
                        midi.addNote(1, 1, bass_note, beat_time, 0.4, bass_vol)
            
            elif section in ["verse1", "verse2"]:
                # Punchier, sparse bass pattern in verses
                if verse_bass_pattern[step] != -999:
                    bass_vol = get_vol(position, 85, 100)
                    bass_offset = verse_bass_pattern[step]
                    
                    # Apply to current chord
                    if bass_offset == 0:
                        bass_note = root_note + current_chord[0] - 12
                    elif bass_offset == 5:
                        bass_note = root_note + 5 - 12  # D note
                    elif bass_offset == -2:
                        bass_note = root_note - 2 - 12  # G note
                    else:
                        bass_note = root_note + bass_offset - 12
                    
                    if is_valid_note(bass_note):
                        midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
            
            else:  # Chorus and outro - full pumping bass
                if step % 2 == 0:  # 8th notes
                    bass_vol = get_vol(position, 90, 110)
                    bass_pattern_idx = (step // 2) % len(bass_pattern)
                    bass_offset = bass_pattern[bass_pattern_idx]
                    
                    # Apply to current chord
                    if bass_offset == 0:
                        bass_note = root_note + current_chord[0] - 12
                    elif bass_offset == 5:
                        bass_note = root_note + 5 - 12  # D note
                    elif bass_offset == -2:
                        bass_note = root_note - 2 - 12  # G note
                    else:
                        bass_note = root_note + bass_offset - 12
                    
                    if is_valid_note(bass_note):
                        note_length = 0.2 if step % 4 == 0 else 0.15  # Slightly shorter offbeats
                        midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # LEAD SYNTH - Adapting the guitar sound to early 2000s synths
            
            if section in ["verse1", "verse2"]:
                # Main riff adapted to 2000s synth sound
                if step % 2 == 0:  # 8th notes
                    riff_idx = step // 2 % len(main_riff)
                    lead_note = root_note + main_riff[riff_idx] + 12  # Up an octave
                    lead_vol = get_vol(position, 80, 95)
                    if is_valid_note(lead_note):
                        # Slightly detached notes for synth feel
                        note_length = 0.3
                        midi.addNote(0, 0, lead_note, beat_time, note_length, lead_vol)
            
            elif section in ["chorus1", "chorus2"]:
                # More intense chorus riff
                if step % 2 == 0:
                    riff_idx = step // 2 % len(chorus_riff)
                    lead_note = root_note + chorus_riff[riff_idx] + 12
                    lead_vol = get_vol(position, 85, 105)
                    if is_valid_note(lead_note):
                        note_length = 0.3
                        midi.addNote(0, 0, lead_note, beat_time, note_length, lead_vol)
                    
                    # Add occasional 5th harmony for richness - early 2000s style
                    if step % 4 == 0:
                        harmony_note = lead_note + 7  # Add a fifth
                        if is_valid_note(harmony_note):
                            midi.addNote(0, 0, harmony_note, beat_time, note_length, lead_vol - 15)
            
            elif section == "arp_build":
                # Classic early 2000s arpeggiated build
                
                # 16th note arpeggios - essential 2000s element
                arp_idx = step % len(arp_pattern)
                arp_offset = arp_pattern[arp_idx]
                
                # Calculate note based on current chord and arp pattern
                if arp_offset == 0 or arp_offset == 12 or arp_offset == -12:
                    # Root notes
                    arp_note = root_note + current_chord[0] + arp_offset
                elif arp_offset == 4 or arp_offset == 16:
                    # Third
                    arp_note = root_note + current_chord[1] + (arp_offset - 4)
                elif arp_offset == 7:
                    # Fifth
                    arp_note = root_note + current_chord[2]
                elif arp_offset == -5:
                    # Down a fourth from root
                    arp_note = root_note + current_chord[0] - 5
                else:
                    # Default to root + offset
                    arp_note = root_note + arp_offset
                
                # Volume varies based on position in pattern - accent first note of each group
                if arp_idx % 4 == 0:
                    arp_vol = get_vol(position, 85, 100)
                else:
                    arp_vol = get_vol(position, 75, 90)
                
                if is_valid_note(arp_note):
                    # Short notes for crisp arpeggio
                    note_length = 0.12
                    midi.addNote(0, 0, arp_note, beat_time, note_length, arp_vol)
            
            elif section == "break":
                # Filtered, atmospheric synth in break
                if step % 8 == 0:
                    lead_idx = step // 8 % 2
                    lead_note = root_note + main_riff[lead_idx * 8] + 24  # Two octaves up
                    lead_vol = get_vol(position, 70, 85)
                    if is_valid_note(lead_note):
                        # Long note for atmosphere
                        midi.addNote(0, 0, lead_note, beat_time, 1.5, lead_vol)
            
            elif section == "intro" and bar > 8:
                # Introduce riff elements in latter half of intro
                if step % 4 == 0:
                    lead_idx = step // 4 % 4
                    lead_note = root_note + main_riff[lead_idx * 2] + 12
                    lead_vol = get_vol(position, 70, 85)
                    if is_valid_note(lead_note):
                        midi.addNote(0, 0, lead_note, beat_time, 0.5, lead_vol)
            
            # EARLY 2000s PERCUSSIVE ELEMENTS
            
            if section in ["chorus1", "chorus2"]:
                # Tambourine on offbeats - common in 2000s house
                if step % 2 == 1:
                    tamb_vol = get_vol(position, 60, 80)
                    midi.addNote(3, 9, 54, beat_time, 0.1, tamb_vol)
                
                # Occasional ride cymbal for energy
                if step % 8 == 6:
                    ride_vol = get_vol(position, 65, 85)
                    midi.addNote(3, 9, 51, beat_time, 0.2, ride_vol)
            
            # Add early 2000s filter sweep transitions
            if ((section == "verse1" and position > 0.29) or 
                (section == "verse2" and position > 0.79) or
                (section == "arp_build" and position > 0.39)) and bar % 4 == 3:
                
                # White noise sweep effect (using cymbal)
                if step == 8:
                    sweep_vol = get_vol(position, 60, 80)
                    midi.addNote(3, 9, 49, beat_time, 2.0, sweep_vol)  # Long crash cymbal
                
                # Tom fills - very 2000s house
                if step >= 12:
                    fill_vol = get_vol(position, 80, 100)
                    if step == 12:
                        midi.addNote(3, 9, 48, beat_time, 0.1, fill_vol)  # High tom
                    elif step == 14:
                        midi.addNote(3, 9, 45, beat_time, 0.1, fill_vol)  # Mid tom
                    elif step == 15:
                        midi.addNote(3, 9, 41, beat_time, 0.1, fill_vol)  # Low tom
    
    # Create output directory
    os.makedirs("output/house_remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_big_country_remix(bpm=128, length_minutes=5.0):
    """Generate a 128 BPM early 2000s house remix of 'In A Big Country'"""
    
    try:
        # A major is close to original key
        root_note = 57  # A3
        key_name = 'A'
        
        now = datetime.now()
        filename = f"output/house_remixes/IN_A_BIG_COUNTRY_REMIX_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_big_country_remix(filename, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created In A Big Country early 2000s house remix in {key_name} at {bpm} BPM")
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
    print("Starting In A Big Country early 2000s house remix generation...")
    filename = generate_big_country_remix(bpm=128, length_minutes=5.0)
    if filename:
        print(f"Remix created successfully: {filename}")
    else:
        print("Failed to create remix.")