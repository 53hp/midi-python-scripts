from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_90s_techno_dfa_style(output_file: str, bpm: int = 128, length_minutes: float = 4.0, root_note: int = 48):
    """
    Create a MIDI file inspired by classic 90s techno - converted to full DFA specifications.
    
    DFA Compliance:
    - Instruments 0-25 only
    - 6-drum limitation (36, 38, 39, 42, 46, 51)
    - CC1/CC2 eurorack automation
    - Filename format: [8chars][key][bpm].mid
    - Lead channel one octave down
    - Either bass OR drums must start from beginning
    
    Root note 48 = C3 (Common key for techno tracks)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments (0-25 range only as per DFA requirements)
    midi.addProgramChange(0, 0, 0, 21)    # Track 0: Lead Synth (Channel 0 = Device ch 1)
    midi.addProgramChange(1, 1, 0, 3)     # Track 1: Acid Bass (Channel 1 = Device ch 2)
    midi.addProgramChange(2, 2, 0, 18)    # Track 2: Stabs/Pads (Channel 2 = Device ch 3)
    # Track 3: Drums (Channel 9 = Device ch 10)
    
    # Calculate total bars for track length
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
        if track not in active_notes:
            active_notes[track] = {}
        
        if note in active_notes[track]:
            if active_notes[track][note] > start_time:
                return False
        
        midi.addNote(track, channel, note, start_time, duration, velocity)
        active_notes[track][note] = start_time + duration
        return True
    
    # Minimalist chord progression - classic techno (preserved)
    chord_progression = [
        [0, 3, 7],      # Cm
        [0, 3, 7],      # Cm again
        [-2, 2, 5],     # Bb
        [-2, 2, 5]      # Bb again
    ]
    
    # Acid bassline pattern - classic 303-style sequence (preserved)
    acid_pattern = [
        0, 0, 0, 0, 0, 0, 0, 3,
        5, 3, 0, 0, -2, 0, 3, 5
    ]
    
    # Alternative acid pattern for variation (preserved)
    acid_pattern2 = [
        0, 0, 0, 0, 0, 0, 7, 5,
        3, 0, -2, -4, -2, 0, 3, 7
    ]
    
    # Techno synth riff pattern (preserved)
    synth_pattern = [
        0, -999, 3, -999, 7, -999, 3, -999,
        0, -999, -4, -999, -2, -999, 0, -999
    ]
    
    # Pad/stab pattern (preserved)
    stab_pattern = [
        1, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 1, 0, 0, 0
    ]
    
    # Hi-hat pattern with classic techno feel (preserved)
    hihat_pattern = [
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7,
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7
    ]
    
    # Track structure - adapted to DFA style but preserving techno flow
    sections = {
        "intro": (0.0, 0.15),       # Drums from beginning per DFA requirement
        "main1": (0.15, 0.35),      # First main section
        "breakdown": (0.35, 0.45),  # Brief breakdown
        "buildup": (0.45, 0.55),    # Filter buildup
        "main2": (0.55, 0.80),      # Main section with full intensity
        "outro": (0.80, 1.0)        # Gradual reduction of elements
    }
    
    # CC Automation - 16-step patterns per bar for eurorack
    def add_cc1_filter_automation(bar, position, section):
        """CC1 - Creative Filter Control for Lead Synth (Channel 0)"""
        cc1_values = []
        
        if section == "intro":
            # Slow opening sweeps (0-40 range)
            cc1_values = [0, 5, 10, 15, 20, 25, 30, 35, 40, 35, 30, 25, 20, 15, 10, 5]
        elif section == "main1":
            # Subtle rhythmic cuts (20-60 range)
            cc1_values = [20, 35, 25, 45, 30, 50, 35, 55, 40, 45, 35, 40, 30, 45, 35, 30]
        elif section == "main2":
            # Aggressive filtering (10-80 range)
            cc1_values = [10, 40, 20, 60, 30, 70, 40, 80, 50, 60, 40, 50, 30, 60, 40, 30]
        elif section == "breakdown":
            # Wide dramatic sweeps (0-100 range)
            cc1_values = [0, 20, 40, 60, 80, 100, 90, 70, 50, 30, 10, 5, 15, 25, 35, 20]
        elif section == "buildup":
            # Fast ascending values (20-100 ramping)
            build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
            base = 20 + int(build_progress * 60)
            cc1_values = [base + i * 5 for i in range(16)]
            cc1_values = [min(100, v) for v in cc1_values]
        else:  # outro
            # Fade out filter
            fade = 1.0 - ((position - 0.80) / 0.20)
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
            min_duck, max_val = 85, 127  # Light duck
        elif section == "main1":
            min_duck, max_val = 70, 127  # Medium duck
        elif section == "main2":
            min_duck, max_val = 45, 127  # Heavy duck for techno pump
        elif section == "buildup":
            # Increasing intensity
            build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
            min_duck = int(85 - (build_progress * 40))  # 85 down to 45
            max_val = 127
        elif section == "breakdown":
            min_duck, max_val = 100, 127  # Minimal duck
        else:  # outro
            fade = 1.0 - ((position - 0.80) / 0.20)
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
        chord_index = bar % 4
        current_chord = chord_progression[chord_index]
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS - Classic 90s techno beat (converted to 6-drum limitation)
            
            # Relentless kick drum - defining element of 90s techno (36)
            if step % 4 == 0:  # On every quarter note
                kick_vol = 100
                
                if section in ["intro"]:
                    # DFA requirement: drums start from beginning
                    kick_vol = get_vol(position, 90, 110)
                elif section in ["breakdown"]:
                    if bar % 2 == 1:  # Every other bar in breakdown
                        continue
                    kick_vol = get_vol(position, 80, 100)
                else:  # Full kick in main sections
                    kick_vol = get_vol(position, 100, 120)
                
                add_note_safe(3, 9, 36, beat_time, 0.2, safe_vol(kick_vol))
            
            # Hi-hats with techno pattern (42 = closed hat)
            if section != "intro" or position > 0.05:
                hat_vol = int(hihat_pattern[step] * get_vol(position, 60, 90))
                
                # Skip some hats in breakdown
                if section == "breakdown" and step % 2 == 1:
                    continue
                
                add_note_safe(3, 9, 42, beat_time, 0.1, safe_vol(hat_vol))
                
                # Open hi-hats on off beats in main sections (46)
                if step % 4 == 2 and section in ["main1", "main2"]:
                    open_hat_vol = get_vol(position, 70, 85)
                    add_note_safe(3, 9, 46, beat_time, 0.2, safe_vol(open_hat_vol))
            
            # Snare/clap - typically on 2 and 4 (39 = clap)
            if step in [4, 12]:
                if section == "intro" and position < 0.1:
                    continue
                elif section == "breakdown" and bar % 2 == 0:
                    continue
                else:
                    snare_vol = get_vol(position, 85, 100)
                    add_note_safe(3, 9, 39, beat_time, 0.1, safe_vol(snare_vol))
            
            # ACID BASSLINE - Iconic 90s techno element (preserved logic)
            
            # Choose pattern based on section
            current_acid_pattern = acid_pattern2 if section in ["main2"] else acid_pattern
            
            if section == "intro":
                # Gradual introduction of bassline
                if position > 0.1 and step % 4 == 0:
                    bass_vol = get_vol(position, 70, 85)
                    bass_note = root_note + current_acid_pattern[step // 4 * 4]
                    if is_valid_note(bass_note):
                        add_note_safe(1, 1, bass_note, beat_time, 0.2, bass_vol)
            elif section == "breakdown":
                # Minimal bass in breakdown - just accents
                if step == 0 or step == 8:
                    bass_vol = get_vol(position, 75, 90)
                    bass_note = root_note + current_acid_pattern[step]
                    if is_valid_note(bass_note):
                        add_note_safe(1, 1, bass_note, beat_time, 0.5, bass_vol)
            elif section == "buildup":
                # Gradually intensifying filter sweep effect
                section_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                if step % 2 == 0:  # Every 8th note
                    bass_vol = get_vol(section_progress, 80, 100)
                    bass_note = root_note + current_acid_pattern[step // 2 % 8]
                    if is_valid_note(bass_note):
                        add_note_safe(1, 1, bass_note, beat_time, 0.15, bass_vol)
            else:  # Main sections
                if step % 2 == 0:  # 8th note pattern
                    bass_vol = get_vol(position, 90, 110)
                    bass_note = root_note + current_acid_pattern[step]
                    if is_valid_note(bass_note):
                        note_length = 0.15  # Short, punchy acid notes
                        add_note_safe(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # SYNTH STABS - Atmospheric element (preserved logic)
            if stab_pattern[step] == 1:
                if section in ["main1", "main2", "outro"]:
                    stab_vol = get_vol(position, 70, 90)
                    
                    # Add synth stab chord
                    for note_idx, note in enumerate(current_chord):
                        stab_note = root_note + note + 12  # Up an octave
                        if is_valid_note(stab_note):
                            note_vol = get_vol(position, stab_vol - (note_idx * 10), stab_vol)
                            add_note_safe(2, 2, stab_note, beat_time, 0.3, note_vol)
            
            # LEAD SYNTH - Minimal techno riff (one octave down per DFA requirement)
            if section in ["main1", "main2"]:
                if synth_pattern[step] != -999:
                    # Different handling per section
                    if section == "main1":
                        # Sparser in first section
                        if step % 4 == 0 or step % 8 == 6:
                            synth_vol = get_vol(position, 75, 90)
                            synth_note = root_note + synth_pattern[step] + 12  # One octave down from original (was +24)
                            if is_valid_note(synth_note):
                                add_note_safe(0, 0, synth_note, beat_time, 0.2, synth_vol)
                    else:  # main2 - more intense
                        synth_vol = get_vol(position, 85, 105)
                        synth_note = root_note + synth_pattern[step] + 12  # One octave down from original
                        if is_valid_note(synth_note):
                            add_note_safe(0, 0, synth_note, beat_time, 0.2, synth_vol)
            elif section == "buildup":
                # Rising filter effect
                section_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                if step % 2 == 0:  # Every 8th note
                    synth_vol = get_vol(section_progress, 75, 95)
                    
                    # Create rising effect
                    offset = int(section_progress * 12)
                    synth_note = root_note + current_chord[0] + 12 + offset  # One octave down from original
                    
                    if is_valid_note(synth_note):
                        add_note_safe(0, 0, synth_note, beat_time, 0.1, synth_vol)
            
            # Outro elements - gradually removing elements (preserved logic)
            if section == "outro":
                outro_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                fade_factor = 1.0 - outro_progress
                
                # Keep minimal elements for DJ mixing
                if step % 4 == 0:  # Quarter notes
                    # Fading acid bass
                    if fade_factor > 0.3:  # Remove bass after 70% of outro
                        bass_vol = int(90 * fade_factor)
                        bass_note = root_note + acid_pattern[step]
                        if is_valid_note(bass_note):
                            add_note_safe(1, 1, bass_note, beat_time, 0.2, bass_vol)
                    
                    # Occasional stabs
                    if step == 0 and bar % 2 == 0 and fade_factor > 0.5:
                        stab_vol = int(80 * fade_factor)
                        for note in current_chord:
                            stab_note = root_note + note + 12
                            if is_valid_note(stab_note):
                                add_note_safe(2, 2, stab_note, beat_time, 0.3, stab_vol)
    
    # Create output directory
    os.makedirs("output", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_90s_techno_dfa_track():
    """Generate a 90s techno track converted to DFA specifications"""
    
    try:
        # C minor - preserved from original
        root_note = 48  # C3
        key_name = 'Cm'
        bpm = 128  # Must be 108, 118, or 128 per DFA requirements
        
        # DFA filename format: [8chars][key][bpm].mid  
        filename = f"techno9s{key_name}{bpm}.mid"
        
        success = create_90s_techno_dfa_style(f"output/{filename}", bpm=bpm, length_minutes=4.0, root_note=root_note)
        if success:
            print(f"Created 90s techno DFA track: {filename}")
            print(f"Key: C minor, BPM: {bpm}")
            print("DFA Features:")
            print("- Instruments 0-25 only")
            print("- 6-drum kit (36,38,39,42,46,51)")
            print("- CC1 filter automation on lead synth")
            print("- CC2 bass ducking with gradual recovery")
            print("- Lead channel one octave down")
            print("- Drums start from beginning")
            print("- Classic 90s techno DNA preserved")
            print("- Acid bassline patterns intact")
            print("- Minimalist chord progression maintained")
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
    print("Starting 90s techno DFA track generation...")
    filename = generate_90s_techno_dfa_track()
    if filename:
        print(f"DFA techno track created successfully: {filename}")
    else:
        print("Failed to create track.")