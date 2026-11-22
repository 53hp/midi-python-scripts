from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_tainted_love_remix(output_file: str, bpm: int = 128, length_minutes: float = 4.5, root_note: int = 55):
    """
    Create a 90s house remix of "Tainted Love".
    
    Parameters:
    output_file (str): Path for the output MIDI file
    bpm (int): Tempo in beats per minute (128 BPM by default)
    length_minutes (float): Length of the remix in minutes
    root_note (int): Root note for the song (55 = G3, original key of Tainted Love)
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
    
    # Tainted Love chord progression
    chord_progression = [
        [0, 3, 7],      # G minor (G, Bb, D)
        [3, 7, 10],     # Bb major (Bb, D, F)
        [5, 8, 12],     # C minor (C, Eb, G)
        [8, 12, 15]     # Eb major (Eb, G, Bb)
    ]
    
    # Main hook melody pattern (simplified for MIDI)
    main_melody = [
        0, 0, 0, 0, 0, 0, 3, 0,
        -2, -2, -2, -2, -2, -2, 0, -2
    ]
    
    # Secondary melody elements
    secondary_melody = [
        7, 7, 7, 8, 7, 5, 3, 5,
        3, 3, 3, 5, 3, 0, -2, 0
    ]
    
    # Iconic bassline pattern (inspired by Tainted Love)
    bass_pattern = [
        0, 0, 0, 0, 3, 3, 3, 3,
        5, 5, 5, 5, 0, 0, 0, 0
    ]
    
    # 90s house piano stab pattern
    piano_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 1, 0
    ]
    
    # Hi-hat pattern with classic house open hats
    hihat_pattern = [
        1.0, 0.6, 0.8, 0.6, 1.0, 0.6, 0.8, 0.6,
        1.0, 0.6, 0.8, 0.6, 1.0, 0.6, 0.8, 0.6
    ]
    
    # Song structure - standard house format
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
            
            # BASS - Tainted Love iconic bassline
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
                # Full bass pattern in main sections
                if step % 2 == 0:  # 8th notes
                    bass_idx = step // 2 % 8
                    bass_offset = bass_pattern[bass_idx]
                    bass_vol = get_vol(position, 85, 100)
                    
                    bass_note = root_note + bass_offset - 12  # Down an octave
                    if 0 <= bass_note <= 127:
                        note_length = 0.3 if step % 4 == 0 else 0.2  # Longer on downbeats
                        midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # LEAD SYNTH - Melody, with hints in intro
            # For Tainted Love's iconic hook and melody
            if section == "intro":
                # Add melodic hints in intro
                if bar > total_bars * 0.05 and step % 8 == 0:  # Sparse melody hints after 5% into intro
                    melody_idx = (bar % 2 * 4 + step // 8) % len(main_melody)
                    melody_note = root_note + main_melody[melody_idx]
                    melody_vol = get_vol(position, 65, 75)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.5, melody_vol)
            elif section in ["verse1", "verse2"]:
                # Main hook on verses
                if step % 2 == 0:  # 8th notes for hook
                    melody_idx = step // 2 % len(main_melody)
                    melody_note = root_note + main_melody[melody_idx]
                    melody_vol = get_vol(position, 75, 90)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.2, melody_vol)
            elif section in ["chorus1", "chorus2"]:
                # Main hook plus secondary elements in chorus
                if step % 2 == 0:  # Main hook
                    melody_idx = step // 2 % len(main_melody)
                    melody_note = root_note + main_melody[melody_idx]
                    melody_vol = get_vol(position, 85, 100)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.2, melody_vol)
                
                # Add secondary melody elements on alternating bars
                if bar % 2 == 1 and step % 4 == 2:
                    secondary_idx = (bar + step // 4) % len(secondary_melody)
                    second_note = root_note + secondary_melody[secondary_idx] + 12
                    second_vol = get_vol(position, 75, 90)
                    if 0 <= second_note <= 127:
                        midi.addNote(0, 0, second_note, beat_time, 0.3, second_vol)
            elif section == "break":
                # Sparse, atmospheric melody in break
                if step == 0 and bar % 2 == 0:
                    melody_idx = bar % len(main_melody)
                    melody_note = root_note + main_melody[melody_idx] + 12  # Up an octave
                    melody_vol = get_vol(position, 70, 85)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 1.0, melody_vol)
            elif section == "buildup":
                # Building intensity with hook elements
                if step % 2 == 0:
                    arp_idx = (step // 2 + bar % 2) % len(main_melody)
                    arp_note = root_note + main_melody[arp_idx] + (bar % 4)  # Gradually rising
                    arp_vol = get_vol(position, 75, 95)
                    if 0 <= arp_note <= 127:
                        midi.addNote(0, 0, arp_note, beat_time, 0.2, arp_vol)
            elif section == "outro":
                # Fading melody elements
                if step % 4 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    melody_idx = step // 4 % len(main_melody)
                    melody_note = root_note + main_melody[melody_idx]
                    melody_vol = safe_vol(int(get_vol(position, 75, 90) * fade_factor))
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.4, melody_vol)
            
            # Add tambourine in chorus sections for 90s house feel
            if section in ["chorus1", "chorus2"] and step % 2 == 1:
                tamb_vol = get_vol(position, 60, 80)
                midi.addNote(3, 9, 54, beat_time, 0.1, tamb_vol)
    
    # Create output directory
    os.makedirs("output/remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_tainted_love_remix(bpm=128, length_minutes=4.5):
    """Generate a 90s house remix of Tainted Love"""
    
    try:
        # Original is approximately in G minor
        root_note = 55  # G3
        key_name = 'Gm'
        
        now = datetime.now()
        filename = f"output/remixes/TAINTED_LOVE_90S_HOUSE_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_tainted_love_remix(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created Tainted Love 90s house remix in {key_name} at {bpm} BPM")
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
    print("Starting Tainted Love 90s house remix generation...")
    # Select from preferred BPMs: 118, 122, 128, or 138
    selected_bpm = 128  # You can change this to 118, 122, or 138
    filename = generate_tainted_love_remix(bpm=selected_bpm, length_minutes=4.5)
    if filename:
        print(f"Remix created successfully: {filename}")
    else:
        print("Failed to create remix.")