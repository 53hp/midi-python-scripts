from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_remix(output_file: str, song_name: str, bpm: int = 128, length_minutes: float = 4.5, root_note: int = 54):
    """
    Create a dance remix of any song with consistent channel mapping and structure.
    
    Parameters:
    output_file (str): Path for the output MIDI file
    song_name (str): Name of the original song for file naming
    bpm (int): Tempo in beats per minute (118, 122, 128, or 138)
    length_minutes (float): Length of the remix in minutes
    root_note (int): Root note for the song (default 54 = F#3)
    """
    # Validate BPM
    if bpm not in [118, 122, 128, 138]:
        bpm = random.choice([118, 122, 128, 138])
        print(f"Invalid BPM selected. Using {bpm} instead.")
    
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)  # Format 1 as specified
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
    
    # Define chord progression (customize for each song)
    chord_progression = [
        [0, 4, 7],      # Major triad
        [0, 3, 7],      # Minor triad
        [5, 9, 12],     # Major triad up a fourth
        [-2, 2, 5]      # Minor triad down a tone
    ]
    
    # Define melody pattern (customize for each song)
    melody_pattern = [
        0, 2, 4, 5, 7, 5, 4, 2,
        0, 2, 4, 7, 9, 7, 4, 0
    ]
    
    # Define piano/chord stab pattern
    piano_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 1, 0
    ]
    
    # Define bass pattern
    bass_pattern = [
        0, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, 0, 0
    ]
    
    # Define hi-hat pattern
    hihat_pattern = [
        1.0, 0.6, 0.8, 0.6, 1.0, 0.6, 0.8, 0.6,
        1.0, 0.6, 0.8, 0.6, 1.0, 0.6, 0.8, 0.6
    ]
    
    # Song structure - standard dance format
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
        chord_index = bar % len(chord_progression)
        current_chord = chord_progression[chord_index]
        
        # Add piano chords/stabs - start from the beginning
        for step in range(16):
            if piano_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                # Different intensities for different sections
                if section == "intro":
                    # Lighter piano in intro but present from the start
                    piano_vol = get_vol(position, 55, 70)
                elif section == "break":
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
                        midi.addNote(2, 2, piano_note, beat_time, 0.2, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS
            
            # Hi-hats - present from the beginning
            hat_vol = safe_vol(int(hihat_pattern[step] * get_vol(position, 60, 90)))
            midi.addNote(3, 9, 42, beat_time, 0.2, hat_vol)
            
            # Add open hi-hats - include in intro for better groove
            if step % 4 == 2 and section != "break":
                open_hat_vol = get_vol(position, 60, 85)
                midi.addNote(3, 9, 46, beat_time, 0.3, open_hat_vol)
            
            # Kick drum - more engaging from the start
            if step % 4 == 0:
                kick_vol = get_vol(position, 90, 110)
                if section == "intro":
                    # More consistent kicks from the beginning
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
                elif section == "break" and bar % 2 == 1:
                    # Half time in break
                    if step == 0:
                        midi.addNote(3, 9, 36, beat_time, 0.2, safe_vol(kick_vol - 10))
                else:  # Full 4-on-the-floor in all other sections
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Snare/clap - on 2 and 4, present from the start
            if step in [4, 12]:
                if section == "intro":
                    # Include claps from the beginning, gradually increasing in volume
                    clap_vol = get_vol(position, 70, 90)
                    midi.addNote(3, 9, 39, beat_time, 0.2, clap_vol)  # Clap
                elif section == "break" and bar % 2 == 0:
                    # Sparse in break
                    if step == 4:
                        midi.addNote(3, 9, 39, beat_time, 0.2, 90)  # Clap
                else:
                    midi.addNote(3, 9, 39, beat_time, 0.2, 90)  # Clap
            
            # BASS - more present in intro
            if section == "intro":
                # More consistent bass in intro
                if step % 4 == 0:  # Quarter note bass in intro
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
            
            # LEAD SYNTH - Melody, with hints in intro
            if section == "intro":
                # Add melodic hints in intro
                if bar > total_bars * 0.05 and step % 8 == 0:  # Sparse melody hints after 5% into intro
                    melody_idx = (bar % 2 * 4 + step // 8) % len(melody_pattern)
                    melody_note = root_note + melody_pattern[melody_idx]
                    melody_vol = get_vol(position, 65, 75)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.5, melody_vol)
            elif section in ["verse1", "verse2", "chorus1", "chorus2"]:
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

def generate_remix(song_name, key_name="C", root_note=60, bpm=128, length_minutes=4.5):
    """Generate a dance remix of the specified song"""
    
    try:
        # Use snake_case for filename
        clean_name = song_name.replace(" ", "_").replace("'", "").upper()
        
        now = datetime.now()
        filename = f"output/remixes/{clean_name}_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_remix(filename, song_name, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created {song_name} remix in {key_name} at {bpm} BPM")
            return filename
        else:
            print(f"Failed to create {song_name} remix.")
            return None
    
    except Exception as e:
        print(f"Error in generate_remix: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

# Example usage
if __name__ == "__main__":
    # Define a list of songs to remix
    songs_to_remix = [
        # format: (song_name, key, root_note, bpm, length_minutes)
        ("Blue Monday", "Dm", 50, 122, 4.5),  # D minor
        ("Enjoy The Silence", "F", 53, 118, 4.2),  # F major
        ("Rhythm Is A Dancer", "Gm", 55, 128, 4.3),  # G minor
        ("Insomnia", "Am", 57, 138, 4.8),  # A minor
    ]
    
    # Generate all remixes
    for song_info in songs_to_remix:
        song_name, key, root_note, bpm, length = song_info
        generate_remix(song_name, key, root_note, bpm, length)