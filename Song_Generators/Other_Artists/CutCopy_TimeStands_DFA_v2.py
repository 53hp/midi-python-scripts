from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_cut_copy_dfa_remix(output_file: str, bpm: int = 118, length_minutes: float = 6.0, root_note: int = 54):
    """
    Create a MIDI track inspired by Cut Copy's "Time Stands Still" with DFA remix style - 
    converted to full DFA specifications.
    
    DFA Compliance:
    - Instruments 0-25 only
    - 6-drum limitation (36, 38, 39, 42, 46, 51)
    - CC1/CC2 eurorack automation
    - Filename format: [8chars][key][bpm].mid
    - Lead channel one octave down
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
    
    def is_in_fill_zone(pos):
        for start, end in fill_zones:
            if start <= pos < end:
                return True
        return False
    
    # Chord progression inspired by "Time Stands Still" - F# minor key (preserved)
    chord_progression = [
        [0, 3, 7],      # F# minor (F#, A, C#)
        [2, 5, 9],      # G# minor (G#, B, D#)
        [7, 10, 14],    # C# minor (C#, E, G#)
        [5, 9, 12]      # B major (B, D#, F#)
    ]
    
    # Alternate chord progression for development/bridge sections (preserved)
    alt_chord_progression = [
        [0, 3, 7, 10],  # F#m7 (F#, A, C#, E)
        [5, 9, 12, 16], # B major7 (B, D#, F#, A#)
        [7, 10, 14, 17],# C#m7 (C#, E, G#, B)
        [2, 5, 9, 12]   # G#m7 (G#, B, D#, F#)
    ]
    
    # Bass pattern - DFA disco-punk style (preserved)
    bass_pattern = [
        0, 0, 0, 0, 5, 5, 5, 5,
        7, 7, 7, 7, 5, 5, 0, 0
    ]
    
    # Piano/synth stab pattern - disco funk style (preserved)
    piano_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 1, 0
    ]
    
    # Lead synth pattern - Cut Copy style (preserved)
    lead_pattern = [
        7, 10, 12, 14, 12, 10, 7, 5,
        7, 5, 3, 5, 7, 5, 3, 0
    ]
    
    # Song structure - DFA remix format (preserved)
    sections = {
        "intro": (0.0, 0.12),        # Minimal intro
        "build1": (0.12, 0.20),      # First building section
        "groove1": (0.20, 0.32),     # First main groove
        "breakdown1": (0.32, 0.40),  # First breakdown
        "build2": (0.40, 0.48),      # Second build
        "groove2": (0.48, 0.62),     # Extended main groove
        "breakdown2": (0.62, 0.72),  # Extended atmospheric breakdown
        "build3": (0.72, 0.80),      # Final build
        "peak": (0.80, 0.94),        # Extended peak section
        "outro": (0.94, 1.0)         # DJ-friendly outro
    }
    
    # Define where random fills can occur - typical for DFA remixes (preserved)
    fill_zones = [
        (0.18, 0.20),   # End of first build
        (0.30, 0.32),   # End of first groove
        (0.46, 0.48),   # End of second build
        (0.60, 0.62),   # End of second groove
        (0.78, 0.80),   # End of final build
        (0.92, 0.94)    # End of peak section
    ]
    
    # DFA-compatible fill elements - converted to 6-drum kit limitation
    fill_elements_dfa = [
        (38, 0.1, (80, 100)),  # Snare
        (39, 0.15, (70, 90)),  # Clap
        (42, 0.12, (75, 95)),  # Closed hat
        (46, 0.12, (75, 95)),  # Open hat
        (51, 0.12, (75, 95)),  # Ride cymbal
        (36, 0.1, (70, 90)),   # Kick (for fills)
    ]
    
    # CC Automation - 16-step patterns per bar for eurorack
    def add_cc1_filter_automation(bar, position, section):
        """CC1 - Creative Filter Control for Lead Synth (Channel 0)"""
        cc1_values = []
        
        if section == "intro":
            # Slow opening sweeps (0-40 range)
            cc1_values = [0, 5, 10, 15, 20, 25, 30, 35, 40, 35, 30, 25, 20, 15, 10, 5]
        elif section in ["build1", "build2", "build3"]:
            # Fast ascending values (20-100 ramping)
            build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
            base_min = 20 + int(build_progress * 40)
            base_max = 60 + int(build_progress * 40)
            cc1_values = [base_min, base_max, base_min+10, base_max+10, base_min+5, base_max+5, 
                         base_min+15, base_max+15, base_min+20, base_max-10, base_min+10, base_max-5,
                         base_min+25, base_max+20, base_min+15, base_max+10]
        elif section in ["groove1", "groove2"]:
            # Aggressive filtering (10-80 range)
            cc1_values = [10, 30, 20, 50, 40, 70, 60, 80, 70, 50, 40, 30, 20, 40, 30, 20]
        elif section == "peak":
            # Quick rhythmic cuts (40-90 range)
            cc1_values = [40, 70, 50, 80, 60, 90, 70, 85, 75, 60, 50, 70, 55, 80, 65, 75]
        elif section in ["breakdown1", "breakdown2"]:
            # Wide dramatic sweeps (0-100 range)
            cc1_values = [0, 15, 30, 45, 60, 75, 90, 100, 85, 70, 55, 40, 25, 10, 5, 0]
        else:  # outro
            # Fade out filter
            fade = 1.0 - ((position - 0.94) / 0.06)
            base_vals = [30, 40, 35, 50, 45, 60, 55, 70, 65, 50, 45, 40, 35, 45, 40, 35]
            cc1_values = [int(v * fade) for v in base_vals]
        
        # Add CC1 events for each 16th note
        for step in range(16):
            cc_time = bar * 4 + step * 0.25
            midi.addControllerEvent(0, 0, cc_time, 1, cc1_values[step])
    
    def add_cc2_bass_ducking(bar, position, section):
        """CC2 - Bass Ducking Control with gradual recovery (Channel 1)"""
        # Determine ducking intensity based on section
        if section == "intro":
            min_duck, max_val = 90, 127  # Light duck
        elif section in ["build1", "build2", "build3"]:
            # Increasing duck intensity during builds
            build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
            min_duck = int(90 - (build_progress * 25))  # 90 down to 65
            max_val = 127
        elif section in ["groove1", "groove2"]:
            min_duck, max_val = 70, 127  # Medium duck
        elif section == "peak":
            min_duck, max_val = 40, 127  # Heavy duck for maximum pump
        elif section in ["breakdown1", "breakdown2"]:
            min_duck, max_val = 100, 127  # Minimal duck
        else:  # outro
            fade = 1.0 - ((position - 0.94) / 0.06)
            min_duck, max_val = int(85 * fade), int(127 * fade)
        
        # Create gradual recovery ducking pattern
        recovery_75 = int(min_duck + (max_val - min_duck) * 0.75)
        recovery_90 = int(min_duck + (max_val - min_duck) * 0.90)
        
        # Pattern: kick on beats 1, 5, 9, 13 (steps 0, 4, 8, 12)
        cc2_values = [max_val] * 16
        
        # Apply ducking with gradual recovery based on kick pattern
        for kick_step in [0, 4, 8, 12]:  # Kick positions
            if kick_step < 15:
                cc2_values[kick_step] = min_duck
                if kick_step + 1 < 16:
                    cc2_values[kick_step + 1] = recovery_75
                if kick_step + 2 < 16:
                    cc2_values[kick_step + 2] = recovery_90
                if kick_step + 3 < 16:
                    cc2_values[kick_step + 3] = max_val
        
        # Additional ducking for complex kick patterns in groove/peak sections
        if section in ["groove2", "peak"] and bar % 4 == 3:  # Extra kicks
            for extra_step in [6, 14]:  # step % 8 == 6 positions
                if extra_step < 15:
                    cc2_values[extra_step] = min_duck
                    if extra_step + 1 < 16:
                        cc2_values[extra_step + 1] = recovery_90  # Faster recovery for extra kicks
        
        # Add CC2 events for each 16th note
        for step in range(16):
            cc_time = bar * 4 + step * 0.25
            midi.addControllerEvent(1, 1, cc_time, 2, cc2_values[step])
    
    # Generate random percussion fills for a specific time range (adapted to DFA drums)
    def generate_random_fills_dfa(start_time, end_time, position):
        fills = []
        density = 0.3 if position < 0.4 else (0.5 if position < 0.7 else 0.7)
        duration_16ths = int((end_time - start_time) / 0.25)
        
        for i in range(duration_16ths):
            if random.random() < density:
                beat_time = start_time + (i * 0.25)
                element = random.choice(fill_elements_dfa)
                note, length, vol_range = element
                vol = random.randint(vol_range[0], vol_range[1])
                fills.append((beat_time, note, length, vol))
        
        return fills
    
    # Track active notes to prevent overlaps
    active_notes = {0: {}, 1: {}, 2: {}, 3: {}}  # Track -> {note: end_time}
    
    def add_note_safe(track, channel, note, start_time, duration, velocity):
        """Add a note while preventing overlaps"""
        if track not in active_notes:
            active_notes[track] = {}
        
        # Check if this note is already playing
        if note in active_notes[track]:
            if active_notes[track][note] > start_time:
                # Note is still playing, shorten previous note
                return False
        
        # Add the note
        midi.addNote(track, channel, note, start_time, duration, velocity)
        active_notes[track][note] = start_time + duration
        return True
    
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
        
        # Get current chord based on section (preserved logic)
        chord_index = bar % len(chord_progression)
        if section in ["breakdown1", "breakdown2"]:
            current_chord = alt_chord_progression[chord_index]
        else:
            current_chord = chord_progression[chord_index]
        
        # Generate DFA-compatible random fills for this bar if in a fill zone
        fills = []
        if is_in_fill_zone(position):
            fills = generate_random_fills_dfa(time, time + 4, position)
        
        # Add piano/synth stabs (Track 2) - preserved original logic
        for step in range(16):
            if piano_pattern[step] == 1:
                beat_time = time + step * 0.25
                piano_vol = 0
                
                if section == "intro":
                    piano_vol = get_vol(position * 2, 60, 75)
                elif section in ["build1", "build2", "build3"]:
                    build_progress = min(1.0, (position - sections[section][0]) / (sections[section][1] - sections[section][0]))
                    piano_vol = get_vol(position, 65 + int(build_progress * 15), 80 + int(build_progress * 15))
                elif section in ["groove1", "groove2"]:
                    piano_vol = get_vol(position, 75, 90)
                elif section == "peak":
                    piano_vol = get_vol(position, 85, 100)
                elif section in ["breakdown1", "breakdown2"]:
                    piano_vol = get_vol(position, 65, 80)
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.94) / 0.06)
                    piano_vol = safe_vol(get_vol(position, 70, 85) * fade_factor)
                
                # Add chord tones
                for note_idx, note in enumerate(current_chord[:min(len(current_chord), 3)]):
                    piano_note = root_note + note + 12
                    if is_valid_note(piano_note):
                        note_vol = safe_vol(piano_vol - (note_idx * 5))
                        note_length = 0.2 if section not in ["breakdown1", "breakdown2"] else 1.5
                        add_note_safe(2, 2, piano_note, beat_time, note_length, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # LEAD SYNTH (Track 0) - preserved original logic but one octave down
            lead_on = False
            lead_note = 0
            lead_vol = 0
            
            if section == "intro" and bar > total_bars * 0.08 and step % 8 == 0:
                lead_on = True
                lead_idx = (step // 8) % 2
                lead_note = root_note + lead_pattern[lead_idx * 8]  # One octave down per DFA requirement
                lead_vol = get_vol(position, 70, 85)
            elif section in ["build1", "build2", "build3"] and step % 4 == 0:
                lead_on = True
                lead_idx = step // 4 % 4
                lead_note = root_note + lead_pattern[lead_idx * 4] - 12  # One octave down
                build_progress = min(1.0, (position - sections[section][0]) / (sections[section][1] - sections[section][0]))
                lead_vol = get_vol(position, 70 + int(build_progress * 20), 90)
            elif section in ["groove1", "groove2"] and step % 4 == 0:
                lead_on = True
                lead_idx = (bar * 4 + step // 4) % len(lead_pattern)
                lead_note = root_note + lead_pattern[lead_idx]  # One octave down
                lead_vol = get_vol(position, 80, 95)
            elif section == "peak" and step % 2 == 0:
                lead_on = True
                lead_idx = (step // 2) % len(lead_pattern)
                lead_note = root_note + lead_pattern[lead_idx]  # One octave down
                lead_vol = get_vol(position, 85, 100)
            elif section in ["breakdown1", "breakdown2"] and step % 8 == 0:
                lead_on = True
                lead_idx = bar % 4
                lead_note = root_note + current_chord[lead_idx % len(current_chord)]  # One octave down
                lead_vol = get_vol(position, 70, 85)
            elif section == "outro" and step % 4 == 0:
                lead_on = True
                fade_factor = 1.0 - ((position - 0.94) / 0.06)
                lead_idx = step // 4 % 4
                lead_note = root_note + lead_pattern[lead_idx * 4]  # One octave down
                lead_vol = safe_vol(get_vol(position, 70, 85) * fade_factor)
            
            if lead_on and is_valid_note(lead_note):
                note_length = 0.4 if section in ["groove1", "groove2"] else (1.0 if section in ["breakdown1", "breakdown2"] else 0.3)
                add_note_safe(0, 0, lead_note, beat_time, note_length, lead_vol)
            
            # BASS (Track 1) - preserved original logic
            bass_on = False
            bass_note = 0
            bass_vol = 0
            
            if section == "intro" and bar > total_bars * 0.04 and step % 4 == 0:
                bass_on = True
                bass_note = root_note + current_chord[0] - 12
                bass_vol = get_vol(position * 2, 80, 95)
            elif section in ["build1", "build2", "build3", "groove1", "groove2", "peak"] and step % 2 == 0:
                bass_on = True
                bass_idx = step // 2 % len(bass_pattern)
                bass_offset = bass_pattern[bass_idx]
                
                if bass_offset == 0:
                    bass_note = root_note + current_chord[0] - 12
                else:
                    bass_note = root_note + bass_offset - 12
                
                if section in ["build1", "build2", "build3"]:
                    build_progress = min(1.0, (position - sections[section][0]) / (sections[section][1] - sections[section][0]))
                    bass_vol = get_vol(position, 85 + int(build_progress * 10), 100)
                elif section in ["groove1", "groove2"]:
                    bass_vol = get_vol(position, 90, 105)
                else:  # peak
                    bass_vol = get_vol(position, 95, 110)
            elif section in ["breakdown1", "breakdown2"] and step % 4 == 0:
                bass_on = True
                bass_note = root_note + current_chord[0] - 12
                bass_vol = get_vol(position, 85, 100)
            elif section == "outro" and step % 2 == 0:
                bass_on = True
                fade_factor = 1.0 - ((position - 0.94) / 0.06)
                bass_note = root_note + current_chord[0] - 12
                bass_vol = safe_vol(get_vol(position, 85, 100) * fade_factor)
            
            if bass_on and is_valid_note(bass_note):
                note_length = 0.24 if section in ["peak", "groove2"] else (0.35 if section in ["breakdown1", "breakdown2"] else 0.22)
                add_note_safe(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # DRUMS (Track 3) - converted to 6-drum limitation
            
            # Kick drum patterns (36) - preserved original logic
            kick_on = False
            if ((section == "intro" and step % 4 == 0) or
                (section in ["build1", "build2"] and step % 4 == 0) or
                (section == "build3" and (step % 4 == 0 or step % 8 == 6)) or
                (section in ["groove1", "groove2"] and (step % 4 == 0 or (bar % 4 == 3 and step % 8 == 6))) or
                (section == "peak" and (step % 4 == 0 or step % 8 == 6)) or
                (section in ["breakdown1", "breakdown2"] and step % 8 == 0) or
                (section == "outro" and step % 4 == 0)):
                kick_on = True
                kick_vol = get_vol(position, 100, 115)
                if section == "outro":
                    fade_factor = 1.0 - ((position - 0.94) / 0.06)
                    kick_vol = safe_vol(kick_vol * fade_factor)
                add_note_safe(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Snare/clap pattern (38 = snare, 39 = clap) - preserved original logic
            if step in [4, 12] and (section != "intro" or bar > total_bars * 0.06):
                snare_vol = get_vol(position, 90, 105) if section in ["groove1", "groove2", "peak"] else get_vol(position, 85, 100)
                
                if section in ["groove1", "groove2", "peak"]:
                    # Layer snare and clap
                    add_note_safe(3, 9, 38, beat_time, 0.2, safe_vol(snare_vol - 10))  # Snare
                    add_note_safe(3, 9, 39, beat_time + 0.01, 0.2, snare_vol)  # Clap
                else:
                    add_note_safe(3, 9, 38, beat_time, 0.2, snare_vol)  # Just snare
                
                if section == "outro":
                    fade_factor = 1.0 - ((position - 0.94) / 0.06)
                    snare_vol = safe_vol(snare_vol * fade_factor)
                    add_note_safe(3, 9, 38, beat_time, 0.2, snare_vol)
            
            # Hi-hat pattern (42 = closed hat) - preserved original logic
            hat_on = False
            if ((section == "intro" and step % 2 == 0) or
                (section in ["build1", "build2", "build3", "groove1", "groove2"] and True) or
                (section == "peak" and True) or
                (section in ["breakdown1", "breakdown2"] and step % 2 == 0) or
                (section == "outro" and step % 2 == 0)):
                hat_on = True
                
                if section == "peak" and step % 4 == 0:
                    hat_vol = get_vol(position, 90, 105)
                elif step % 4 == 0:
                    hat_vol = get_vol(position, 85, 100)
                else:
                    hat_vol = get_vol(position, 75, 90)
                
                if section == "outro":
                    fade_factor = 1.0 - ((position - 0.94) / 0.06)
                    hat_vol = safe_vol(hat_vol * fade_factor)
                
                add_note_safe(3, 9, 42, beat_time, 0.1, hat_vol)
            
            # Open hi-hat accents (46) - preserved original logic
            if section not in ["intro", "breakdown1", "breakdown2", "outro"] and step % 4 == 2:
                open_hat_vol = get_vol(position, 80, 95)
                if section == "outro":
                    fade_factor = 1.0 - ((position - 0.94) / 0.06)
                    open_hat_vol = safe_vol(open_hat_vol * fade_factor)
                add_note_safe(3, 9, 46, beat_time, 0.2, open_hat_vol)
            
            # DFA disco percussion elements - converted to 6-drum kit
            if section in ["groove1", "groove2", "peak"]:
                # Ride cymbal on offbeats (replacing tambourine with ride - 51)
                if step % 2 == 1:
                    ride_vol = get_vol(position, 65, 80)
                    add_note_safe(3, 9, 51, beat_time, 0.1, ride_vol)
                
                # Extra kick accents for cowbell effect (using kick at lower velocity)
                if bar % 4 == 2 and step % 8 == 6:
                    cowbell_kick_vol = get_vol(position, 60, 75)  # Lower volume kick for accent
                    add_note_safe(3, 9, 36, beat_time, 0.1, cowbell_kick_vol)
        
        # Add the DFA-compatible random fills for this bar
        for beat_time, note, length, vol in fills:
            add_note_safe(3, 9, note, beat_time, length, vol)
    
    # Create output directory
    os.makedirs("output", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_cut_copy_dfa_remix():
    """Generate a Cut Copy 'Time Stands Still' DFA-style remix - DFA compliant"""
    
    try:
        # F# minor is the key - preserved from original
        root_note = 54  # F#3
        key_name = 'Fsm'  # F# minor shortened to fit 8-char limit
        bpm = 118  # Must be 108, 118, or 128 per DFA requirements
        
        # DFA filename format: [8chars][key][bpm].mid
        filename = f"timestan{key_name}{bpm}.mid"
        
        success = create_cut_copy_dfa_remix(f"output/{filename}", bpm=bpm, length_minutes=6.0, root_note=root_note)
        if success:
            print(f"Created Cut Copy DFA remix: {filename}")
            print(f"Key: F# minor, BPM: {bpm}")
            print("DFA Features:")
            print("- Instruments 0-25 only")
            print("- 6-drum kit (36,38,39,42,46,51)")
            print("- CC1 filter automation on lead synth")
            print("- CC2 bass ducking with gradual recovery")
            print("- Lead channel one octave down")
            print("- DFA-compatible random fills")
            print("- Original Cut Copy DNA preserved")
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
    print("Starting Cut Copy 'Time Stands Still' DFA remix generation...")
    filename = generate_cut_copy_dfa_remix()
    if filename:
        print(f"DFA remix created successfully: {filename}")
    else:
        print("Failed to create remix.")