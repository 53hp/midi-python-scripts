from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_say_something_90s_house_remix(output_file: str, length_minutes: float = 4.0, root_note: int = 52):
    """
    Create a 90s house remix of "Say Something" by James with values strictly clamped
    to valid MIDI ranges to avoid ubyte errors.
    
    Features classic 90s house elements: four-on-the-floor beat, piano stabs,
    deep house bass, and filtered synth elements.
    
    Root note 52 = E3 (Approximation of original key)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = 128  # Classic house tempo
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 0)     # Track 0: Piano (Device ch 1)
    midi.addProgramChange(1, 1, 0, 38)    # Track 1: Synth Bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 91)    # Track 2: Pad/Strings (Device ch 3)
    # Track 3: Drums (Device ch 10)
    
    # Calculate total bars for 4 minutes
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music...")
    
    # Say Something chord progression (approximation)
    # E minor-ish progression
    chord_progression = [
        [0, 3, 7],      # E minor (E G B)
        [5, 9, 12],     # A minor (A C E)
        [-2, 2, 5],     # D major (D F# A)
        [3, 7, 10]      # G major (G B D)
    ]
    
    # 90s house piano stab pattern - classic house rhythms
    piano_pattern = [
        1, 0, 0, 0, 1, 0, 0, 0,
        1, 0, 1, 0, 1, 0, 0, 0
    ]
    
    # Classic house bassline pattern
    bass_pattern = [
        0, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, 0, 0
    ]
    
    # Syncopated bass pattern for chorus sections
    bass_pattern2 = [
        0, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, 0, 0
    ]
    
    # Hi-hat pattern with classic house open hats
    hihat_pattern = [
        1.0, 0.6, 0.8, 0.6, 1.0, 0.6, 0.8, 0.6,
        1.0, 0.6, 0.8, 0.6, 1.0, 0.6, 0.8, 0.6
    ]
    
    # Classic 90s house structure
    sections = {
        "intro": (0.0, 0.15),        # DJ-friendly intro
        "verse1": (0.15, 0.30),      # First verse with initial elements
        "buildup1": (0.30, 0.40),    # First buildup
        "chorus1": (0.40, 0.55),     # First chorus with full elements
        "break": (0.55, 0.70),       # Breakdown/bridge section
        "buildup2": (0.70, 0.75),    # Second buildup
        "chorus2": (0.75, 0.90),     # Extended chorus
        "outro": (0.90, 1.0)         # DJ-friendly outro
    }
    
    def get_section(pos):
        """Determine which section the current position is in"""
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "outro"
    
    def safe_vol(vol):
        """Ensure volume is within valid MIDI range (0-127)"""
        return max(0, min(127, vol))
    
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
        chord_index = bar % 4
        current_chord = chord_progression[chord_index]
        
        # Add pad/strings - classic 90s house filtered pad sound
        pad_vol = get_vol(position, 50, 70)
        
        # Different pad treatment per section
        if section in ["intro"]:
            # Minimal pad in intro
            if bar % 4 == 0:  # Only on certain bars
                for note in current_chord:
                    note_value = root_note + note + 12
                    if 0 <= note_value <= 127:
                        midi.addNote(2, 2, note_value, time, 2.0, safe_vol(pad_vol - 20))
        elif section in ["break"]:
            # Fuller pad in breakdown
            for note in current_chord:
                note_value = root_note + note
                if 0 <= note_value <= 127:
                    midi.addNote(2, 2, note_value, time, 4.0, pad_vol)
                
                note_value = root_note + note + 12
                if 0 <= note_value <= 127:
                    midi.addNote(2, 2, note_value, time, 4.0, safe_vol(pad_vol - 10))
        elif section in ["chorus1", "chorus2"]:
            # Rich pad in chorus
            for note in current_chord:
                note_value = root_note + note
                if 0 <= note_value <= 127:
                    midi.addNote(2, 2, note_value, time, 2.0, safe_vol(pad_vol - 5))
                
                note_value = root_note + note + 12
                if 0 <= note_value <= 127:
                    midi.addNote(2, 2, note_value, time, 2.0, safe_vol(pad_vol - 15))
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS - Classic 90s house beat
            
            # Hi-hats with 90s house pattern
            if section != "intro" or position > 0.05:  # Start after 5% of intro
                hat_vol = safe_vol(int(hihat_pattern[step] * get_vol(position, 60, 90)))
                midi.addNote(3, 9, 42, beat_time, 0.2, hat_vol)
                
                # Add open hi-hats for house feel
                if step % 4 == 2 and section not in ["intro", "break"]:
                    open_hat_vol = get_vol(position, 60, 85)
                    midi.addNote(3, 9, 46, beat_time, 0.3, open_hat_vol)
            
            # Kick drum - four on the floor (classic house)
            if step % 4 == 0:
                kick_vol = get_vol(position, 90, 110)  # Reduced from 100-120 to avoid overflow
                if section in ["intro", "break", "buildup1", "buildup2"]:
                    if section == "intro" and position < 0.05:
                        # Very sparse in early intro
                        if step == 0 and bar % 2 == 0:
                            midi.addNote(3, 9, 36, beat_time, 0.2, safe_vol(kick_vol - 20))
                    elif section == "break" and bar % 2 == 1:
                        # Half time in break
                        if step == 0:
                            midi.addNote(3, 9, 36, beat_time, 0.2, safe_vol(kick_vol - 10))
                    else:  # Regular kicks in buildup
                        midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
                else:  # Full 4-on-the-floor in main sections
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Snare/clap - classic house uses claps on 2 and 4
            if step in [4, 12]:
                if section in ["intro"] and position < 0.1:
                    # No claps in early intro
                    pass
                elif section == "break" and bar % 2 == 0:
                    # Sparse in break
                    if step == 4:
                        midi.addNote(3, 9, 39, beat_time, 0.2, 90)  # House clap
                else:
                    midi.addNote(3, 9, 39, beat_time, 0.2, 90)  # House clap
            
            # BASS - 90s house synth bass - using a simpler pattern without -999 values
            if section == "intro":
                if position > 0.05 and step == 0:  # Sparse in intro
                    bass_vol = get_vol(position, 70, 85)
                    bass_note = root_note + current_chord[0] - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
            elif section == "break":
                if bar % 2 == 1 and step % 8 == 0:  # Very minimal in break
                    bass_vol = get_vol(position, 75, 90)
                    bass_note = root_note + current_chord[0] - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
            else:
                # Full bass pattern in main sections - every 8th note
                if step % 2 == 0:
                    bass_vol = get_vol(position, 85, 100)  # Reduced from 90-110
                    pattern = bass_pattern2 if section in ["chorus1", "chorus2"] else bass_pattern
                    bass_note = root_note + current_chord[0] - 12 + pattern[step]
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.2, bass_vol)
            
            # PIANO - 90s house piano stabs (the signature element)
            
            # Different handling per section
            if section == "intro":
                # Sparse piano in intro
                if bar % 4 == 3 and piano_pattern[step] == 1:
                    piano_vol = get_vol(position, 75, 90)
                    # Add classic house piano chord
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12  # Higher octave
                        if 0 <= piano_note <= 127:
                            # Ensure volume stays in range for each note in chord
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(0, 0, piano_note, beat_time, 0.2, note_vol)
            elif section in ["verse1", "break"]:
                # Medium piano in verse
                if piano_pattern[step] == 1 and (bar % 2 == 0 or step == 8):
                    piano_vol = get_vol(position, 80, 95)
                    # Add classic house piano chord
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(0, 0, piano_note, beat_time, 0.15, note_vol)
            elif section in ["buildup1", "buildup2"]:
                # Building piano stabs
                if piano_pattern[step] == 1:
                    piano_vol = get_vol(position, 85, 100)
                    # Add classic house piano chord
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(0, 0, piano_note, beat_time, 0.1, note_vol)
            elif section in ["chorus1", "chorus2"]:
                # Full piano in chorus - classic house stabs
                if piano_pattern[step] == 1 or (step % 4 == 0 and bar % 2 == 1):
                    piano_vol = get_vol(position, 85, 100)  # Reduced from 90-110
                    # Add classic house piano chord with both octaves
                    for note_idx, note in enumerate(current_chord):
                        # Main chord
                        piano_note = root_note + note + 12
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(0, 0, piano_note, beat_time, 0.1, note_vol)
                        # Add octave below for fullness
                        if note_idx == 0:  # Just root note
                            lower_note = root_note + note
                            if 0 <= lower_note <= 127:
                                lower_vol = safe_vol(piano_vol - 10)
                                midi.addNote(0, 0, lower_note, beat_time, 0.1, lower_vol)
            elif section == "outro":
                # Fading piano
                if piano_pattern[step] == 1:
                    fade_factor = 1.0 - ((position - 0.9) / 0.1)
                    piano_vol = safe_vol(int(get_vol(position, 85, 100) * fade_factor))
                    # Add classic house piano chord
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(0, 0, piano_note, beat_time, 0.15, note_vol)
    
    # Create output directory
    os.makedirs("output/remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_track(bpm=128, length_minutes=4.0):
    """Generate a 90s house remix of Say Something by James"""
    
    try:
        # Key of E minor (root = 52)
        root_note = 52  # E3
        key_name = 'Em'
        
        now = datetime.now()
        filename = f"output/remixes/SAY_SOMETHING_90S_HOUSE_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_say_something_90s_house_remix(filename, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created Say Something 90s house remix in {key_name}")
            return filename
        else:
            print("Failed to create remix.")
            return None
    
    except Exception as e:
        print(f"Error in generate_track: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting Say Something 90s house remix generation...")
    filename = generate_track(bpm=128, length_minutes=4.0)
    if filename:
        print(f"Remix created successfully: {filename}")
    else:
        print("Failed to create remix.")