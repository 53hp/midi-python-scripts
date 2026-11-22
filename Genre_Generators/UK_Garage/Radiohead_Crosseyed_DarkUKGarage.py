from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_dark_uk_garage_dfa_style(output_file: str, bpm: int = 128, length_minutes: float = 8.0, root_note: int = 48):
    """
    Create a dark UK garage track inspired by "Crosseyed and Painless" polyrhythmic elements
    - converted to full DFA specifications.
    
    DFA Compliance:
    - Instruments 0-25 only
    - 6-drum limitation (36, 38, 39, 42, 46, 51)
    - CC1/CC2 eurorack automation
    - Filename format: [8chars][key][bpm].mid
    - Lead channel one octave down
    - Either bass OR drums must start from beginning
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments (0-25 range only as per DFA requirements)
    midi.addProgramChange(0, 0, 0, 19)    # Track 0: Dark Synth (Channel 0 = Device ch 1)
    midi.addProgramChange(1, 1, 0, 3)     # Track 1: Dark Reese Bass (Channel 1 = Device ch 2)
    midi.addProgramChange(2, 2, 0, 20)    # Track 2: Dark Pads (Channel 2 = Device ch 3)
    # Track 3: Drums (Channel 9 = Device ch 10)
    
    # Calculate total bars
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # Helper functions for DFA compliance
    def safe_vol(vol):
        return max(0, min(127, int(vol)))
    
    def is_valid_note(note):
        return 0 <= note <= 127
    
    def get_vol(pos, start=0, end=127):
        return safe_vol(start + (pos * (end - start)))
    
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
    
    # Dark interlocking synth pattern - adapted from original with minor tonality
    dark_synth_pattern = [
        0, 3, 7, 3, 2, 5, 7, 5,
        0, 3, 7, 3, 2, 5, 7, 2
    ]
    
    # Dark UK garage bass pattern - more aggressive and syncopated
    dark_bass_pattern = [
        0, -999, 0, 0, -5, -999, -5, 0,
        -2, -999, -2, -2, -7, -999, -7, -2
    ]
    
    # Second dark synth pattern for layering - minor intervals
    dark_synth_pattern2 = [
        7, 3, 0, 3, 5, 2, -1, 2,
        7, 3, 0, 3, 5, 2, -1, 2
    ]
    
    # Dark UK garage hi-hat pattern - complex syncopation
    dark_garage_hats = [
        1.0, 0.0, 0.8, 0.0, 1.0, 0.6, 0.0, 0.4,
        1.0, 0.0, 0.7, 0.5, 1.0, 0.0, 0.8, 0.0
    ]
    
    # Dark chord progression
    dark_chords = [
        [0, 3, 7, 10],    # Cm7
        [-2, 1, 5, 8],    # Bbmaj7
        [-5, -2, 2, 5],   # Gm7
        [-7, -4, 0, 3]    # Fm7
    ]
    
    # Song structure - dark garage format
    sections = {
        "intro": (0.0, 0.15),
        "tension1": (0.15, 0.25),
        "drop1": (0.25, 0.45),
        "breakdown": (0.45, 0.55),
        "tension2": (0.55, 0.65),
        "drop2": (0.65, 0.85),
        "outro": (0.85, 1.0)
    }
    
    def get_section(pos):
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "outro"
    
    # CC Automation - 16-step patterns per bar for eurorack
    def add_cc1_filter_automation(bar, position, section):
        """CC1 - Creative Filter Control for Dark Synth (Channel 0)"""
        cc1_values = []
        
        if section == "intro":
            # Dark opening sweeps (0-30 range) - darker than normal
            cc1_values = [0, 3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 27, 24, 21, 18, 15]
        elif section in ["tension1", "tension2"]:
            # Building dark tension (10-60 range)
            build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
            base = 10 + int(build_progress * 40)
            cc1_values = [base + (i % 4) * 8 for i in range(16)]
            cc1_values = [min(60, max(10, v)) for v in cc1_values]
        elif section in ["drop1", "drop2"]:
            # Dark aggressive filtering (20-70 range) - more controlled than bright garage
            cc1_values = [20, 45, 30, 55, 35, 60, 40, 70, 50, 55, 35, 45, 30, 55, 40, 35]
        elif section == "breakdown":
            # Dark atmospheric sweeps (5-80 range)
            cc1_values = [5, 15, 25, 35, 45, 55, 65, 75, 80, 70, 60, 50, 40, 30, 20, 10]
        else:  # outro
            # Dark fade out
            fade = 1.0 - ((position - 0.85) / 0.15)
            base_vals = [30, 40, 35, 50, 45, 55, 50, 60, 55, 45, 40, 45, 35, 50, 40, 35]
            cc1_values = [int(v * fade * 0.7) for v in base_vals]  # Darker fade
        
        # Add CC1 events for each 16th note
        for step in range(16):
            cc_time = bar * 4 + step * 0.25
            midi.addControllerEvent(0, 0, cc_time, 1, cc1_values[step])
    
    def add_cc2_bass_ducking(bar, position, section):
        """CC2 - Bass Ducking Control with gradual recovery (Channel 1)"""
        # Dark UK garage ducking - heavier and more aggressive
        if section == "intro":
            min_duck, max_val = 85, 127  # Light duck
        elif section in ["tension1", "tension2"]:
            min_duck, max_val = 50, 127  # Heavy tension duck
        elif section in ["drop1", "drop2"]:
            min_duck, max_val = 25, 127  # Very heavy dark garage pump
        elif section == "breakdown":
            min_duck, max_val = 90, 127  # Minimal duck for atmosphere
        else:  # outro
            fade = 1.0 - ((position - 0.85) / 0.15)
            min_duck, max_val = int(75 * fade), int(127 * fade)
        
        # Create gradual recovery ducking pattern
        recovery_75 = int(min_duck + (max_val - min_duck) * 0.75)
        recovery_90 = int(min_duck + (max_val - min_duck) * 0.90)
        
        # Dark garage kick pattern ducking - polyrhythmic influence
        cc2_values = [max_val] * 16
        
        # Apply ducking for complex kick pattern
        kick_positions = [0, 3, 6, 8, 12, 15]  # Polyrhythmic garage kicks
        for kick_step in kick_positions:
            if kick_step < 15:
                cc2_values[kick_step] = min_duck
                if kick_step + 1 < 16:
                    cc2_values[kick_step + 1] = recovery_75
        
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
        
        # Log progress
        if bar % 20 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS - Dark UK garage with polyrhythmic influence, 6-drum limitation
            
            # Complex dark garage kick pattern with polyrhythmic feel (36)
            kick_on = False
            if section == "intro":
                # Simple pattern to start
                if step % 4 == 0:
                    kick_on = True
            elif section in ["tension1", "tension2"]:
                # Building polyrhythmic complexity
                if step % 4 == 0 or step % 3 == 0:
                    kick_on = True
            elif section in ["drop1", "drop2"]:
                # Full dark garage polyrhythmic pattern
                if step in [0, 3, 6, 8, 12, 15] or (step == 10 and bar % 4 == 3):
                    kick_on = True
            elif section == "breakdown":
                # Sparse atmospheric kicks
                if step % 8 == 0 or (step == 6 and bar % 2 == 1):
                    kick_on = True
            else:  # outro
                if step % 4 == 0:
                    kick_on = True
            
            if kick_on:
                kick_vol = get_vol(position, 110, 125)
                add_note_safe(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Dark garage hi-hats - complex shifting pattern (42 = closed hat)
            if dark_garage_hats[step] > 0:
                hat_vol = int(dark_garage_hats[step] * get_vol(position, 75, 95))
                add_note_safe(3, 9, 42, beat_time, 0.1, hat_vol)
            
            # Open hi-hats for dark garage texture (46)
            if section in ["drop1", "drop2"] and step % 3 == 0 and position > 0.2:
                open_hat_vol = get_vol(position, 80, 95)
                add_note_safe(3, 9, 46, beat_time, 0.15, open_hat_vol)
            
            # Syncopated dark snare pattern (38)
            if step in [4, 12] or (step in [7, 15] and random.random() > 0.5):
                snare_vol = get_vol(position, 95, 110)
                add_note_safe(3, 9, 38, beat_time, 0.2, snare_vol)
                
                # Add clap layer in drops for extra darkness (39)
                if section in ["drop1", "drop2"]:
                    add_note_safe(3, 9, 39, beat_time + 0.01, 0.15, snare_vol - 25)
            
            # Dark percussion accents (51 = ride)
            if section in ["drop1", "drop2"] and step % 5 == 2:
                if random.random() > 0.6:
                    add_note_safe(3, 9, 51, beat_time, 0.1, 80)
            
            # DARK BASS - starts from beginning per DFA requirement
            if dark_bass_pattern[step] != -999:
                bass_vol = get_vol(position, 100, 120)
                bass_note = root_note + dark_bass_pattern[step] - 12
                
                # Different bass behavior per section
                if section == "intro":
                    bass_vol = get_vol(position, 85, 105)
                elif section == "breakdown":
                    bass_vol = get_vol(position, 75, 95)
                elif section in ["drop1", "drop2"]:
                    bass_vol = get_vol(position, 115, 125)
                elif section in ["tension1", "tension2"]:
                    bass_vol = get_vol(position, 95, 115)
                
                if is_valid_note(bass_note):
                    note_length = 0.15 if step % 2 == 0 else 0.1  # Dark garage articulation
                    add_note_safe(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # MAIN DARK SYNTH PATTERN (one octave down per DFA requirement)
            if position > 0.1:
                synth_vol = get_vol(position, 70, 100)
                synth_note = root_note + dark_synth_pattern[step] - 12  # One octave down
                if is_valid_note(synth_note):
                    add_note_safe(0, 0, synth_note, beat_time, 0.2, synth_vol)
                
                # Layer second dark synth pattern for complexity
                if position > 0.3:
                    layer_note = root_note + dark_synth_pattern2[step]  # Original octave for texture
                    if is_valid_note(layer_note):
                        add_note_safe(0, 0, layer_note, beat_time, 0.15, synth_vol - 25)
            
            # DARK ANGULAR PAD STABS
            if position > 0.4 and bar % 2 == 0 and step == 0:
                chord_index = (bar // 2) % len(dark_chords)
                current_chord = dark_chords[chord_index]
                
                stab_vol = get_vol(position, 70, 90)
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note + 12
                    if is_valid_note(pad_note):
                        note_vol = safe_vol(stab_vol - (note_idx * 8))
                        add_note_safe(2, 2, pad_note, beat_time, 1.0, note_vol)
            
            # ATMOSPHERIC BREAKDOWN ELEMENTS
            if section == "breakdown":
                # Dark ambient textures
                if step % 8 == 0:
                    ambient_vol = get_vol(position, 60, 80)
                    ambient_note = root_note + dark_synth_pattern[step] + 12  # High ambient
                    if is_valid_note(ambient_note):
                        add_note_safe(0, 0, ambient_note, beat_time, 2.0, ambient_vol)
                
                # Sparse dark chord stabs
                if step % 16 == 8:
                    chord_index = bar % len(dark_chords)
                    current_chord = dark_chords[chord_index]
                    
                    for note in current_chord[:2]:  # Just first 2 notes for sparseness
                        stab_note = root_note + note + 24  # High and ethereal
                        if is_valid_note(stab_note):
                            add_note_safe(2, 2, stab_note, beat_time, 1.5, 65)
    
    # Create output directory
    os.makedirs("output", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_dark_uk_garage_dfa_track():
    """Generate a dark UK garage track converted to DFA specifications"""
    
    try:
        # C minor - perfect for dark garage
        root_note = 48  # C3
        key_name = 'Cm'
        bpm = 128  # Must be 108, 118, or 128 per DFA requirements
        
        # DFA filename format: [8chars][key][bpm].mid
        filename = f"darkukgr{key_name}{bpm}.mid"
        
        success = create_dark_uk_garage_dfa_style(f"output/{filename}", bpm=bpm, length_minutes=8.0, root_note=root_note)
        if success:
            print(f"Created dark UK garage DFA track: {filename}")
            print(f"Key: C minor, BPM: {bpm}")
            print("DFA Features:")
            print("- Instruments 0-25 only")
            print("- 6-drum kit (36,38,39,42,46,51)")
            print("- CC1 filter automation on dark synth")
            print("- CC2 bass ducking with gradual recovery")
            print("- Lead channel one octave down")
            print("- Drums start from beginning")
            print("Dark UK Garage Features:")
            print("- Polyrhythmic kick patterns (Crosseyed influence)")
            print("- Complex dark hi-hat programming")
            print("- Minor tonality and dark chord progressions")
            print("- Interlocking synth patterns")
            print("- Dark atmospheric breakdown section")
            print("- 8-minute extended dark journey")
            print("- Aggressive bass ducking for dark pump")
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
    print("Starting dark UK garage DFA track generation...")
    filename = generate_dark_uk_garage_dfa_track()
    if filename:
        print(f"DFA dark UK garage track created successfully: {filename}")
    else:
        print("Failed to create track.")