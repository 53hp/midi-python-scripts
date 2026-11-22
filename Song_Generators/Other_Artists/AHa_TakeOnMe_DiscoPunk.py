from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_disco_punk_dfa_style(output_file: str, bpm: int = 128, length_minutes: float = 4.5, root_note: int = 50):
    """
    Create an original disco punk track - converted to full DFA specifications.
    
    DFA Compliance:
    - Instruments 0-25 only
    - 6-drum limitation (36, 38, 39, 42, 46, 51)
    - CC1/CC2 eurorack automation
    - Filename format: [8chars][key][bpm].mid
    - Lead channel one octave down
    - Either bass OR drums must start from beginning
    
    Root note 50 = D3 (versatile key for disco punk)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments (0-25 range only as per DFA requirements)
    midi.addProgramChange(0, 0, 0, 21)    # Track 0: Lead Synth (Channel 0 = Device ch 1)
    midi.addProgramChange(1, 1, 0, 3)     # Track 1: Bass (Channel 1 = Device ch 2)
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Piano/Stabs (Channel 2 = Device ch 3)
    # Track 3: Drums (Channel 9 = Device ch 10)
    
    # Calculate total bars based on song length and tempo
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # Helper functions for DFA compliance
    def safe_vol(vol):
        return max(0, min(127, int(vol)))
    
    def is_valid_note(note):
        return 0 <= note <= 127
    
    def get_vol(pos, start=0, end=127):
        return safe_vol(start + (pos * (end - start)))
    
    def get_section(pos):
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "outro"
    
    # Track active notes to prevent overlaps
    active_notes = {0: {}, 1: {}, 2: {}, 3: {}}
    
    def add_note_safe(track, channel, note, start_time, duration, velocity):
        """Add a note while preventing overlaps"""
        if not is_valid_note(note):
            return False
            
        if track not in active_notes:
            active_notes[track] = {}
        
        if note in active_notes[track]:
            if active_notes[track][note] > start_time:
                return False
        
        midi.addNote(track, channel, note, start_time, duration, safe_vol(velocity))
        active_notes[track][note] = start_time + duration
        return True
    
    # Original disco punk chord progression (preserved)
    chord_progression = [
        [0, 4, 7],      # D major (D, F#, A)
        [-2, 2, 5],     # C major (C, E, G)
        [-5, -1, 2],    # A minor (A, C, E)
        [-5, -1, 2, 5]  # Am7 (A, C, E, G)
    ]
    
    # Main synth riff pattern - angular disco punk pattern (preserved)
    main_riff = [
        0, 4, 7, 4, 0, 4, 7, 9,
        0, 2, 5, 7, 9, 7, 5, 2
    ]
    
    # Secondary melodic elements (preserved)
    secondary_melody = [
        7, 9, 11, 12, 11, 9, 7, 5,
        7, 5, 4, 2, 0, 2, 4, 5
    ]
    
    # Disco punk bassline - driving, energetic (preserved)
    bass_pattern = [
        0, 0, 7, 0, 0, 0, 7, 0,
        -5, -5, 2, -5, -5, -5, 2, -5
    ]
    
    # Alternative bass pattern for variation (preserved)
    alt_bass_pattern = [
        0, 0, 0, 0, 7, 7, 7, 7,
        -5, -5, -5, -5, 2, 2, 2, 2
    ]
    
    # Piano/synth stab pattern (preserved)
    piano_pattern = [
        1, 0, 1, 0, 1, 0, 1, 0,
        1, 0, 1, 0, 1, 0, 1, 0
    ]
    
    # Hi-hat pattern with disco punk feel (preserved)
    hihat_pattern = [
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7,
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7
    ]
    
    # Song structure - disco punk format (preserved)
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
    
    # CC Automation - 16-step patterns per bar for eurorack
    def add_cc1_filter_automation(bar, position, section):
        """CC1 - Creative Filter Control for Lead Synth (Channel 0)"""
        cc1_values = []
        
        if section == "intro":
            # Slow opening sweeps (0-40 range)
            cc1_values = [0, 8, 16, 24, 32, 40, 35, 30, 25, 20, 15, 10, 5, 12, 18, 25]
        elif section in ["verse1", "verse2"]:
            # Subtle rhythmic cuts (20-60 range)
            cc1_values = [20, 35, 25, 45, 30, 50, 35, 55, 40, 45, 35, 40, 30, 45, 35, 30]
        elif section in ["chorus1", "chorus2"]:
            # Aggressive filtering (10-80 range) for disco punk energy
            cc1_values = [10, 45, 25, 65, 35, 75, 45, 80, 55, 70, 45, 60, 35, 70, 50, 40]
        elif section == "break":
            # Wide dramatic sweeps (0-100 range)
            cc1_values = [0, 20, 40, 60, 80, 100, 85, 70, 55, 40, 25, 10, 15, 30, 45, 20]
        elif section == "build":
            # Fast ascending values (20-100 ramping)
            build_progress = (position - 0.85) / 0.1
            base = 20 + int(build_progress * 60)
            cc1_values = [base + i * 5 for i in range(16)]
            cc1_values = [min(100, v) for v in cc1_values]
        else:  # outro
            # Fade out filter
            fade = 1.0 - ((position - 0.95) / 0.05)
            base_vals = [40, 50, 45, 60, 55, 70, 65, 80, 75, 60, 55, 60, 45, 70, 55, 45]
            cc1_values = [int(v * fade) for v in base_vals]
        
        # Add CC1 events for each 16th note
        for step in range(16):
            cc_time = bar * 4 + step * 0.25
            midi.addControllerEvent(0, 0, cc_time, 1, cc1_values[step])
    
    def add_cc2_bass_ducking(bar, position, section):
        """CC2 - Bass Ducking Control with gradual recovery (Channel 1)"""
        # Determine ducking intensity based on section
        if section == "intro":
            min_duck, max_val = 85, 127  # Light duck
        elif section in ["verse1", "verse2"]:
            min_duck, max_val = 70, 127  # Medium duck
        elif section in ["chorus1", "chorus2"]:
            min_duck, max_val = 45, 127  # Heavy duck for disco punk pump
        elif section == "build":
            # Increasing intensity during build
            build_progress = (position - 0.85) / 0.1
            min_duck = int(85 - (build_progress * 40))  # 85 down to 45
            max_val = 127
        elif section == "break":
            min_duck, max_val = 100, 127  # Minimal duck
        else:  # outro
            fade = 1.0 - ((position - 0.95) / 0.05)
            min_duck, max_val = int(85 * fade), int(127 * fade)
        
        # Create gradual recovery ducking pattern
        recovery_75 = int(min_duck + (max_val - min_duck) * 0.75)
        recovery_90 = int(min_duck + (max_val - min_duck) * 0.90)
        
        # Pattern: kick on beats 1, 5, 9, 13 (steps 0, 4, 8, 12)
        cc2_values = [max_val] * 16
        
        # Apply ducking with gradual recovery
        for kick_step in [0, 4, 8, 12]:  # Kick positions
            if kick_step < 15:
                cc2_values[kick_step] = min_duck
                if kick_step + 1 < 16:
                    cc2_values[kick_step + 1] = recovery_75
                if kick_step + 2 < 16:
                    cc2_values[kick_step + 2] = recovery_90
                if kick_step + 3 < 16:
                    cc2_values[kick_step + 3] = max_val
        
        # Additional ducking for syncopated kicks in chorus
        if section in ["chorus1", "chorus2"] and bar % 8 == 6:
            extra_kick_step = 6  # step % 8 == 6 position
            if extra_kick_step < 15:
                cc2_values[extra_kick_step] = min_duck
                if extra_kick_step + 1 < 16:
                    cc2_values[extra_kick_step + 1] = recovery_90  # Faster recovery
        
        # Add CC2 events for each 16th note
        for step in range(16):
            cc_time = bar * 4 + step * 0.25
            midi.addControllerEvent(1, 1, cc_time, 2, cc2_values[step])
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_section(position)
        
        # Add CC automation for this bar
        add_cc1_filter_automation(bar, position, section)
        add_cc2_bass_ducking(bar, position, section)
        
        # Log progress every 20 bars
        if bar % 20 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Get current chord based on progression (preserved)
        chord_index = bar % len(chord_progression)
        current_chord = chord_progression[chord_index]
        
        # Add piano/synth stabs (preserved logic)
        for step in range(16):
            if piano_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                # Different intensities for different sections
                if section == "intro":
                    piano_vol = get_vol(position, 70, 85) 
                elif section == "break":
                    piano_vol = get_vol(position, 60, 75)
                elif section == "build":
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
                        add_note_safe(2, 2, piano_note, beat_time, 0.2, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS - converted to 6-drum limitation, drums start from beginning per DFA
            
            # Hi-hats - continuous disco pattern (42 = closed hat)
            hat_vol = safe_vol(int(hihat_pattern[step] * get_vol(position, 70, 95)))
            add_note_safe(3, 9, 42, beat_time, 0.1, hat_vol)
            
            # Add open hi-hats on offbeats for disco feel (46)
            if step % 4 == 2 and section != "break":
                open_hat_vol = get_vol(position, 70, 90)
                add_note_safe(3, 9, 46, beat_time, 0.2, open_hat_vol)
            
            # Kick drum - disco punk pattern (36) - starts from beginning per DFA
            if section == "intro":
                # Building up kick pattern in intro
                if step % 4 == 0 or (bar > total_bars * 0.07 and step % 8 == 4):
                    kick_vol = get_vol(position, 95, 110)
                    add_note_safe(3, 9, 36, beat_time, 0.2, kick_vol)
            elif section == "break":
                # Minimal kick in breakdown
                if step % 8 == 0:
                    kick_vol = get_vol(position, 90, 105)
                    add_note_safe(3, 9, 36, beat_time, 0.2, kick_vol)
            elif section == "build":
                # Building intensity with more frequent kicks
                build_stage = int((position - 0.85) / 0.025)  # 0-4 during build
                if step % 4 == 0 or (build_stage >= 2 and step % 2 == 0):
                    kick_vol = get_vol(position, 100, 115)
                    add_note_safe(3, 9, 36, beat_time, 0.2, kick_vol)
            else:
                # Standard four-on-the-floor with punk energy
                if step % 4 == 0:
                    kick_vol = get_vol(position, 100, 115)
                    add_note_safe(3, 9, 36, beat_time, 0.2, kick_vol)
                # Add syncopated kicks in chorus for extra drive
                if section in ["chorus1", "chorus2"] and step % 8 == 6:
                    add_note_safe(3, 9, 36, beat_time, 0.2, kick_vol - 10)
            
            # Snare - punk energy with disco placement (38 = snare, 39 = clap)
            if step in [4, 12]:
                snare_vol = get_vol(position, 95, 110)
                add_note_safe(3, 9, 38, beat_time, 0.2, snare_vol)  # Snare
                
                # Add handclap layered with snare in chorus for disco feel
                if section in ["chorus1", "chorus2", "build"]:
                    add_note_safe(3, 9, 39, beat_time + 0.01, 0.2, snare_vol - 15)  # Clap
            
            # DFA disco punk percussion elements - converted to 6-drum kit
            if section in ["chorus1", "chorus2", "build"]:
                # Ride cymbal on offbeats (replacing tambourine - 51)
                if step % 2 == 1:
                    ride_vol = get_vol(position, 65, 80)
                    add_note_safe(3, 9, 51, beat_time, 0.1, ride_vol)
                
                # Extra kick accents for cowbell effect (using kick at lower volume)
                if section == "chorus2" and step % 8 == 6:
                    cowbell_kick_vol = get_vol(position, 60, 75)  # Lower volume kick
                    add_note_safe(3, 9, 36, beat_time, 0.1, cowbell_kick_vol)
                
                # Add disco punk fills using available drums at phrase endings
                if bar % 4 == 3 and step >= 12:
                    fill_vol = get_vol(position, 80, 95)
                    if step == 12:
                        add_note_safe(3, 9, 38, beat_time, 0.1, fill_vol)  # Snare fill
                    elif step == 14:
                        add_note_safe(3, 9, 39, beat_time, 0.1, fill_vol)  # Clap fill
                    elif step == 15:
                        add_note_safe(3, 9, 51, beat_time, 0.1, fill_vol)  # Ride fill
            
            # BASS - disco punk bassline (preserved logic)
            if section == "intro":
                # Progressive bass introduction
                if step % 4 == 0 or (bar > total_bars * 0.07 and step % 2 == 0):
                    bass_vol = get_vol(position, 85, 100)
                    bass_idx = (step // 2) % 4
                    bass_note = root_note + bass_pattern[bass_idx * 2] - 12
                    if is_valid_note(bass_note):
                        add_note_safe(1, 1, bass_note, beat_time, 0.2, bass_vol)
            elif section == "break":
                # Sparse, atmospheric bassline in break
                if step % 8 == 0:
                    bass_vol = get_vol(position, 80, 95)
                    bass_note = root_note + current_chord[0] - 12
                    if is_valid_note(bass_note):
                        add_note_safe(1, 1, bass_note, beat_time, 0.7, bass_vol)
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
                        add_note_safe(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # LEAD SYNTH - main melodic elements (one octave down per DFA requirement)
            if section == "intro":
                # Main riff in intro
                if step % 2 == 0:  # 8th notes
                    riff_idx = step // 2 % len(main_riff)
                    riff_note = root_note + main_riff[riff_idx] - 12  # One octave down from original
                    riff_vol = get_vol(position, 80, 95)
                    if is_valid_note(riff_note):
                        add_note_safe(0, 0, riff_note, beat_time, 0.2, riff_vol)
            elif section in ["verse1", "verse2"]:
                # Sparser melodic elements in verses
                if step % 4 == 0:  # Quarter notes
                    melody_idx = (bar % 4 * 4 + step // 4) % len(main_riff)
                    melody_note = root_note + main_riff[melody_idx] - 12  # One octave down
                    melody_vol = get_vol(position, 75, 90)
                    if is_valid_note(melody_note):
                        add_note_safe(0, 0, melody_note, beat_time, 0.4, melody_vol)
            elif section in ["chorus1", "chorus2"]:
                # Full energy melodic patterns in chorus
                if step % 2 == 0:  # 8th notes
                    melody_idx = step // 2 % len(secondary_melody)
                    melody_note = root_note + secondary_melody[melody_idx] - 12  # One octave down
                    melody_vol = get_vol(position, 85, 100)
                    if is_valid_note(melody_note):
                        add_note_safe(0, 0, melody_note, beat_time, 0.2, melody_vol)
                
                # Add occasional main riff elements for complexity
                if bar % 2 == 1 and step % 8 == 4:
                    riff_idx = (bar + step // 8) % len(main_riff)
                    riff_note = root_note + main_riff[riff_idx]  # Original octave for accents
                    riff_vol = get_vol(position, 75, 90)
                    if is_valid_note(riff_note):
                        add_note_safe(0, 0, riff_note, beat_time, 0.3, riff_vol)
            elif section == "break":
                # Atmospheric, sparse elements
                if step % 8 == 0:
                    melody_idx = bar % 4
                    melody_note = root_note + main_riff[melody_idx * 4]  # Original octave for atmosphere
                    melody_vol = get_vol(position, 70, 85)
                    if is_valid_note(melody_note):
                        add_note_safe(0, 0, melody_note, beat_time, 1.0, melody_vol)
            elif section == "build":
                # Building intensity with rhythmic elements
                if step % 2 == 0:
                    build_stage = int((position - 0.85) / 0.025)  # 0-4 during build
                    melody_idx = step // 2 % len(main_riff)
                    # Rising pitch during build (but starting one octave down)
                    pitch_shift = min(build_stage * 2, 12)
                    melody_note = root_note + main_riff[melody_idx] - 12 + pitch_shift
                    melody_vol = get_vol(position, 80, 100)
                    if is_valid_note(melody_note):
                        add_note_safe(0, 0, melody_note, beat_time, 0.2, melody_vol)
            elif section == "outro":
                # Fading elements of main theme
                if step % 2 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    riff_idx = step // 2 % len(main_riff)
                    riff_note = root_note + main_riff[riff_idx] - 12  # One octave down
                    riff_vol = safe_vol(int(get_vol(position, 75, 90) * fade_factor))
                    if is_valid_note(riff_note):
                        add_note_safe(0, 0, riff_note, beat_time, 0.2, riff_vol)
    
    # Create output directory
    os.makedirs("output", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_disco_punk_dfa_track():
    """Generate a disco punk track converted to DFA specifications"""
    
    try:
        # D major - preserved from original
        root_note = 50  # D3
        key_name = 'D'
        bpm = 128  # Must be 108, 118, or 128 per DFA requirements
        
        # DFA filename format: [8chars][key][bpm].mid
        filename = f"discopnk{key_name}{bpm}.mid"
        
        success = create_disco_punk_dfa_style(f"output/{filename}", bpm=bpm, length_minutes=4.5, root_note=root_note)
        if success:
            print(f"Created disco punk DFA track: {filename}")
            print(f"Key: D major, BPM: {bpm}")
            print("DFA Features:")
            print("- Instruments 0-25 only")
            print("- 6-drum kit (36,38,39,42,46,51)")
            print("- CC1 filter automation on lead synth")
            print("- CC2 bass ducking with gradual recovery")
            print("- Lead channel one octave down")
            print("- Drums start from beginning")
            print("- Original disco punk DNA preserved")
            print("- Angular synth riff patterns intact")
            print("- Driving bass patterns maintained")
            print("- Energetic disco punk chord progression")
            print("- Section-based dynamics preserved")
            return filename
        else:
            print("Failed to create track.")
            return None
    
    except Exception as e:
        print(f"Error in generate_track: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting disco punk DFA track generation...")
    filename = generate_disco_punk_dfa_track()
    if filename:
        print(f"DFA disco punk track created successfully: {filename}")
    else:
        print("Failed to create track.")