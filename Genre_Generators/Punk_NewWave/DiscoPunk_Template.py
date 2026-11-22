from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_original_disco_punk(output_file: str, bpm: int = 128, length_minutes: float = 4.5, root_note: int = 50):
    """
    Create an original disco punk track.
    
    Parameters:
    output_file (str): Path for the output MIDI file
    bpm (int): Tempo in beats per minute (128 BPM by default)
    length_minutes (float): Length of the track in minutes
    root_note (int): Root note for the song (50 = D3, versatile key for disco punk)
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
    
    # Original disco punk chord progression
    chord_progression = [
        [0, 4, 7],      # D major (D, F#, A)
        [-2, 2, 5],     # C major (C, E, G)
        [-5, -1, 2],    # A minor (A, C, E)
        [-5, -1, 2, 5]  # Am7 (A, C, E, G)
    ]
    
    # Main synth riff pattern - angular disco punk pattern
    main_riff = [
        0, 4, 7, 4, 0, 4, 7, 9,
        0, 2, 5, 7, 9, 7, 5, 2
    ]
    
    # Secondary melodic elements
    secondary_melody = [
        7, 9, 11, 12, 11, 9, 7, 5,
        7, 5, 4, 2, 0, 2, 4, 5
    ]
    
    # Disco punk bassline - driving, energetic
    bass_pattern = [
        0, 0, 7, 0, 0, 0, 7, 0,
        -5, -5, 2, -5, -5, -5, 2, -5
    ]
    
    # Alternative bass pattern for variation
    alt_bass_pattern = [
        0, 0, 0, 0, 7, 7, 7, 7,
        -5, -5, -5, -5, 2, 2, 2, 2
    ]
    
    # Piano/synth stab pattern
    piano_pattern = [
        1, 0, 1, 0, 1, 0, 1, 0,
        1, 0, 1, 0, 1, 0, 1, 0
    ]
    
    # Hi-hat pattern with disco punk feel
    hihat_pattern = [
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7,
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7
    ]
    
    # Song structure - disco punk format
    sections = {
        "intro": (0.0, 0.15),        # Energetic intro
        "verse1": (0.15, 0.30),      # First verse
        "chorus1": (0.30, 0.45),     # First chorus
        "verse2": (0.45, 0.60),      # Second verse
        "chorus2": (0.60, 0.75),     # Second chorus
        "break": (0.75, 0.85),       # Breakdown section
        "build": (0.85, 0.95),       # Tension building section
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
        
        # Get current chord based on progression
        chord_index = bar % len(chord_progression)
        current_chord = chord_progression[chord_index]
        
        # Add piano/synth stabs
        for step in range(16):
            if piano_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                # Different intensities for different sections
                if section == "intro":
                    # Energetic intro piano stabs
                    piano_vol = get_vol(position, 70, 85) 
                elif section == "break":
                    piano_vol = get_vol(position, 60, 75)
                elif section == "build":
                    # Gradually increasing volume during build
                    build_progress = (position - 0.85) / 0.1
                    piano_vol = get_vol(build_progress, 70, 95)
                elif section in ["chorus1", "chorus2"]:
                    piano_vol = get_vol(position, 85, 100)
                else:  # verses and outro
                    piano_vol = get_vol(position, 75, 90)
                
                # Add piano/synth stab chord
                for note_idx, note in enumerate(current_chord):
                    piano_note = root_note + note + 12  # Up an octave
                    if is_valid_note(piano_note):
                        note_vol = safe_vol(piano_vol - (note_idx * 5))
                        midi.addNote(2, 2, piano_note, beat_time, 0.2, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS
            
            # Hi-hats - continuous disco pattern
            hat_vol = safe_vol(int(hihat_pattern[step] * get_vol(position, 70, 95)))
            midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)  # Closed hihat
            
            # Add open hi-hats on offbeats for disco feel
            if step % 4 == 2 and section != "break":
                open_hat_vol = get_vol(position, 70, 90)
                midi.addNote(3, 9, 46, beat_time, 0.2, open_hat_vol)
            
            # Kick drum - disco punk pattern
            if section == "intro":
                # Building up kick pattern in intro
                if step % 4 == 0 or (bar > total_bars * 0.07 and step % 8 == 4):
                    kick_vol = get_vol(position, 95, 110)
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            elif section == "break":
                # Minimal kick in breakdown
                if step % 8 == 0:
                    kick_vol = get_vol(position, 90, 105)
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            elif section == "build":
                # Building intensity with more frequent kicks
                build_stage = int((position - 0.85) / 0.025)  # 0-4 during build
                if step % 4 == 0 or (build_stage >= 2 and step % 2 == 0):
                    kick_vol = get_vol(position, 100, 115)
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            else:
                # Standard four-on-the-floor with punk energy
                if step % 4 == 0:
                    kick_vol = get_vol(position, 100, 115)
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
                # Add syncopated kicks in chorus for extra drive
                if section in ["chorus1", "chorus2"] and step % 8 == 6:
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol - 10)
            
            # Snare - punk energy with disco placement
            if step in [4, 12]:
                snare_vol = get_vol(position, 95, 110)
                midi.addNote(3, 9, 40, beat_time, 0.2, snare_vol)  # Snare
                
                # Add handclap layered with snare in chorus for disco feel
                if section in ["chorus1", "chorus2", "build"]:
                    midi.addNote(3, 9, 39, beat_time + 0.01, 0.2, snare_vol - 15)  # Clap
            
            # BASS - disco punk bassline
            if section == "intro":
                # Progressive bass introduction
                if step % 4 == 0 or (bar > total_bars * 0.07 and step % 2 == 0):
                    bass_vol = get_vol(position, 85, 100)
                    bass_idx = (step // 2) % 4
                    bass_note = root_note + bass_pattern[bass_idx * 2] - 12
                    if is_valid_note(bass_note):
                        midi.addNote(1, 1, bass_note, beat_time, 0.2, bass_vol)
            elif section == "break":
                # Sparse, atmospheric bassline in break
                if step % 8 == 0:
                    bass_vol = get_vol(position, 80, 95)
                    bass_note = root_note + current_chord[0] - 12
                    if is_valid_note(bass_note):
                        midi.addNote(1, 1, bass_note, beat_time, 0.7, bass_vol)
            else:
                # Full energetic bassline - alternate patterns for variation
                if step % 2 == 0:  # 8th notes
                    bass_vol = get_vol(position, 90, 105)
                    
                    # Use different patterns for different sections
                    if section in ["verse1", "verse2"]:
                        bass_idx = step // 2 % len(bass_pattern)
                        bass_offset = bass_pattern[bass_idx]
                    else:  # chorus, build, outro
                        bass_idx = step // 2 % len(alt_bass_pattern)
                        bass_offset = alt_bass_pattern[bass_idx]
                    
                    # Apply current chord root for harmonic consistency
                    if bass_offset == 0:
                        bass_note = root_note + current_chord[0] - 12
                    else:
                        bass_note = root_note + bass_offset - 12
                    
                    if is_valid_note(bass_note):
                        note_length = 0.18  # Slightly detached for punk articulation
                        midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # LEAD SYNTH - main melodic elements
            if section == "intro":
                # Main riff in intro
                if step % 2 == 0:  # 8th notes
                    riff_idx = step // 2 % len(main_riff)
                    riff_note = root_note + main_riff[riff_idx]
                    riff_vol = get_vol(position, 80, 95)
                    if is_valid_note(riff_note):
                        midi.addNote(0, 0, riff_note, beat_time, 0.2, riff_vol)
            elif section in ["verse1", "verse2"]:
                # Sparser melodic elements in verses
                if step % 4 == 0:  # Quarter notes
                    melody_idx = (bar % 4 * 4 + step // 4) % len(main_riff)
                    melody_note = root_note + main_riff[melody_idx]
                    melody_vol = get_vol(position, 75, 90)
                    if is_valid_note(melody_note):
                        midi.addNote(0, 0, melody_note, beat_time, 0.4, melody_vol)
            elif section in ["chorus1", "chorus2"]:
                # Full energy melodic patterns in chorus
                if step % 2 == 0:  # 8th notes
                    melody_idx = step // 2 % len(secondary_melody)
                    melody_note = root_note + secondary_melody[melody_idx]
                    melody_vol = get_vol(position, 85, 100)
                    if is_valid_note(melody_note):
                        midi.addNote(0, 0, melody_note, beat_time, 0.2, melody_vol)
                
                # Add occasional main riff elements for complexity
                if bar % 2 == 1 and step % 8 == 4:
                    riff_idx = (bar + step // 8) % len(main_riff)
                    riff_note = root_note + main_riff[riff_idx] + 12  # Up an octave
                    riff_vol = get_vol(position, 75, 90)
                    if is_valid_note(riff_note):
                        midi.addNote(0, 0, riff_note, beat_time, 0.3, riff_vol)
            elif section == "break":
                # Atmospheric, sparse elements
                if step % 8 == 0:
                    melody_idx = bar % 4
                    melody_note = root_note + main_riff[melody_idx * 4] + 12  # Up an octave
                    melody_vol = get_vol(position, 70, 85)
                    if is_valid_note(melody_note):
                        midi.addNote(0, 0, melody_note, beat_time, 1.0, melody_vol)
            elif section == "build":
                # Building intensity with rhythmic elements
                if step % 2 == 0:
                    build_stage = int((position - 0.85) / 0.025)  # 0-4 during build
                    melody_idx = step // 2 % len(main_riff)
                    # Rising pitch during build
                    pitch_shift = min(build_stage * 2, 12)
                    melody_note = root_note + main_riff[melody_idx] + pitch_shift
                    melody_vol = get_vol(position, 80, 100)
                    if is_valid_note(melody_note):
                        midi.addNote(0, 0, melody_note, beat_time, 0.2, melody_vol)
            elif section == "outro":
                # Fading elements of main theme
                if step % 2 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    riff_idx = step // 2 % len(main_riff)
                    riff_note = root_note + main_riff[riff_idx]
                    riff_vol = safe_vol(int(get_vol(position, 75, 90) * fade_factor))
                    if is_valid_note(riff_note):
                        midi.addNote(0, 0, riff_note, beat_time, 0.2, riff_vol)
            
            # Disco punk percussion elements
            if section in ["chorus1", "chorus2", "build"]:
                # Disco tambourine on offbeats
                if step % 2 == 1:
                    tamb_vol = get_vol(position, 65, 80)
                    midi.addNote(3, 9, 54, beat_time, 0.1, tamb_vol)
                
                # Cowbell - classic disco element
                if section == "chorus2" and step % 8 == 6:
                    cowbell_vol = get_vol(position, 70, 85)
                    midi.addNote(3, 9, 56, beat_time, 0.1, cowbell_vol)
                
                # Add disco punk tom fills at phrase endings
                if bar % 4 == 3 and step >= 12:
                    fill_vol = get_vol(position, 80, 95)
                    if step == 12:
                        midi.addNote(3, 9, 48, beat_time, 0.1, fill_vol)  # High tom
                    elif step == 14:
                        midi.addNote(3, 9, 45, beat_time, 0.1, fill_vol)  # Mid tom
                    elif step == 15:
                        midi.addNote(3, 9, 41, beat_time, 0.1, fill_vol)  # Low tom
    
    # Create output directory
    os.makedirs("output/originals", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_disco_punk_track(bpm=128, length_minutes=4.5):
    """Generate an original disco punk track"""
    
    try:
        # D is a good key for disco punk
        root_note = 50  # D3
        key_name = 'D'
        
        now = datetime.now()
        filename = f"output/originals/DISCO_PUNK_ORIGINAL_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_original_disco_punk(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created original disco punk track in {key_name} at {bpm} BPM")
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
    print("Starting original disco punk track generation...")
    # Select from preferred BPMs: 118, 122, 128, or 138
    # You can modify this value to any of the preferred BPMs
    selected_bpm = 128  # Other options: 118, 122, or, 138
    filename = generate_disco_punk_track(bpm=selected_bpm, length_minutes=4.5)
    if filename:
        print(f"Track created successfully: {filename}")
    else:
        print("Failed to create track.")