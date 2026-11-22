from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_ready_for_the_floor_remix(output_file: str, length_minutes: float = 4.0, root_note: int = 59):
    """
    Create a 128 BPM house remix of "Ready for the Floor" by Hot Chip.
    
    Features classic house elements: four-on-the-floor beat, piano stabs,
    synth bass, and filtered synth elements, while keeping the iconic melodic hooks.
    
    Root note 59 = B3 (Similar to original key)
    BPM set to 128 as requested for house style
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = 128  # House tempo
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 81)    # Track 0: Lead Synth (Device ch 1)
    midi.addProgramChange(1, 1, 0, 38)    # Track 1: Synth Bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Piano (Device ch 3) - for house stabs
    # Track 3: Drums (Device ch 10)
    
    # Calculate total bars
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # Chord progression based on Ready for the Floor
    chord_progression = [
        [0, 4, 7],      # B major (B, D#, F#)
        [7, 11, 14],    # F# major (F#, A#, C#)
        [9, 12, 16],    # G# minor (G#, B, D#)
        [4, 8, 11]      # E major (E, G#, B)
    ]
    
    # Main synth hook pattern inspired by the original
    main_melody = [
        0, 2, 4, 7, 9, 7, 4, 2,
        0, 2, 4, 7, 9, 11, 7, 4
    ]
    
    # Secondary hook for variation
    secondary_melody = [
        4, 7, 9, 11, 12, 11, 9, 7,
        4, 7, 9, 11, 12, 9, 7, 4
    ]
    
    # Acid-style bass pattern - inspired by Hot Chip's electronic style
    bass_pattern = [
        0, 0, 0, 0, 4, 4, 4, 4,
        7, 7, 7, 7, 0, 0, 0, 0
    ]
    
    # Alternate bass pattern for variation
    alt_bass_pattern = [
        0, 0, 4, 0, 4, 0, 7, 4,
        7, 7, 4, 7, 0, 0, 4, 0
    ]
    
    # Piano/synth stab pattern - classic house
    piano_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 1, 0
    ]
    
    # Hi-hat pattern with house feel
    hihat_pattern = [
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7,
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7
    ]
    
    # Song structure - standard house format with electronic flair
    sections = {
        "intro": (0.0, 0.15),       # DJ-friendly intro - drums + minimal elements
        "verse1": (0.15, 0.30),     # First verse
        "buildup": (0.30, 0.40),    # Buildup
        "chorus1": (0.40, 0.55),    # First chorus with full elements
        "break": (0.55, 0.70),      # Breakdown/bridge section
        "verse2": (0.70, 0.80),     # Second verse
        "chorus2": (0.80, 0.95),    # Extended chorus
        "outro": (0.95, 1.0)        # DJ-friendly outro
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
        
        # Log progress every 20 bars
        if bar % 20 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Get current chord based on progression
        chord_index = bar % len(chord_progression)
        current_chord = chord_progression[chord_index]
        
        # Add piano stabs - classic house element
        for step in range(16):
            if piano_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                # Different intensities for different sections
                if section == "intro":
                    # Sparse piano in intro
                    if bar > total_bars * 0.07:  # Start after first few bars
                        piano_vol = get_vol(position, 60, 75)
                        for note_idx, note in enumerate(current_chord):
                            piano_note = root_note + note + 12  # Up an octave
                            if 0 <= piano_note <= 127:
                                note_vol = safe_vol(piano_vol - (note_idx * 5))
                                midi.addNote(2, 2, piano_note, beat_time, 0.1, note_vol)
                
                elif section in ["verse1", "verse2"]:
                    # More defined stabs in verses
                    piano_vol = get_vol(position, 70, 85)
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.1, note_vol)
                
                elif section in ["chorus1", "chorus2"]:
                    # Fuller stabs in chorus
                    piano_vol = get_vol(position, 80, 95)
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.1, note_vol)
                
                elif section == "break":
                    # Atmospheric, softer stabs in breakdown
                    piano_vol = get_vol(position, 65, 80)
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.3, note_vol)  # Longer notes
                
                elif section == "buildup":
                    # Building intensity in stabs
                    section_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    piano_vol = get_vol(section_progress, 70, 90)
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.1, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS - House beat with electronic flair
            
            # Four-on-the-floor kick drum - essential house element
            if step % 4 == 0:  # Quarter notes
                kick_vol = get_vol(position, 100, 115)
                
                if section == "intro" and bar < 4:
                    # Sparser kicks in early intro
                    if bar % 2 == 0:  # Every other bar only
                        midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol - 15)
                elif section == "break" and bar % 2 == 1:
                    # Half time in breakdown
                    if step == 0:
                        midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol - 10)
                else:
                    # Full kicks elsewhere
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Add syncopated kicks for Hot Chip's electronic feel
            if section in ["chorus1", "chorus2"] and step == 10:  # Syncopated kick
                kick_vol = get_vol(position, 90, 105)
                midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Hi-hats - continuous house pattern
            if section != "intro" or bar > 2:  # Start hi-hats after a few bars
                hat_vol = safe_vol(int(hihat_pattern[step] * get_vol(position, 70, 95)))
                midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)
                
                # Add open hi-hats on offbeats for house groove
                if step % 4 == 2 and section not in ["intro", "break"]:
                    open_hat_vol = get_vol(position, 60, 85)
                    midi.addNote(3, 9, 46, beat_time, 0.2, open_hat_vol)
            
            # Snare/Clap - on beats 2 and 4, with electronic percussion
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
                    # Full snares elsewhere
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)
                    
                    # Layer with electronic clap in chorus for Hot Chip feel
                    if section in ["chorus1", "chorus2"]:
                        midi.addNote(3, 9, 39, beat_time + 0.01, 0.1, snare_vol - 15)
            
            # BASS - Electronic synth bass inspired by Hot Chip's sound
            if section == "intro":
                # Simpler bass in intro, coming in gradually
                if bar > 4 and step % 4 == 0:  # Quarter notes after first 4 bars
                    bass_vol = get_vol(position, 75, 90)
                    bass_note = root_note + current_chord[0] - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.4, bass_vol)
            
            elif section == "break":
                # Minimal bass in breakdown
                if step % 8 == 0:  # Sparse, eighth notes
                    bass_vol = get_vol(position, 70, 85)
                    bass_note = root_note + current_chord[0] - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.5, bass_vol)
            
            elif section == "buildup":
                # Gradually intensifying bassline
                section_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                if step % 2 == 0:  # 8th notes
                    bass_vol = get_vol(section_progress, 80, 100)
                    
                    # Use more notes as we build
                    note_density = min(8, int(1 + section_progress * 7))
                    if step % (16 // note_density) == 0:
                        bass_note = root_note + alt_bass_pattern[step // 2 % 8] - 12
                        if 0 <= bass_note <= 127:
                            midi.addNote(1, 1, bass_note, beat_time, 0.2, bass_vol)
            
            else:  # Main sections - full electronic bass
                if step % 2 == 0:  # 8th notes
                    bass_vol = get_vol(position, 90, 110)
                    
                    # Alternate between patterns for more electronic feel
                    if section == "verse1" or (section == "verse2" and bar % 2 == 0):
                        bass_pattern_idx = step // 2 % len(bass_pattern)
                        bass_offset = bass_pattern[bass_pattern_idx]
                    else:  # More varied pattern in chorus and some verses
                        bass_pattern_idx = step // 2 % len(alt_bass_pattern)
                        bass_offset = alt_bass_pattern[bass_pattern_idx]
                    
                    # Adjust for current chord
                    if bass_offset == 0:
                        bass_note = root_note + current_chord[0] - 12
                    else:
                        bass_note = root_note + bass_offset - 12
                    
                    if 0 <= bass_note <= 127:
                        note_length = 0.2 if step % 4 == 0 else 0.15  # Slightly shorter offbeats
                        midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # LEAD SYNTH - Hot Chip's distinctive lead synth sounds
            
            if section in ["verse1", "verse2"]:
                # Main melody line on 8th notes
                if step % 2 == 0:
                    melody_idx = step // 2 % len(main_melody)
                    melody_note = root_note + main_melody[melody_idx]
                    melody_vol = get_vol(position, 80, 95)
                    if 0 <= melody_note <= 127:
                        # Add slightly different note lengths for groove
                        note_length = 0.3 if step % 4 == 0 else 0.25
                        midi.addNote(0, 0, melody_note, beat_time, note_length, melody_vol)
            
            elif section in ["chorus1", "chorus2"]:
                # More intense chorus melody
                if step % 2 == 0:
                    # Alternate between melodies for more interest
                    if bar % 2 == 0:
                        melody_idx = step // 2 % len(main_melody)
                        melody_note = root_note + main_melody[melody_idx]
                    else:
                        melody_idx = step // 2 % len(secondary_melody)
                        melody_note = root_note + secondary_melody[melody_idx]
                    
                    melody_vol = get_vol(position, 85, 105)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.25, melody_vol)
                        
                    # Add occasional octave doubling for intensity
                    if step % 4 == 0:
                        octave_note = melody_note + 12  # Up an octave
                        if 0 <= octave_note <= 127:
                            midi.addNote(0, 0, octave_note, beat_time, 0.25, melody_vol - 20)
            
            elif section == "buildup":
                # Rising filter effect common in house music
                section_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                if step % 2 == 0:
                    melody_idx = step // 2 % len(main_melody)
                    # Create rising effect with pitch shift
                    pitch_shift = int(section_progress * 7)  # Up to a fifth
                    melody_note = root_note + main_melody[melody_idx] + pitch_shift
                    melody_vol = get_vol(section_progress, 75, 100)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.2, melody_vol)
            
            elif section == "break":
                # Sparse, atmospheric melody hits
                if step % 8 == 0:
                    melody_idx = (bar % 4 * 2 + step // 8) % len(secondary_melody)
                    melody_note = root_note + secondary_melody[melody_idx] + 12  # Up an octave
                    melody_vol = get_vol(position, 70, 90)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 1.0, melody_vol)
            
            elif section == "intro" and bar > 8:
                # Introduce melody hints in latter half of intro
                if step % 8 == 0:
                    melody_idx = step // 8 % 4
                    melody_note = root_note + main_melody[melody_idx * 4]
                    melody_vol = get_vol(position, 65, 80)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.4, melody_vol)
            
            # Additional electronic house percussion elements
            
            if section in ["chorus1", "chorus2"]:
                # Electronic percussion elements on offbeats
                if step % 2 == 1:
                    perc_vol = get_vol(position, 60, 75)
                    
                    # Alternate between percussion types for variety
                    if bar % 2 == 0:
                        # Tambourine
                        midi.addNote(3, 9, 54, beat_time, 0.1, perc_vol)
                    else:
                        # Rimshot for electronic feel
                        midi.addNote(3, 9, 37, beat_time, 0.1, perc_vol)
            
            # Add special electronic fills at transitions
            if ((section == "verse1" and position > 0.29) or 
                (section == "verse2" and position > 0.79) or
                (section == "buildup" and position > 0.39)) and bar % 4 == 3 and step >= 12:
                
                fill_vol = get_vol(position, 80, 100)
                if step == 12:
                    midi.addNote(3, 9, 48, beat_time, 0.1, fill_vol)  # High tom
                elif step == 14:
                    midi.addNote(3, 9, 45, beat_time, 0.1, fill_vol)  # Mid tom
                elif step == 15:
                    midi.addNote(3, 9, 41, beat_time, 0.1, fill_vol + 5)  # Low tom (slightly louder)
    
    # Create output directory
    os.makedirs("output/house_remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_ready_for_the_floor_remix(bpm=128, length_minutes=4.0):
    """Generate a 128 BPM house remix of 'Ready for the Floor'"""
    
    try:
        # B major is close to original key
        root_note = 59  # B3
        key_name = 'B'
        
        now = datetime.now()
        filename = f"output/house_remixes/READY_FOR_THE_FLOOR_REMIX_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_ready_for_the_floor_remix(filename, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created Ready for the Floor house remix in {key_name} at {bpm} BPM")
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
    print("Starting Ready for the Floor house remix generation...")
    filename = generate_ready_for_the_floor_remix(bpm=128, length_minutes=4.0)
    if filename:
        print(f"Remix created successfully: {filename}")
    else:
        print("Failed to create remix.")