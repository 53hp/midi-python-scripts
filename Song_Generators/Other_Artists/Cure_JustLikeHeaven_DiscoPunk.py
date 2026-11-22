from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_just_like_heaven_remix(output_file: str, bpm: int = 138, length_minutes: float = 4.5, root_note: int = 59):
    """
    Create a disco punk remix of "Just Like Heaven" by The Cure.
    
    Parameters:
    output_file (str): Path for the output MIDI file
    bpm (int): Tempo in beats per minute (138 BPM by default for disco punk energy)
    length_minutes (float): Length of the remix in minutes
    root_note (int): Root note for the song (59 = B3, original key of the song)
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
    
    # Just Like Heaven chord progression (B major, F# major, G# minor, E major)
    chord_progression = [
        [0, 4, 7],      # B major (B, D#, F#)
        [7, 11, 14],    # F# major (F#, A#, C#)
        [9, 12, 16],    # G# minor (G#, B, D#)
        [4, 8, 11]      # E major (E, G#, B)
    ]
    
    # Main riff pattern inspired by the iconic guitar intro
    main_riff = [
        0, 2, 4, 7, 9, 7, 4, 2,
        0, 2, 4, 7, 9, 7, 4, 2
    ]
    
    # Main melody pattern (simplified for MIDI)
    main_melody = [
        4, 7, 9, 11, 12, 11, 9, 7,
        4, 7, 9, 11, 12, 14, 12, 11
    ]
    
    # Disco punk bassline - more driving and aggressive
    bass_pattern = [
        0, 0, 0, 0, 7, 7, 7, 7,
        4, 4, 4, 4, -3, -3, -3, -3
    ]
    
    # Piano/synth stab pattern with disco inspiration
    piano_pattern = [
        1, 0, 1, 0, 1, 0, 1, 0,
        1, 0, 1, 0, 1, 0, 1, 0
    ]
    
    # Hi-hat pattern for disco punk energy
    hihat_pattern = [
        1.0, 0.8, 1.0, 0.8, 1.0, 0.8, 1.0, 0.8,
        1.0, 0.8, 1.0, 0.8, 1.0, 0.8, 1.0, 0.8
    ]
    
    # Song structure - disco punk format
    sections = {
        "intro": (0.0, 0.12),        # Energetic intro
        "verse1": (0.12, 0.25),      # First verse
        "pre_chorus1": (0.25, 0.35), # Pre-chorus build
        "chorus1": (0.35, 0.50),     # First chorus
        "break": (0.50, 0.60),       # Breakdown section
        "verse2": (0.60, 0.70),      # Second verse
        "pre_chorus2": (0.70, 0.80), # Second pre-chorus
        "chorus2": (0.80, 0.95),     # Extended final chorus
        "outro": (0.95, 1.0)         # Brief outro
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
        
        # Add piano/synth stabs - present from the beginning
        for step in range(16):
            if piano_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                # Different intensities for different sections
                if section == "intro":
                    # Energetic intro for disco punk vibe
                    piano_vol = get_vol(position, 70, 85) 
                elif section in ["pre_chorus1", "pre_chorus2"]:
                    piano_vol = get_vol(position, 80, 95)
                elif section in ["chorus1", "chorus2"]:
                    piano_vol = get_vol(position, 85, 100)
                elif section == "break":
                    piano_vol = get_vol(position, 60, 75)
                else:  # verses
                    piano_vol = get_vol(position, 75, 90)
                
                # Add piano/synth stab chord
                for note_idx, note in enumerate(current_chord):
                    piano_note = root_note + note + 12  # Up an octave
                    if 0 <= piano_note <= 127:
                        note_vol = safe_vol(piano_vol - (note_idx * 5))
                        midi.addNote(2, 2, piano_note, beat_time, 0.2, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS
            
            # Hi-hats - fast and energetic for disco punk
            hat_vol = safe_vol(int(hihat_pattern[step] * get_vol(position, 70, 100)))
            midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)  # Shorter duration for punkier feel
            
            # Add open hi-hats
            if step % 4 == 2:
                open_hat_vol = get_vol(position, 70, 95)
                midi.addNote(3, 9, 46, beat_time, 0.2, open_hat_vol)
            
            # Kick drum - more aggressive pattern for punk energy
            if step % 4 == 0 or (section in ["chorus1", "chorus2"] and step % 4 == 2):
                kick_vol = get_vol(position, 100, 120)  # Louder for punk energy
                midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Snare - typical punk backbeat but with disco flavor
            if step in [4, 12]:
                snare_vol = get_vol(position, 95, 110)  # Aggressive snare
                midi.addNote(3, 9, 40, beat_time, 0.2, snare_vol)  # Snare, not clap for punk feel
                
                # Add handclap layered with snare for disco element
                if section in ["pre_chorus1", "pre_chorus2", "chorus1", "chorus2"]:
                    midi.addNote(3, 9, 39, beat_time + 0.01, 0.2, snare_vol - 15)  # Clap
            
            # BASS - aggressive disco punk bassline
            if section == "intro":
                # Driving bassline from the start
                if step % 2 == 0:  # 8th notes for energy
                    bass_vol = get_vol(position, 85, 100)
                    bass_idx = step // 2 % 8
                    bass_note = root_note + main_riff[bass_idx] - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.2, bass_vol)
            elif section == "break":
                # Sparser bass in breakdown
                if step % 4 == 0:
                    bass_vol = get_vol(position, 80, 95)
                    bass_note = root_note + current_chord[0] - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
            else:
                # Full driving bassline in main sections
                if step % 2 == 0:  # 8th notes for energy
                    bass_idx = step // 2 % 8
                    bass_note = root_note + bass_pattern[bass_idx % len(bass_pattern)]
                    # Root notes based on current chord
                    if bass_pattern[bass_idx % len(bass_pattern)] == 0:
                        bass_note = root_note + current_chord[0] - 12
                    
                    bass_vol = get_vol(position, 90, 110)
                    if 0 <= bass_note <= 127:
                        note_length = 0.18  # Slightly detached notes for punk feel
                        midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # LEAD SYNTH - adaptation of The Cure's iconic melodies
            if section == "intro":
                # Iconic riff in intro
                if step % 2 == 0:
                    riff_idx = step // 2 % len(main_riff)
                    riff_note = root_note + main_riff[riff_idx]
                    riff_vol = get_vol(position, 80, 95)
                    if 0 <= riff_note <= 127:
                        midi.addNote(0, 0, riff_note, beat_time, 0.2, riff_vol)
            elif section in ["verse1", "verse2"]:
                # Simplified melody in verses
                if step % 4 == 0:  # Quarter notes
                    melody_idx = (bar % 2 * 4 + step // 4) % 8
                    melody_note = root_note + main_melody[melody_idx]
                    melody_vol = get_vol(position, 75, 90)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.5, melody_vol)
            elif section in ["pre_chorus1", "pre_chorus2"]:
                # Building intensity
                if step % 2 == 0:
                    melody_idx = step // 2 % 8 + 8  # Use second half of melody
                    melody_note = root_note + main_melody[melody_idx]
                    melody_vol = get_vol(position, 80, 95)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.3, melody_vol)
            elif section in ["chorus1", "chorus2"]:
                # Full main melody with energy
                if step % 2 == 0:
                    melody_idx = step // 2 % len(main_melody)
                    melody_note = root_note + main_melody[melody_idx]
                    melody_vol = get_vol(position, 90, 105)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.25, melody_vol)
                
                # Add octave doubling in chorus for power
                if step % 4 == 0:
                    melody_idx = step // 4 % (len(main_melody) // 2)
                    higher_note = root_note + main_melody[melody_idx] + 12
                    if 0 <= higher_note <= 127:
                        midi.addNote(0, 0, higher_note, beat_time, 0.25, melody_vol - 15)
            elif section == "break":
                # Atmospheric breakdown with hints of the riff
                if step % 8 == 0:
                    riff_idx = step // 8 % 4
                    riff_note = root_note + main_riff[riff_idx] + 12
                    riff_vol = get_vol(position, 70, 85)
                    if 0 <= riff_note <= 127:
                        midi.addNote(0, 0, riff_note, beat_time, 1.0, riff_vol)
            elif section == "outro":
                # Fading elements of main riff
                if step % 2 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    riff_idx = step // 2 % len(main_riff)
                    riff_note = root_note + main_riff[riff_idx]
                    riff_vol = safe_vol(int(get_vol(position, 75, 90) * fade_factor))
                    if 0 <= riff_note <= 127:
                        midi.addNote(0, 0, riff_note, beat_time, 0.2, riff_vol)
            
            # Disco punk percussion elements
            if section in ["chorus1", "chorus2", "pre_chorus2"]:
                # Disco cowbell on offbeats
                if step % 8 == 4:
                    cowbell_vol = get_vol(position, 70, 85)
                    midi.addNote(3, 9, 56, beat_time, 0.1, cowbell_vol)
                
                # Add disco tom fills at phrase endings
                if bar % 4 == 3 and step >= 12:
                    fill_vol = get_vol(position, 80, 95)
                    if step == 12:
                        midi.addNote(3, 9, 48, beat_time, 0.1, fill_vol)  # High tom
                    elif step == 14:
                        midi.addNote(3, 9, 45, beat_time, 0.1, fill_vol)  # Mid tom
                    elif step == 15:
                        midi.addNote(3, 9, 41, beat_time, 0.1, fill_vol)  # Low tom
    
    # Create output directory
    os.makedirs("output/remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_just_like_heaven_remix(bpm=138, length_minutes=4.5):
    """Generate a disco punk remix of Just Like Heaven"""
    
    try:
        # Original is approximately in B major
        root_note = 59  # B3
        key_name = 'B'
        
        now = datetime.now()
        filename = f"output/remixes/JUST_LIKE_HEAVEN_DISCO_PUNK_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_just_like_heaven_remix(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created Just Like Heaven disco punk remix in {key_name} at {bpm} BPM")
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
    print("Starting Just Like Heaven disco punk remix generation...")
    # Select from preferred BPMs: 118, 122, 128, or 138
    selected_bpm = 138  # Using 138 for energetic disco punk feel
    filename = generate_just_like_heaven_remix(bpm=selected_bpm, length_minutes=4.5)
    if filename:
        print(f"Remix created successfully: {filename}")
    else:
        print("Failed to create remix.")