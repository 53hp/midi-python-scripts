from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_boogie_oogie_remix(output_file: str, bpm: int = 122, length_minutes: float = 4.5, root_note: int = 60):
    """
    Create a 90s house remix of "Boogie Oogie Oogie" by A Taste of Honey.
    
    Features classic 90s house elements: four-on-the-floor beat, piano stabs,
    house bassline, and synth elements, while keeping the iconic melodic hooks.
    
    Root note 60 = C4 (approximation of original key)
    BPM set to user preference (108, 118, 122, or 128)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 81)    # Track 0: Lead Synth (Device ch 1)
    midi.addProgramChange(1, 1, 0, 38)    # Track 1: Synth Bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Piano (Device ch 3)
    # Track 3: Drums (Device ch 10)
    
    # Calculate total bars for track length
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # Boogie Oogie Oogie chord progression
    # Based on the original with C minor focus
    chord_progression = [
        [0, 3, 7],      # C minor (C, Eb, G)
        [0, 3, 7],      # C minor (C, Eb, G)
        [-5, -1, 2],    # G major (G, B, D)
        [-5, -1, 2]     # G major (G, B, D)
    ]
    
    # Extended chord progression for choruses and breakdowns
    ext_chord_progression = [
        [0, 3, 7, 10],      # Cm7 (C, Eb, G, Bb)
        [0, 3, 7, 10],      # Cm7 (C, Eb, G, Bb)
        [-5, -1, 2, 5],     # G7 (G, B, D, F)
        [-5, -1, 2, 5]      # G7 (G, B, D, F)
    ]
    
    # Main hook inspired by Boogie Oogie Oogie's iconic melody
    # Simplified for MIDI implementation
    main_melody = [
        0, 3, 7, 3, 0, 3, 7, 3,
        0, 3, 7, 3, 0, -2, -3, -5
    ]
    
    # Secondary hook elements for chorus
    secondary_melody = [
        7, 10, 12, 10, 7, 3, 0, -2,
        0, 3, 7, 10, 7, 3, 0, -5
    ]
    
    # Bass pattern - inspired by the original but with house feel
    bass_pattern = [
        0, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, -5, -5, -5, -5
    ]
    
    # Alternative bass pattern for variation
    alt_bass_pattern = [
        0, 0, 3, 0, -2, 0, 3, 0,
        0, 0, 3, 0, -5, -5, -3, -5
    ]
    
    # 90s house piano stab pattern
    piano_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 1, 0
    ]
    
    # Hi-hat pattern with classic house feel
    hihat_pattern = [
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7,
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7
    ]
    
    # Track structure - classic 90s house format
    sections = {
        "intro": (0.0, 0.12),        # DJ-friendly intro
        "build1": (0.12, 0.20),      # First build
        "verse1": (0.20, 0.32),      # First verse
        "chorus1": (0.32, 0.44),     # First chorus
        "breakdown": (0.44, 0.56),   # Breakdown/bridge
        "build2": (0.56, 0.64),      # Second build
        "verse2": (0.64, 0.76),      # Second verse
        "chorus2": (0.76, 0.92),     # Extended final chorus
        "outro": (0.92, 1.0)         # DJ-friendly outro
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
        # Use extended chords for chorus and breakdown
        if section in ["chorus1", "chorus2", "breakdown"]:
            current_chord = ext_chord_progression[chord_index]
        
        # Add piano/synth stabs
        for step in range(16):
            if piano_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                # Different intensities for different sections
                if section == "intro":
                    # Subtle piano in intro
                    piano_vol = get_vol(position, 60, 75)
                elif section in ["build1", "build2"]:
                    # Building intensity during builds
                    build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    piano_vol = get_vol(build_progress, 65, 85)
                elif section == "breakdown":
                    # Softer, atmospheric pads in breakdown
                    piano_vol = get_vol(position, 60, 75)
                elif section in ["chorus1", "chorus2"]:
                    # Full stabs in chorus
                    piano_vol = get_vol(position, 80, 95)
                else:  # verses and outro
                    piano_vol = get_vol(position, 70, 85)
                
                # Add piano/synth stab chord
                for note_idx, note in enumerate(current_chord):
                    piano_note = root_note + note
                    if 0 <= piano_note <= 127:
                        note_vol = safe_vol(piano_vol - (note_idx * 5))
                        note_length = 0.2 if section not in ["breakdown"] else 0.5
                        midi.addNote(2, 2, piano_note, beat_time, note_length, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS
            
            # Hi-hats - consistent house pattern
            if section != "breakdown" or position > 0.5:  # Reduced hats in first half of breakdown
                hat_vol = safe_vol(int(hihat_pattern[step] * get_vol(position, 70, 95)))
                midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)  # Closed hihat
                
                # Add open hi-hats for disco house feel
                if step % 4 == 2 and section not in ["intro", "breakdown"]:
                    open_hat_vol = get_vol(position, 70, 90)
                    midi.addNote(3, 9, 46, beat_time, 0.2, open_hat_vol)
            
            # Kick drum - four-on-the-floor house pattern
            if step % 4 == 0:  # On every quarter note
                kick_vol = get_vol(position, 90, 110)
                
                if section == "intro" and position < 0.06:
                    # Minimal kicks in early intro
                    if bar % 2 == 0:
                        midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol - 10)
                elif section == "breakdown":
                    # Reduced kicks in breakdown
                    if step == 0 or position > 0.5:  # Just downbeats in first half, normal in second half
                        midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol - 15)
                else:
                    # Full kick pattern in main sections
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
                    
                    # Add syncopated kick in chorus for dancing energy
                    if section in ["chorus1", "chorus2"] and bar % 2 == 1 and step == 0:
                        midi.addNote(3, 9, 36, beat_time + 3.75, 0.2, kick_vol - 20)  # Just before next downbeat
            
            # Snare/clap - on 2 and 4
            if step in [4, 12]:
                if section == "intro" and position < 0.06:
                    # No claps in early intro
                    pass
                elif section == "breakdown" and position < 0.5:
                    # Reduced claps in first half of breakdown
                    if step == 4:  # Just one clap per bar
                        midi.addNote(3, 9, 39, beat_time, 0.2, 85)  # Clap
                else:
                    # Regular claps in main sections
                    clap_vol = get_vol(position, 85, 100)
                    midi.addNote(3, 9, 39, beat_time, 0.2, clap_vol)  # Clap
                    
                    # Add snare layer in chorus for more punch
                    if section in ["chorus1", "chorus2"]:
                        midi.addNote(3, 9, 40, beat_time, 0.2, clap_vol - 15)  # Snare
            
            # BASS - house version of the disco bassline
            if section == "intro":
                # Gradually introduce bass
                if position > 0.06 and step % 4 == 0:  # Quarter notes in intro
                    bass_vol = get_vol(position, 75, 90)
                    bass_note = root_note + bass_pattern[step // 2] - 24  # 2 octaves down
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
            elif section == "breakdown":
                # Atmospheric bass in breakdown
                if step % 8 == 0:  # Sparse notes
                    bass_vol = get_vol(position, 70, 85)
                    bass_note = root_note + current_chord[0] - 24
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.6, bass_vol)
            elif section in ["build1", "build2"]:
                # Building intensity with more active bassline
                if step % 2 == 0:  # 8th notes
                    build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    bass_vol = get_vol(build_progress, 80, 100)
                    bass_idx = step // 2 % len(bass_pattern)
                    bass_note = root_note + bass_pattern[bass_idx] - 24
                    if 0 <= bass_note <= 127:
                        note_length = 0.2 + (build_progress * 0.1)  # Getting fuller as it builds
                        midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            else:
                # Full driving bassline in main sections
                if step % 2 == 0:  # 8th notes for driving feel
                    bass_vol = get_vol(position, 85, 105)
                    
                    # Choose pattern based on section
                    if section in ["verse1", "verse2"]:
                        bass_idx = step // 2 % len(bass_pattern)
                        bass_note = root_note + bass_pattern[bass_idx] - 24
                    else:  # chorus and outro
                        bass_idx = step // 2 % len(alt_bass_pattern)
                        bass_note = root_note + alt_bass_pattern[bass_idx] - 24
                    
                    if 0 <= bass_note <= 127:
                        note_length = 0.22  # Slightly detached notes for house feel
                        midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # LEAD SYNTH - "Boogie Oogie Oogie" iconic elements
            if section == "intro":
                # Sparse melodic hints in intro
                if position > 0.08 and step % 8 == 0:
                    melody_idx = (bar % 2 * 4 + step // 8) % 8
                    melody_note = root_note + main_melody[melody_idx]
                    melody_vol = get_vol(position, 65, 80)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.5, melody_vol)
            elif section in ["verse1", "verse2"]:
                # Main theme in verses
                if step % 2 == 0:  # 8th notes
                    melody_idx = (bar % 2 * 8 + step // 2) % len(main_melody)
                    melody_note = root_note + main_melody[melody_idx]
                    melody_vol = get_vol(position, 75, 90)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.3, melody_vol)
            elif section in ["chorus1", "chorus2"]:
                # Chorus hook - "Boogie Oogie Oogie" iconic feel
                if step % 2 == 0:  # 8th notes for energy
                    chord_idx = bar % len(chord_progression)
                    # Alternate between main and secondary melodies
                    if chord_idx < 2:  # Use main melody for C minor sections
                        melody_idx = (step // 2) % len(main_melody)
                        melody_note = root_note + main_melody[melody_idx]
                    else:  # Use secondary melody for G major sections
                        melody_idx = (step // 2) % len(secondary_melody)
                        melody_note = root_note + secondary_melody[melody_idx]
                    
                    melody_vol = get_vol(position, 85, 100)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.25, melody_vol)
                
                # Add octave doubling for chorus intensity
                if bar % 2 == 1 and step % 4 == 0:
                    melody_idx = (step // 4) % 4
                    melody_note = root_note + main_melody[melody_idx * 4] + 12  # Up an octave
                    melody_vol = get_vol(position, 70, 85)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.25, melody_vol)
            elif section == "breakdown":
                # Atmospheric elements
                if step % 8 == 0:
                    # Use chord tones for ethereal feel
                    chord_tone_idx = (bar + step // 8) % len(current_chord)
                    melody_note = root_note + current_chord[chord_tone_idx] + 12  # Up an octave
                    melody_vol = get_vol(position, 70, 85)
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 1.0, melody_vol)
            elif section in ["build1", "build2"]:
                # Building intensity with arpeggios
                if step % 2 == 0:
                    build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    arp_idx = step // 2 % len(current_chord)
                    # Rising effect as it builds
                    octave_shift = int(build_progress * 2) * 12
                    arp_note = root_note + current_chord[arp_idx] + octave_shift
                    arp_vol = get_vol(build_progress, 70, 90)
                    if 0 <= arp_note <= 127:
                        midi.addNote(0, 0, arp_note, beat_time, 0.2, arp_vol)
            elif section == "outro":
                # Fading melody elements
                if step % 4 == 0:
                    fade_factor = 1.0 - ((position - 0.92) / 0.08)
                    melody_idx = step // 4 % 4
                    melody_note = root_note + main_melody[melody_idx * 4]
                    melody_vol = safe_vol(int(get_vol(position, 70, 85) * fade_factor))
                    if 0 <= melody_note <= 127:
                        midi.addNote(0, 0, melody_note, beat_time, 0.4, melody_vol)
            
            # PERCUSSION ELEMENTS - classic house/disco elements
            
            # Tambourine - iconic disco element retained in house remix
            if section not in ["intro", "breakdown"] or (section == "breakdown" and position > 0.5):
                if step % 2 == 1:  # Offbeats
                    tamb_vol = get_vol(position, 60, 80)
                    midi.addNote(3, 9, 54, beat_time, 0.1, tamb_vol)
            
            # Add disco tom fills at phrase endings
            if (section in ["chorus1", "chorus2"] or section == "build2") and bar % 4 == 3 and step >= 12:
                fill_vol = get_vol(position, 75, 90)
                if step == 12:
                    midi.addNote(3, 9, 48, beat_time, 0.1, fill_vol)  # High tom
                elif step == 14:
                    midi.addNote(3, 9, 45, beat_time, 0.1, fill_vol)  # Mid tom
                elif step == 15:
                    midi.addNote(3, 9, 41, beat_time, 0.1, fill_vol)  # Low tom
            
            # Add disco funk elements - classic to the original song
            if section in ["chorus1", "chorus2"]:
                # Cowbell for the authentic disco feel
                if step % 8 == 6:
                    cowbell_vol = get_vol(position, 65, 80)
                    midi.addNote(3, 9, 56, beat_time, 0.1, cowbell_vol)
                
                # Clave rhythm for Latin flavor in the chorus
                if bar % 2 == 1 and step in [0, 3, 7, 10]:
                    clave_vol = get_vol(position, 60, 75)
                    midi.addNote(3, 9, 75, beat_time, 0.1, clave_vol)  # Claves
    
    # Create output directory
    os.makedirs("output/remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_boogie_oogie_remix(bpm=122, length_minutes=4.5):
    """Generate a 90s house remix of Boogie Oogie Oogie"""
    
    try:
        # Original is approximately in C minor
        root_note = 60  # C4
        key_name = 'Cm'
        
        # Validate BPM
        if bpm not in [108, 118, 122, 128]:
            print(f"Invalid BPM {bpm}. Defaulting to 122 BPM.")
            bpm = 122
        
        now = datetime.now()
        filename = f"output/remixes/BOOGIE_OOGIE_OOGIE_90S_HOUSE_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_boogie_oogie_remix(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created Boogie Oogie Oogie 90s house remix in {key_name} at {bpm} BPM")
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
    print("Starting Boogie Oogie Oogie 90s house remix generation...")
    # Use one of the user's preferred BPMs: 108, 118, 122, or 128
    selected_bpm = 122  # You can change to 108, 118, or 128
    filename = generate_boogie_oogie_remix(bpm=selected_bpm, length_minutes=4.5)
    if filename:
        print(f"Remix created successfully: {filename}")
    else:
        print("Failed to create remix.")