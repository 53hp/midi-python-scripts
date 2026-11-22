from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_with_or_without_you_house_remix(output_file: str, bpm: int = 128, length_minutes: float = 5.0, root_note: int = 55):
    """
    Create a 90s house remix of "With or Without You"
    
    Parameters:
    output_file (str): Path for the output MIDI file
    bpm (int): Tempo in beats per minute (128 BPM works well for 90s house)
    length_minutes (float): Length of the track in minutes
    root_note (int): Root note for the song (55 = G3, original key)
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
    
    # Define chord progression inspired by the original
    chord_progression = [
        [0, 4, 7],      # G major (G, B, D)
        [3, 7, 10],     # Bb major (Bb, D, F)
        [5, 9, 12],     # C major (C, E, G)
        [-2, 2, 5]      # F major (F, A, C)
    ]
    
    # Alternate chord progression for bridge/breakdown
    alt_chord_progression = [
        [0, 4, 7, 11],  # Gmaj7 (G, B, D, F#)
        [3, 7, 10, 14], # Bbmaj7 (Bb, D, F, A)
        [5, 9, 12, 16], # Cmaj7 (C, E, G, B)
        [-2, 2, 5, 9]   # Fmaj7 (F, A, C, E)
    ]
    
    # Main bass pattern inspired by the original bass but with house feel
    bass_pattern = [
        0, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 5, 5, 5, 5
    ]
    
    # Alt bass pattern for variations
    alt_bass_pattern = [
        0, 0, 0, 5, 7, 5, 0, 0,
        0, 0, 0, 5, 7, 5, 3, 0
    ]
    
    # Piano/synth stab pattern - 90s house style
    piano_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 0, 0
    ]
    
    # Lead/pad patterns inspired by the guitar line and vocal melody
    lead_pattern = [
        7, 7, 7, 7, 5, 5, 4, 4,
        0, 0, 0, 0, 2, 2, 4, 4
    ]
    
    # Long sustained notes for atmospheric pads
    pad_pattern = [
        7, -999, -999, -999, 5, -999, -999, -999,
        0, -999, -999, -999, 2, -999, -999, -999
    ]
    
    # Song structure - 90s house format
    sections = {
        "intro": (0.0, 0.15),        # DJ-friendly intro
        "build1": (0.15, 0.25),      # First building section
        "verse1": (0.25, 0.40),      # First verse section
        "chorus1": (0.40, 0.50),     # First chorus
        "breakdown": (0.50, 0.65),   # Atmospheric breakdown
        "build2": (0.65, 0.70),      # Second build
        "verse2": (0.70, 0.80),      # Second verse
        "chorus2": (0.80, 0.95),     # Extended final chorus
        "outro": (0.95, 1.0)         # DJ-friendly outro
    }
    
    def get_section(pos):
        """Determine which section the current position is in"""
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "outro"
    
    def safe_vol(vol):
        """Ensure volume is within valid MIDI range (0-127) and is an integer"""
        return max(0, min(127, int(vol)))
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position in the track"""
        return safe_vol(start + (pos * (end - start)))
    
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
        
        # Get current chord based on section
        chord_index = bar % len(chord_progression)
        if section == "breakdown":
            current_chord = alt_chord_progression[chord_index]
        else:
            current_chord = chord_progression[chord_index]
        
        # Add piano/synth stabs (Track 2) - 90s house style
        for step in range(16):
            if piano_pattern[step] == 1:
                beat_time = time + step * 0.25
                piano_vol = 0
                
                if section == "intro":
                    if bar > total_bars * 0.05:  # Fade in piano
                        piano_vol = get_vol(position * 2, 60, 75)
                elif section in ["build1", "build2"]:
                    # Gradually increasing brightness
                    build_progress = min(1.0, (position - sections[section][0]) / (sections[section][1] - sections[section][0]))
                    piano_vol = get_vol(position, 65 + int(build_progress * 15), 80 + int(build_progress * 15))
                elif section in ["verse1", "verse2"]:
                    piano_vol = get_vol(position, 75, 90)
                elif section in ["chorus1", "chorus2"]:
                    piano_vol = get_vol(position, 85, 100)
                elif section == "breakdown":
                    piano_vol = get_vol(position, 65, 80)
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    piano_vol = safe_vol(get_vol(position, 70, 85) * fade_factor)
                
                # Add chord tones
                for note_idx, note in enumerate(current_chord[:min(len(current_chord), 3)]):
                    piano_note = root_note + note + 12
                    if is_valid_note(piano_note):
                        note_vol = safe_vol(piano_vol - (note_idx * 5))
                        note_length = 0.2 if section not in ["breakdown"] else 1.5
                        midi.addNote(2, 2, piano_note, beat_time, note_length, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # LEAD SYNTH (Track 0) - Inspired by guitar arpeggios and vocal melody
            lead_on = False
            lead_note = 0
            lead_vol = 0
            
            if section == "intro":
                # Sparse atmospheric elements
                if bar > total_bars * 0.08 and step % 8 == 0:
                    lead_on = True
                    lead_idx = (step // 8) % 2
                    lead_note = root_note + pad_pattern[lead_idx * 8]
                    if lead_note != root_note - 999:  # Skip -999 placeholder
                        lead_vol = get_vol(position, 70, 85)
            elif section == "build1" and step % 4 == 0:
                lead_on = True
                lead_idx = step // 4 % 4
                lead_note = root_note + lead_pattern[lead_idx * 4]
                build_progress = min(1.0, (position - sections[section][0]) / (sections[section][1] - sections[section][0]))
                lead_vol = get_vol(position, 75 + int(build_progress * 15), 90)
            elif section in ["verse1", "verse2"] and step % 2 == 0:
                lead_on = True
                lead_idx = step // 2 % len(lead_pattern)
                lead_note = root_note + lead_pattern[lead_idx]
                lead_vol = get_vol(position, 80, 95)
            elif section in ["chorus1", "chorus2"] and step % 2 == 0:
                lead_on = True
                lead_idx = step // 2 % len(lead_pattern)
                lead_note = root_note + lead_pattern[lead_idx]
                lead_vol = get_vol(position, 85, 100)
            elif section == "breakdown" and step % 4 == 0:
                lead_on = True
                lead_idx = step // 4 % 4
                pad_note = root_note + pad_pattern[lead_idx * 4]
                if pad_note != root_note - 999:  # Skip -999 placeholder
                    lead_note = pad_note + 12  # Up an octave
                    lead_vol = get_vol(position, 70, 85)
            elif section == "build2" and step % 2 == 0:
                lead_on = True
                lead_idx = step // 2 % 8
                lead_note = root_note + lead_pattern[lead_idx]
                build_progress = min(1.0, (position - sections[section][0]) / (sections[section][1] - sections[section][0]))
                lead_vol = get_vol(position, 75 + int(build_progress * 20), 95)
            elif section == "outro" and step % 4 == 0:
                lead_on = True
                fade_factor = 1.0 - ((position - 0.95) / 0.05)
                lead_idx = step // 4 % 4
                lead_note = root_note + lead_pattern[lead_idx * 4]
                lead_vol = safe_vol(get_vol(position, 70, 85) * fade_factor)
            
            if lead_on and is_valid_note(lead_note) and lead_note != root_note - 999:
                note_length = 1.5 if section == "breakdown" else (0.4 if section in ["verse1", "verse2"] else 0.3)
                midi.addNote(0, 0, lead_note, beat_time, note_length, lead_vol)
            
            # BASS (Track 1) - House style bassline
            bass_on = False
            bass_note = 0
            bass_vol = 0
            
            if section == "intro" and bar > total_bars * 0.05 and step % 4 == 0:
                bass_on = True
                bass_note = root_note + current_chord[0] - 12
                bass_vol = get_vol(position * 2, 80, 95)
            elif section in ["build1", "build2", "verse1", "verse2", "chorus1", "chorus2"] and step % 2 == 0:
                bass_on = True
                
                # Choose different bass patterns for different sections
                if section in ["verse1", "verse2"]:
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
                
                if section in ["build1", "build2"]:
                    build_progress = min(1.0, (position - sections[section][0]) / (sections[section][1] - sections[section][0]))
                    bass_vol = get_vol(position, 85 + int(build_progress * 10), 100)
                elif section in ["verse1", "verse2"]:
                    bass_vol = get_vol(position, 90, 105)
                else:  # chorus
                    bass_vol = get_vol(position, 95, 110)
            elif section == "breakdown" and step % 4 == 0:
                bass_on = True
                bass_note = root_note + current_chord[0] - 12
                bass_vol = get_vol(position, 85, 100)
            elif section == "outro" and step % 2 == 0:
                bass_on = True
                fade_factor = 1.0 - ((position - 0.95) / 0.05)
                bass_note = root_note + current_chord[0] - 12
                bass_vol = safe_vol(get_vol(position, 85, 100) * fade_factor)
            
            if bass_on and is_valid_note(bass_note):
                note_length = 0.24 if section in ["chorus1", "chorus2"] else (0.35 if section == "breakdown" else 0.22)
                midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # DRUMS (Track 3) - Classic 90s house beat
            
            # Four-on-the-floor kick drum - standard house
            if step % 4 == 0:
                kick_vol = get_vol(position, 100, 115)
                
                # Adjust for intro and outro
                if section == "intro" and bar < total_bars * 0.05:
                    # Sparser kicks in early intro
                    if bar % 2 == 0:
                        midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol - 10)
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    kick_vol = safe_vol(kick_vol * fade_factor)
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
                elif section == "breakdown":
                    # Lighter kicks in breakdown
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol - 15)
                else:
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Snare/clap pattern - classic house on 2 and 4
            if step in [4, 12] and (section != "intro" or bar > total_bars * 0.05):
                snare_vol = get_vol(position, 90, 105)
                
                if section in ["chorus1", "chorus2"]:
                    # Layer snare and clap in chorus
                    midi.addNote(3, 9, 40, beat_time, 0.2, safe_vol(snare_vol - 10))  # Snare
                    midi.addNote(3, 9, 39, beat_time + 0.01, 0.2, snare_vol)  # Clap
                elif section == "breakdown":
                    # Just clap in breakdown - softer
                    midi.addNote(3, 9, 39, beat_time, 0.2, safe_vol(snare_vol - 15))
                else:
                    # Just clap in other sections - classic house
                    midi.addNote(3, 9, 39, beat_time, 0.2, snare_vol)
                
                # Apply fade in outro
                if section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    snare_vol = safe_vol(snare_vol * fade_factor)
                    midi.addNote(3, 9, 39, beat_time, 0.2, snare_vol)
            
            # Hi-hat pattern - classic house
            if (section != "intro" or bar > total_bars * 0.03) and section != "breakdown":
                hat_vol = 0
                
                if step % 2 == 0:  # 8th notes
                    hat_vol = get_vol(position, 80, 95) if step % 4 == 0 else get_vol(position, 70, 85)
                    
                    if section == "outro":
                        fade_factor = 1.0 - ((position - 0.95) / 0.05)
                        hat_vol = safe_vol(hat_vol * fade_factor)
                    
                    midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)
                
                # Open hi-hat - quintessential 90s house element
                if section not in ["intro", "outro"] and step % 8 == 6:
                    open_hat_vol = get_vol(position, 75, 90)
                    midi.addNote(3, 9, 46, beat_time, 0.2, open_hat_vol)
            
            # Additional 90s house percussion
            if section in ["chorus1", "chorus2", "verse2"]:
                # Tambourine on offbeats - typical 90s house
                if step % 2 == 1:
                    tamb_vol = get_vol(position, 65, 80)
                    midi.addNote(3, 9, 54, beat_time, 0.1, tamb_vol)
            
            # Add crash cymbal at major transitions
            if (step == 0 and ((section == "verse1" and bar == int(total_bars * 0.25)) or
                              (section == "chorus1" and bar == int(total_bars * 0.40)) or
                              (section == "chorus2" and bar == int(total_bars * 0.80)))):
                crash_vol = get_vol(position, 95, 110)
                midi.addNote(3, 9, 49, beat_time, 0.5, crash_vol)
    
    # Create output directory
    os.makedirs("output/remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_with_or_without_you_house_remix(bpm=128, length_minutes=5.0):
    """Generate a 90s house remix of 'With or Without You'"""
    
    try:
        # G major is the original key
        root_note = 55  # G3
        key_name = 'G'
        
        now = datetime.now()
        filename = f"output/remixes/WITH_OR_WITHOUT_YOU_HOUSE_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_with_or_without_you_house_remix(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created 90s house remix in {key_name} at {bpm} BPM")
            return filename
        else:
            print("Failed to create remix.")
            return None
    
    except Exception as e:
        print(f"Error in generate_remix: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

# Generate remix with your preferred BPM
if __name__ == "__main__":
    print("Starting 90s house remix generation...")
    # 128 BPM is classic for 90s house
    selected_bpm = 128  # Other options: 118, 122, or 138
    filename = generate_with_or_without_you_house_remix(bpm=selected_bpm, length_minutes=5.0)
    if filename:
        print(f"Remix created successfully: {filename}")
    else:
        print("Failed to create remix.")