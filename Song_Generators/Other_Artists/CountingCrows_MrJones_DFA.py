from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_90s_house_dfa_remix(output_file, bpm=128, length_minutes=4.5, root_note=55):
    """
    Create a 90s house remix using a chord progression inspired by "Mr. Jones"
    but with unique arpeggios, chord stabs, and bass movement - converted to DFA specifications.
    
    DFA Compliance:
    - Instruments 0-25 only
    - 6-drum limitation (36, 38, 39, 42, 46, 51)
    - CC1/CC2 eurorack automation
    - Filename format: [8chars][key][bpm].mid
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments (0-25 range only as per DFA requirements)
    midi.addProgramChange(0, 0, 0, 18)    # Track 0: Lead Synth (Channel 0 = Device ch 1)
    midi.addProgramChange(1, 1, 0, 3)     # Track 1: Bass (Channel 1 = Device ch 2) 
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Piano/Stabs (Channel 2 = Device ch 3)
    # Track 3: Drums (Channel 9 = Device ch 10)
    
    # Calculate total bars
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # Helper functions for DFA compliance
    def safe_vol(vol):
        return max(0, min(127, int(vol)))
    
    def is_valid_note(note):
        return 0 <= note <= 127
    
    def get_section(position):
        """Determine which section the current position is in"""
        for section, (start, end) in sections.items():
            if start <= position < end:
                return section
        return "outro"
    
    # Chord progression inspired by "Mr. Jones" (in G major) - preserved from original
    chord_progression = [
        [0, 4, 7],        # G major (G, B, D)
        [-1, 2, 7],       # F# minor (F#, A, C#)
        [-3, 0, 4],       # E minor (E, G, B)
        [-5, -1, 2]       # D major (D, F#, A)
    ]
    
    # Extended chords for more color - preserved from original
    extended_chord_progression = [
        [0, 4, 7, 11],      # Gmaj7 (G, B, D, F#)
        [-1, 2, 7, 11],     # F#m7 (F#, A, C#, E)
        [-3, 0, 4, 9],      # Em7 (E, G, B, D)
        [-5, -1, 2, 7]      # D7 (D, F#, A, C)
    ]
    
    # Original arpeggio patterns preserved
    arp_pattern_1 = [
        0, 7, 4, 7, 11, 7, 4, 7,
        0, 7, 4, 7, 11, 7, 4, 0
    ]
    
    arp_pattern_2 = [
        4, 0, 7, 0, 11, 7, 12, 7,
        4, 0, 7, 0, 11, 7, 4, -1
    ]
    
    # Original bass patterns preserved
    bass_pattern = [
        0, -999, 0, -999, 0, -999, 0, -999,
        0, -999, 0, -999, 0, -999, -5, -7
    ]
    
    alt_bass_pattern = [
        0, 0, 4, 7, 4, 0, -5, -7,
        0, 0, 4, 7, 4, 0, -5, -7
    ]
    
    # Original stab pattern preserved
    stab_pattern = [
        1, 0, 0, 0, 1, 0, 1, 0,
        0, 0, 1, 0, 0, 1, 0, 1
    ]
    
    # Song structure - adapted to DFA style but preserving original flow
    sections = {
        "intro": (0.0, 0.15),
        "verse1": (0.15, 0.30),
        "chorus1": (0.30, 0.45),
        "verse2": (0.45, 0.60),
        "chorus2": (0.60, 0.75),
        "breakdown": (0.75, 0.85),
        "chorus3": (0.85, 0.95),
        "outro": (0.95, 1.0)
    }
    
    # CC Automation - 16-step patterns per bar for eurorack
    def add_cc1_filter_automation(bar, position, section):
        """CC1 - Creative Filter Control for Lead Synth (Channel 0)"""
        # 16-step automation per bar
        cc1_values = []
        
        if section == "intro":
            # Slow opening sweeps (0-40 range)
            cc1_values = [0, 5, 10, 15, 20, 25, 30, 35, 40, 35, 30, 25, 20, 15, 10, 5]
        elif section in ["verse1", "verse2"]:
            # Subtle rhythmic cuts (20-60 range)
            cc1_values = [20, 30, 25, 40, 35, 50, 45, 60, 55, 40, 35, 30, 25, 35, 30, 25]
        elif section in ["chorus1", "chorus2", "chorus3"]:
            # Aggressive filtering (10-80 range)
            cc1_values = [10, 30, 20, 50, 40, 70, 60, 80, 70, 50, 40, 30, 20, 40, 30, 20]
        elif section == "breakdown":
            # Wide dramatic sweeps (0-100 range)
            cc1_values = [0, 15, 30, 45, 60, 75, 90, 100, 85, 70, 55, 40, 25, 10, 5, 0]
        else:  # outro
            # Fade out filter
            fade = 1.0 - ((position - 0.95) / 0.05)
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
            # Light duck (85-127 range)
            min_duck, max_val = 85, 127
        elif section in ["verse1", "verse2"]:
            # Medium duck (65-127 range)
            min_duck, max_val = 65, 127
        elif section in ["chorus1", "chorus2", "chorus3"]:
            # Heavy duck (45-127 range)
            min_duck, max_val = 45, 127
        elif section == "breakdown":
            # Minimal duck (100-127 range)
            min_duck, max_val = 100, 127
        else:  # outro
            # Fading duck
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
        if bar % 10 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Get current chord
        chord_index = bar % len(chord_progression)
        current_chord = chord_progression[chord_index]
        current_extended_chord = extended_chord_progression[chord_index]
        
        # CHORD STABS - Track 2 (preserved original logic)
        for step in range(16):
            if stab_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                stab_vol = 80
                
                if section == "intro":
                    if bar < 4:
                        continue
                    stab_vol = min(70, int(position * 400))
                elif section in ["verse1", "verse2"]:
                    stab_vol = 75
                elif section in ["chorus1", "chorus2", "chorus3"]:
                    stab_vol = 85
                elif section == "breakdown":
                    if step != 0:
                        continue
                    stab_vol = 70
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    stab_vol = int(75 * fade_factor)
                    if fade_factor < 0.5 and step != 0:
                        continue
                
                # Add chord notes
                for note_idx, note in enumerate(current_chord):
                    octave_shift = 0 if note_idx == 0 else 12
                    stab_note = root_note + note + octave_shift
                    if is_valid_note(stab_note):
                        note_vol = safe_vol(stab_vol - (note_idx * 5))
                        midi.addNote(2, 2, stab_note, beat_time, 0.15, note_vol)
        
        # ARP SYNTH - Track 0 (preserved original logic but one octave down as per DFA)
        for step in range(16):
            beat_time = time + step * 0.25
            
            if section == "intro":
                if bar < 4:
                    continue
                
                if step % 4 == 0:
                    arp_vol = min(65, int(position * 300))
                    arp_idx = step // 4
                    pattern = arp_pattern_1
                    
                    arp_note = root_note + pattern[arp_idx]  # One octave down per DFA requirement
                    if is_valid_note(arp_note):
                        midi.addNote(0, 0, arp_note, beat_time, 0.25, arp_vol)
            
            elif section in ["verse1", "verse2"]:
                if step % 2 == 0:
                    arp_vol = 70
                    arp_idx = step // 2 % len(arp_pattern_1)
                    
                    arp_offset = arp_pattern_1[arp_idx]
                    chord_tone_idx = 0
                    
                    if arp_offset == 0:
                        chord_tone_idx = 0
                    elif arp_offset == 4:
                        chord_tone_idx = 1
                    elif arp_offset == 7:
                        chord_tone_idx = 2
                    elif arp_offset == 11 and len(current_extended_chord) > 3:
                        chord_tone_idx = 3
                    
                    if chord_tone_idx < len(current_extended_chord):
                        arp_note = root_note + current_extended_chord[chord_tone_idx]  # One octave down
                        if is_valid_note(arp_note):
                            midi.addNote(0, 0, arp_note, beat_time, 0.2, arp_vol)
            
            elif section in ["chorus1", "chorus2", "chorus3"]:
                if step % 2 == 0:
                    arp_vol = 80
                    arp_idx = step // 2 % len(arp_pattern_2)
                    
                    arp_offset = arp_pattern_2[arp_idx]
                    
                    if arp_offset == 12:
                        arp_note = root_note + current_extended_chord[0] + 12  # One octave down from original
                    elif arp_offset == -1:
                        arp_note = root_note + current_extended_chord[0] - 1
                    elif arp_offset == -5:
                        arp_note = root_note + current_extended_chord[0] - 5
                    elif arp_offset == -7:
                        arp_note = root_note + current_extended_chord[0] - 7
                    else:
                        chord_tone_idx = 0
                        if arp_offset == 0:
                            chord_tone_idx = 0
                        elif arp_offset == 4:
                            chord_tone_idx = 1
                        elif arp_offset == 7:
                            chord_tone_idx = 2
                        elif arp_offset == 11 and len(current_extended_chord) > 3:
                            chord_tone_idx = 3
                        
                        if chord_tone_idx < len(current_extended_chord):
                            arp_note = root_note + current_extended_chord[chord_tone_idx]  # One octave down
                        else:
                            continue
                    
                    if is_valid_note(arp_note):
                        midi.addNote(0, 0, arp_note, beat_time, 0.15, arp_vol)
            
            elif section == "breakdown":
                if step % 8 == 0:
                    arp_vol = 65
                    
                    chord_tone_idx = (bar + step // 8) % len(current_extended_chord)
                    arp_note = root_note + current_extended_chord[chord_tone_idx]  # One octave down
                    
                    if is_valid_note(arp_note):
                        midi.addNote(0, 0, arp_note, beat_time, 1.5, arp_vol)
            
            elif section == "outro":
                if step % 2 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    arp_vol = int(70 * fade_factor)
                    
                    if fade_factor < 0.7 and step % 4 != 0:
                        continue
                    
                    arp_idx = step // 2 % 4
                    arp_note = root_note + arp_pattern_1[arp_idx * 2]  # One octave down
                    
                    if is_valid_note(arp_note):
                        midi.addNote(0, 0, arp_note, beat_time, 0.3, arp_vol)
        
        # BASS - Track 1 (preserved original logic)
        for step in range(16):
            beat_time = time + step * 0.25
            
            if section == "intro":
                if step % 4 == 0:
                    if bar < 2:
                        continue
                    
                    bass_vol = min(85, int(position * 400))
                    bass_note = root_note + current_chord[0] - 12
                    
                    if is_valid_note(bass_note):
                        midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
            
            elif section in ["verse1", "verse2"]:
                if step % 2 == 0:
                    bass_vol = 90
                    bass_idx = step // 2 % len(bass_pattern)
                    
                    if bass_pattern[bass_idx] != -999:
                        if bass_pattern[bass_idx] == 0:
                            bass_note = root_note + current_chord[0] - 12
                        else:
                            bass_note = root_note + bass_pattern[bass_idx] - 12
                        
                        if is_valid_note(bass_note):
                            midi.addNote(1, 1, bass_note, beat_time, 0.18, bass_vol)
            
            elif section in ["chorus1", "chorus2", "chorus3"]:
                if step % 2 == 0:
                    bass_vol = 95
                    bass_idx = step // 2 % len(alt_bass_pattern)
                    bass_offset = alt_bass_pattern[bass_idx]
                    
                    if bass_offset == 0:
                        bass_note = root_note + current_chord[0] - 12
                    else:
                        bass_note = root_note + bass_offset - 12
                    
                    if is_valid_note(bass_note):
                        midi.addNote(1, 1, bass_note, beat_time, 0.15, bass_vol)
            
            elif section == "breakdown":
                if step % 8 == 0:
                    bass_vol = 80
                    
                    if step == 0:
                        bass_note = root_note + current_chord[0] - 12
                    else:
                        bass_note = root_note + current_chord[2] - 12
                    
                    if is_valid_note(bass_note):
                        midi.addNote(1, 1, bass_note, beat_time, 1.0, bass_vol)
            
            elif section == "outro":
                if step % 4 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    bass_vol = int(90 * fade_factor)
                    
                    bass_note = root_note + current_chord[0] - 12
                    
                    if is_valid_note(bass_note):
                        midi.addNote(1, 1, bass_note, beat_time, 0.4, bass_vol)
        
        # DRUMS - Track 3 (converted to 6-drum limitation)
        for step in range(16):
            beat_time = time + step * 0.25
            
            # Kick drum - classic house four-on-the-floor (36)
            if step % 4 == 0:
                kick_vol = 100
                
                if section == "intro":
                    if bar < 2 and step > 0:
                        continue
                    elif bar < 4 and step > 0 and step != 8:
                        continue
                    kick_vol = min(90, int(position * 600))
                elif section in ["verse1", "verse2"]:
                    kick_vol = 95
                elif section in ["chorus1", "chorus2", "chorus3"]:
                    kick_vol = 105
                elif section == "breakdown":
                    if step > 0:
                        continue
                    kick_vol = 90
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    kick_vol = int(95 * fade_factor)
                
                midi.addNote(3, 9, 36, beat_time, 0.2, safe_vol(kick_vol))
            
            # Snare/clap - on beats 2 and 4 (38 = snare, 39 = clap)
            if step in [4, 12]:
                snare_vol = 90
                
                if section == "intro" and bar < 4:
                    continue
                elif section in ["verse1", "verse2"]:
                    snare_vol = 85
                elif section in ["chorus1", "chorus2", "chorus3"]:
                    snare_vol = 95
                elif section == "breakdown":
                    snare_vol = 80
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    snare_vol = int(85 * fade_factor)
                
                # Layer snare and clap for classic house sound
                if section in ["chorus1", "chorus2", "chorus3"]:
                    midi.addNote(3, 9, 38, beat_time, 0.2, safe_vol(snare_vol - 10))  # Snare
                midi.addNote(3, 9, 39, beat_time, 0.2, safe_vol(snare_vol))  # Clap
            
            # Hi-hats - 8th notes with accents (42 = closed hat)
            if step % 2 == 0:
                hat_vol = 70
                
                if section == "intro" and bar < 3:
                    continue
                elif section in ["verse1", "verse2"]:
                    hat_vol = 65
                elif section in ["chorus1", "chorus2", "chorus3"]:
                    hat_vol = 75
                elif section == "breakdown":
                    hat_vol = 60
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    hat_vol = int(65 * fade_factor)
                
                if step % 4 == 0:
                    hat_vol += 5
                
                midi.addNote(3, 9, 42, beat_time, 0.1, safe_vol(hat_vol))
            
            # Open hi-hat for groove (46)
            if section in ["chorus1", "chorus2", "chorus3"] and step % 8 == 6:
                open_hat_vol = 75
                midi.addNote(3, 9, 46, beat_time, 0.2, safe_vol(open_hat_vol))
            
            # Ride for fills (51) - replacing shaker with ride cymbal
            if section in ["chorus1", "chorus2", "chorus3"] and step % 2 == 1:
                ride_vol = 60
                midi.addNote(3, 9, 51, beat_time, 0.1, safe_vol(ride_vol))
            
            # Transition fills using available drums
            next_pos = position + (1/total_bars)
            next_section = get_section(next_pos)
            
            if next_section != section and next_section in ["chorus1", "chorus2", "chorus3"]:
                if bar % 4 == 3 and step >= 12:
                    fill_vol = 85
                    
                    roll_vol = fill_vol - 15 + ((step - 12) * 5)
                    if step >= 12:
                        midi.addNote(3, 9, 38, beat_time, 0.1, safe_vol(roll_vol))
    
    # Create output directory
    os.makedirs("output", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_90s_house_dfa_remix():
    """Generate a 90s house remix converted to DFA specifications"""
    
    try:
        # G major - preserved from original
        root_note = 55  # G3
        key_name = 'G'
        bpm = 128  # Must be 108, 118, or 128 per DFA requirements
        
        # DFA filename format: [8chars][key][bpm].mid
        filename = f"houseG{key_name}{bpm}.mid"
        
        success = create_90s_house_dfa_remix(f"output/{filename}", bpm=bpm, length_minutes=4.5, root_note=root_note)
        if success:
            print(f"Created 90s house DFA remix: {filename}")
            print(f"Key: {key_name} major, BPM: {bpm}")
            print("DFA Features:")
            print("- Instruments 0-25 only")
            print("- 6-drum kit (36,38,39,42,46,51)")
            print("- CC1 filter automation on lead synth")
            print("- CC2 bass ducking with gradual recovery")
            print("- Lead channel one octave down")
            print("- Original musical DNA preserved")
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
    print("Starting 90s house DFA remix generation...")
    filename = generate_90s_house_dfa_remix()
    if filename:
        print(f"DFA remix created successfully: {filename}")
    else:
        print("Failed to create remix.")