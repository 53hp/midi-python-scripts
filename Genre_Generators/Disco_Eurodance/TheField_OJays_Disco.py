from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_the_field_style_remix(output_file: str, bpm: int = 128, length_minutes: float = 5.0, root_note: int = 57):
    """
    Create a remix of "I Love Music" by The O'Jays in the style of The Field (Axel Willner).
    
    Features The Field's signature elements:
    - Hypnotic, repetitive loops with micro-variations
    - Minimal techno 4/4 beat with subtle shifts
    - Gradual filter sweeps and slow transformations
    - Extended track length (7 minutes by default)
    - Spacious atmosphere with reverb-like effects
    
    Root note 57 = A3 (approximation of original key)
    # BPM set to 128 as requested (slightly faster than typical for The Field)
    BPM set to 128 (slightly faster than typical for The Field)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 81)    # Track 0: Looped/sampled elements (Device ch 1) - Synth
    midi.addProgramChange(1, 1, 0, 38)    # Track 1: Bass (Device ch 2) - Synth bass
    midi.addProgramChange(2, 2, 0, 91)    # Track 2: Pad/atmosphere (Device ch 3) - Pad synth
    # Track 3: Drums (Device ch 10)
    
    # Calculate total bars for track length
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # I Love Music chord progression (simplified)
    chord_progression = [
        [0, 4, 7],      # A major (A, C#, E)
        [5, 9, 12],     # D major (D, F#, A)
        [-5, -1, 2],    # E major (E, G#, B)
        [0, 4, 7]       # A major (A, C#, E)
    ]
    
    # Short melodic loops inspired by "I Love Music" motifs
    # In The Field's style, these will be repeated extensively with subtle variations
    sample_loop1 = [
        0, 2, 4, 7, 9, 7, 4, 2,
        0, 2, 4, 7, 9, 7, 4, 2
    ]
    
    # Secondary loop for layering
    sample_loop2 = [
        7, 9, 11, 12, 11, 9, 7, 4,
        7, 9, 11, 12, 11, 9, 7, 4
    ]
    
    # Micro-variation patterns - determine when tiny changes occur
    micro_variation_pattern = [
        0, 0, 0, 1, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, 1, 0
    ]
    
    # The Field-style minimal bass pattern - very simple and hypnotic
    bass_pattern = [
        0, -999, 0, -999, 0, -999, 0, -999,
        0, -999, 0, -999, 0, -999, 0, -999
    ]
    
    # Alternative bass pattern for subtle variation
    alt_bass_pattern = [
        0, -999, 0, -999, -5, -999, -5, -999,
        0, -999, 0, -999, -5, -999, 0, -999
    ]
    
    # Hi-hat pattern with typical minimal techno feel
    hihat_pattern = [
        0.9, 0.5, 0.7, 0.5, 0.9, 0.5, 0.7, 0.5,
        0.9, 0.5, 0.7, 0.5, 0.9, 0.5, 0.7, 0.5
    ]
    
    # Track structure - The Field often uses very gradual transitions
    sections = {
        "intro": (0.0, 0.01),        # Minimal intro
        "loop1": (0.01, 0.25),       # First loop establishment
        "loop1_var": (0.25, 0.4),   # First loop with variations
        "transition": (0.4, 0.55),  # Gradual transition (filter sweep)
        "loop2": (0.55, 0.7),       # Second loop establishment
        "build": (0.7, 0.85),       # Building intensity
        "peak": (0.85, 0.95),       # Peak intensity
        "outro": (0.95, 1.0)        # Gradual fade out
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
        
        # Add atmospheric pad layers - create the ambient backdrop
        if bar % 8 == 0:  # Add new layer every 8 bars
            # The Field often has long, sustained pad sounds
            pad_vol = get_vol(position, 45, 65)  # Quite subtle
            
            # Choose notes from current chord
            for note_idx, note in enumerate(current_chord):
                pad_note = root_note + note + 12  # Up an octave
                if 0 <= pad_note <= 127:
                    note_vol = safe_vol(pad_vol - (note_idx * 5))
                    # Very long notes for atmospheric effect
                    midi.addNote(2, 2, pad_note, time, 16.0, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS - The Field style minimal techno beat
            
            # Kick drum - straightforward 4/4 pattern
            if step % 4 == 0:  # On every quarter note
                # Different intensities per section
                if section == "intro":
                    if position < 0.05:
                        if bar % 4 == 0:  # Very sparse to start
                            kick_vol = get_vol(position, 70, 85)
                            midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
                    else:
                        kick_vol = get_vol(position, 75, 90)
                        midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
                elif section == "build" or section == "peak":
                    kick_vol = get_vol(position, 90, 105)
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
                else:
                    kick_vol = get_vol(position, 85, 95)
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Hi-hats - consistent minimal pattern
            if section != "intro" or position > 0.05:
                hat_vol = safe_vol(int(hihat_pattern[step] * get_vol(position, 60, 80)))
                midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)
                
                # Add occasional open hi-hat
                if step % 8 == 7 and (section != "intro" or position > 0.08):
                    open_hat_vol = get_vol(position, 50, 70)
                    midi.addNote(3, 9, 46, beat_time, 0.2, open_hat_vol)
            
            # Minimal snare/clap - very subdued
            if step in [4, 12]:
                # No claps in early intro
                if not (section == "intro" and position < 0.07):
                    if section == "build" or section == "peak":
                        clap_vol = get_vol(position, 75, 90)
                    else:
                        clap_vol = get_vol(position, 65, 80)
                    
                    # Use rim instead of snare for more minimal feel
                    midi.addNote(3, 9, 37, beat_time, 0.1, clap_vol)
            
            # BASS - The Field often uses very simple, hypnotic bass
            if section == "intro":
                # Very minimal bass in intro
                if position > 0.05 and step % 8 == 0:  # Very sparse
                    bass_vol = get_vol(position, 70, 80)
                    bass_note = root_note + current_chord[0] - 24  # 2 octaves down
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.4, bass_vol)
            
            elif section == "outro":
                # Fading bass in outro
                if step % 4 == 0:  # Quarter notes
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    bass_vol = safe_vol(int(get_vol(position, 75, 85) * fade_factor))
                    bass_note = root_note + current_chord[0] - 24
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
            
            else:  # All main sections
                # Simple eighth note pattern
                if step % 2 == 0:
                    bass_idx = step // 2
                    
                    # Choose pattern based on section for subtle variation
                    if section in ["loop1", "loop2"]:
                        bass_offset = bass_pattern[bass_idx]
                    else:
                        # Subtle variation in other sections
                        if bar % 4 < 3:  # 3 bars main pattern, 1 bar variation
                            bass_offset = bass_pattern[bass_idx]
                        else:
                            bass_offset = alt_bass_pattern[bass_idx]
                    
                    if bass_offset != -999:  # Skip rests
                        bass_vol = get_vol(position, 75, 90)
                        
                        # Base on current chord
                        if bass_offset == 0:
                            bass_note = root_note + current_chord[0] - 24
                        else:
                            bass_note = root_note + bass_offset - 24
                        
                        if 0 <= bass_note <= 127:
                            note_length = 0.3  # Slightly longer for more weight
                            midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # LOOPED SAMPLES - The Field's signature repetitive loops with micro-variations
            
            # Choose loop based on section
            current_loop = sample_loop1 if section in ["intro", "loop1", "loop1_var", "transition", "outro"] else sample_loop2
            
            # The Field often uses a primary loop but with different filter states
            # We'll simulate this with volume and octave variations
            if section == "intro":
                # Gradual introduction of first loop
                if position > 0.05 and step % 2 == 0:  # 8th notes
                    sample_idx = step // 2 % len(current_loop)
                    sample_note = root_note + current_loop[sample_idx]
                    # Gradually increasing volume
                    sample_vol = get_vol((position - 0.05) * 5, 60, 75)  # Scale to go from 0-1 in the intro section
                    if 0 <= sample_note <= 127:
                        midi.addNote(0, 0, sample_note, beat_time, 0.2, sample_vol)
            
            elif section in ["loop1", "loop2"]:
                # Established loop
                if step % 2 == 0:  # 8th notes
                    sample_idx = step // 2 % len(current_loop)
                    sample_note = root_note + current_loop[sample_idx]
                    sample_vol = get_vol(position, 75, 85)
                    if 0 <= sample_note <= 127:
                        midi.addNote(0, 0, sample_note, beat_time, 0.2, sample_vol)
            
            elif section == "loop1_var":
                # First loop with micro-variations
                if step % 2 == 0:  # 8th notes
                    sample_idx = step // 2 % len(current_loop)
                    
                    # Introduce micro-variations
                    variation_idx = step // 2 % len(micro_variation_pattern)
                    if micro_variation_pattern[variation_idx] == 1 and bar % 4 == 3:
                        # Slight pitch variation
                        pitch_var = random.choice([-1, 1, 2])
                        sample_note = root_note + current_loop[sample_idx] + pitch_var
                    else:
                        sample_note = root_note + current_loop[sample_idx]
                    
                    sample_vol = get_vol(position, 75, 85)
                    if 0 <= sample_note <= 127:
                        midi.addNote(0, 0, sample_note, beat_time, 0.2, sample_vol)
            
            elif section == "transition":
                # Gradual filter-like transition between loops
                # Simulate by crossfading between loops
                if step % 2 == 0:  # 8th notes
                    transition_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    sample_idx = step // 2 % len(sample_loop1)
                    
                    # First loop fading out
                    if transition_progress < 0.7:  # Keep loop1 for 70% of transition
                        loop1_fade = 1.0 - (transition_progress / 0.7)  # Normalize to 0-1
                        sample_note = root_note + sample_loop1[sample_idx]
                        sample_vol = safe_vol(int(get_vol(position, 75, 85) * loop1_fade))
                        if 0 <= sample_note <= 127:
                            midi.addNote(0, 0, sample_note, beat_time, 0.2, sample_vol)
                    
                    # Second loop fading in
                    if transition_progress > 0.3:  # Start loop2 after 30% of transition
                        loop2_fade = min(1.0, (transition_progress - 0.3) / 0.7)  # Normalize to 0-1
                        sample_note = root_note + sample_loop2[sample_idx]
                        sample_vol = safe_vol(int(get_vol(position, 75, 85) * loop2_fade))
                        if 0 <= sample_note <= 127:
                            midi.addNote(0, 0, sample_note, beat_time, 0.2, sample_vol)
            
            elif section == "build":
                # Building intensity - layer original loop with variations
                if step % 2 == 0:  # Main loop on 8th notes
                    sample_idx = step // 2 % len(current_loop)
                    sample_note = root_note + current_loop[sample_idx]
                    sample_vol = get_vol(position, 80, 90)
                    if 0 <= sample_note <= 127:
                        midi.addNote(0, 0, sample_note, beat_time, 0.2, sample_vol)
                
                # Add second layer with some octave shifts
                if step % 4 == 1:  # Offbeat from main pattern
                    build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    
                    if build_progress > 0.3:  # Start after 30% into build
                        layer_fade = min(1.0, (build_progress - 0.3) / 0.7)
                        sample_idx = (step // 4) % len(current_loop)
                        # Up an octave for contrast
                        sample_note = root_note + current_loop[sample_idx] + 12
                        sample_vol = safe_vol(int(get_vol(position, 70, 85) * layer_fade))
                        if 0 <= sample_note <= 127:
                            midi.addNote(0, 0, sample_note, beat_time, 0.15, sample_vol)
            
            elif section == "peak":
                # Full intensity with multiple layers
                
                # Main loop
                if step % 2 == 0:
                    sample_idx = step // 2 % len(current_loop)
                    sample_note = root_note + current_loop[sample_idx]
                    sample_vol = get_vol(position, 85, 95)
                    if 0 <= sample_note <= 127:
                        midi.addNote(0, 0, sample_note, beat_time, 0.2, sample_vol)
                
                # Second layer - octave up
                if step % 2 == 1:  # Offbeat
                    sample_idx = (step // 2 + 1) % len(current_loop)  # Offset for variation
                    sample_note = root_note + current_loop[sample_idx] + 12
                    sample_vol = get_vol(position, 75, 85)
                    if 0 <= sample_note <= 127:
                        midi.addNote(0, 0, sample_note, beat_time, 0.15, sample_vol)
                
                # Occasional chord stabs for emphasis
                if step == 0 and bar % 4 == 0:
                    for note_idx, note in enumerate(current_chord):
                        stab_note = root_note + note + 12
                        stab_vol = get_vol(position, 80, 90) - (note_idx * 5)
                        if 0 <= stab_note <= 127:
                            midi.addNote(0, 0, stab_note, beat_time, 0.5, stab_vol)
            
            elif section == "outro":
                # Gradual fade out of elements
                if step % 2 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    sample_idx = step // 2 % len(current_loop)
                    sample_note = root_note + current_loop[sample_idx]
                    sample_vol = safe_vol(int(get_vol(position, 75, 85) * fade_factor))
                    if 0 <= sample_note <= 127:
                        midi.addNote(0, 0, sample_note, beat_time, 0.2, sample_vol)
    
    # Create output directory
    os.makedirs("output/remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_the_field_style_remix(bpm=128, length_minutes=5.0):
    """Generate a The Field style remix of I Love Music by The O'Jays"""
    
    try:
        # Original song approximated key
        root_note = 57  # A3
        key_name = 'A'
        
        # The Field typically works at 120-125 BPM, but we're using 128 as requested
        if bpm != 128:
            print(f"Note: Adjusting to 128 BPM as requested.")
            bpm = 128
        
        now = datetime.now()
        filename = f"output/remixes/I_LOVE_MUSIC_THE_FIELD_STYLE_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_the_field_style_remix(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created I Love Music (The Field Style) remix in {key_name} at {bpm} BPM")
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
    print("Starting The Field style remix generation...")
    # Using typical tempo for The Field (slower than trance, more hypnotic)
    selected_bpm = 128
    # 5-minute duration as requested
    filename = generate_the_field_style_remix(bpm=selected_bpm, length_minutes=5.0)
    if filename:
        print(f"Remix created successfully: {filename}")
    else:
        print("Failed to create remix.")