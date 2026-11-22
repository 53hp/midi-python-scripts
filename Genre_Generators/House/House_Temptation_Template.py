from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_temptation_90s_house_remix(output_file: str, length_minutes: float = 4.0, root_note: int = 54):
    """
    Create a 90s house remix of "Temptation" by New Order.
    
    Features classic 90s house elements: four-on-the-floor beat, piano stabs,
    deep house bass, and filtered synth elements, while keeping the iconic melodic hooks.
    
    Root note 54 = F#3 (Approximation of original key)
    BPM set to 128 as requested
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = 128  # Using 128 BPM as requested
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 81)    # Track 0: Lead Synth (Device ch 1)
    midi.addProgramChange(1, 1, 0, 38)    # Track 1: Synth Bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Piano (Device ch 3)
    # Track 3: Drums (Device ch 10)
    
    # Calculate total bars for 4 minutes
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music...")
    
    # Temptation chord progression (approximation)
    # F# minor progression
    chord_progression = [
        [0, 3, 7],      # F# minor (F# A C#)
        [5, 9, 12],     # B minor (B D F#)
        [7, 10, 14],    # C# minor (C# E G#)
        [2, 5, 9]       # A major (A C# E)
    ]
    
    # Simplified melody pattern inspired by the original
    melody_pattern = [
        0, 2, 3, 5, 7, 5, 3, 2,
        0, 2, 3, 5, 7, 8, 7, 5
    ]
    
    # 90s house piano stab pattern
    piano_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 1, 0
    ]
    
    # Classic house bassline pattern
    bass_pattern = [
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
        "buildup": (0.30, 0.40),     # Buildup
        "chorus1": (0.40, 0.55),     # First chorus with full elements
        "break": (0.55, 0.70),       # Breakdown/bridge section
        "verse2": (0.70, 0.80),      # Second verse
        "chorus2": (0.80, 0.95),     # Extended chorus
        "outro": (0.95, 1.0)         # DJ-friendly outro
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
        
        # Add piano chords - classic 90s house piano stabs
        if section not in ["intro"] or position > 0.1:
            for step in range(16):
                if piano_pattern[step] == 1:
                    beat_time = time + step * 0.25
                    
                    # Different intensities for different sections
                    if section in ["intro", "break"]:
                        piano_vol = get_vol(position, 60, 75)
                    elif section in ["verse1", "verse2"]:
                        piano_vol = get_vol(position, 70, 85)
                    else:  # chorus and buildup
                        piano_vol = get_vol(position, 80, 95)
                    
                    # Add piano chord
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12  # Up an octave
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.1, note_vol)
        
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
                kick_vol = get_vol(position, 90, 110)
                if section in ["intro", "break"]:
                    if section == "intro" and position < 0.05:
                        # Very sparse in early intro
                        if step == 0 and bar % 2 == 0:
                            midi.addNote(3, 9, 36, beat_time, 0.2, safe_vol(kick_vol - 20))
                    elif section == "break" and bar % 2 == 1:
                        # Half time in break
                        if step == 0:
                            midi.addNote(3, 9, 36, beat_time, 0.2, safe_vol(kick_vol - 10))
                    else:  # Regular kicks in later intro and break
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
            
            # BASS - 90s house synth bass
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
                    bass_vol = get_vol(position, 85, 100)
                    # Alternating root and fifth for choruses
                    if section in ["chorus1", "chorus2"] and step % 4 == 2:
                        bass_offset = 7  # Fifth
                    else:
                        bass_offset = bass_pattern[step]
                    
                    bass_note = root_note + current_chord[0] - 12 + bass_offset
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.2, bass_vol)
            
            # LEAD SYNTH - Temptation's iconic melody adapted to house
            
            if section in ["verse1", "verse2", "chorus1", "chorus2"]:
                # Use melody pattern with different handling per section
                if step % 4 == 0:  # Quarter notes for simpler pattern
                    melody_idx = (bar % 4 * 4 + step // 4) % len(melody_pattern)
                    melody_note = root_note + melody_pattern[melody_idx]
                    
                    if section in ["verse1", "verse2"]:
                        melody_vol = get_vol(position, 75, 90)
                        if 0 <= melody_note <= 127:
                            midi.addNote(0, 0, melody_note, beat_time, 0.5, melody_vol)
                    else:  # Choruses - more intensity
                        melody_vol = get_vol(position, 85, 100)
                        if 0 <= melody_note <= 127:
                            midi.addNote(0, 0, melody_note, beat_time, 0.5, melody_vol)
                            # Add octave for chorus intensity
                            higher_note = melody_note + 12
                            if 0 <= higher_note <= 127:
                                midi.addNote(0, 0, higher_note, beat_time, 0.5, safe_vol(melody_vol - 15))
            elif section == "break":
                # Sparse, atmospheric melody in break
                if step == 0 and bar % 2 == 0:
                    melody_idx = bar % len(melody_pattern)
                    melody_note = root_note + melody_pattern[melody_idx] + 12  # Up an octave
                    melody_vol = get_vol(position, 70, 85)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 1.0, melody_vol)
            elif section == "buildup":
                # Building intensity with arpeggios
                if step % 2 == 0:
                    arp_idx = step // 2 % 3  # Use first 3 notes of chord
                    if arp_idx < len(current_chord):
                        arp_note = root_note + current_chord[arp_idx] + 12
                        arp_vol = get_vol(position, 75, 95)
                        if 0 <= arp_note <= 127:
                            midi.addNote(0, 0, arp_note, beat_time, 0.2, arp_vol)
            elif section == "outro":
                # Fading melody elements
                if step % 4 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    melody_idx = (bar % 4 * 4 + step // 4) % len(melody_pattern)
                    melody_note = root_note + melody_pattern[melody_idx]
                    melody_vol = safe_vol(int(get_vol(position, 75, 90) * fade_factor))
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.4, melody_vol)
    
    # Create output directory
    os.makedirs("output/remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_track(bpm=128, length_minutes=4.0):
    """Generate a 90s house remix of Temptation by New Order"""
    
    try:
        # Key of F# minor (root = 54)
        root_note = 54  # F#3
        key_name = 'F#m'
        
        now = datetime.now()
        filename = f"output/remixes/TEMPTATION_90S_HOUSE_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_temptation_90s_house_remix(filename, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created Temptation 90s house remix in {key_name} at {bpm} BPM")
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
    print("Starting Temptation 90s house remix generation...")
    filename = generate_track(bpm=128, length_minutes=4.0)
    if filename:
        print(f"Remix created successfully: {filename}")
    else:
        print("Failed to create remix.")d