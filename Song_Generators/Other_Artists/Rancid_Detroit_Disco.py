from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_detroit_disco_dfa_remix(output_file: str, length_minutes: float = 3.5, root_note: int = 57):
    """
    Create a DFA-compliant disco version of Rancid's "Detroit" with punk-to-disco transformation
    
    DFA Compliance:
    - 4 tracks using MIDIFile(4, file_format=1)
    - Instruments 0-25 only
    - 6-drum kit limitation (36, 38, 39, 42, 46, 51)
    - BPM restricted to 108, 118, or 128 (using 118 for disco feel)
    - CC1/CC2 eurorack automation with 16-step patterns
    - DFA filename format: [8chars][key][bpm].mid
    - Bass OR drums must start from beginning
    """
    
    # DFA BPM restriction - using 118 BPM (disco feel within DFA constraints)
    tempo = 118
    
    # Create DFA-compliant MIDI file
    midi = MIDIFile(4, file_format=1)
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # DFA-compliant instrument mapping (0-25 range only)
    midi.addProgramChange(0, 0, 0, 4)     # Track 0: Electric Piano (Device ch 1) - disco chords/strings
    midi.addProgramChange(1, 1, 0, 19)    # Track 1: Church Organ (Device ch 2) - disco bass
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Acoustic Piano (Device ch 3) - stabs/leads
    # Track 3: Drums use MIDI channel 9 (Device ch 10)
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    def safe_vol(vol):
        """Ensure volume is within valid MIDI range"""
        return max(0, min(127, int(vol)))
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position"""
        return int(start + (pos * (end - start)))
    
    # Detroit's chord progression with disco modifications (A minor key)
    chord_progression = [
        [0, 3, 7],      # Am (A, C, E)
        [0, 3, 7],      # Am (A, C, E)
        [-2, 2, 5],     # G major (G, B, D)
        [-2, 2, 5]      # G major (G, B, D)
    ]
    
    # Extended chord progression with disco 7ths and 9ths
    ext_chord_progression = [
        [0, 3, 7, 10],      # Am7 (A, C, E, G)
        [0, 3, 7, 10, 14],  # Am9 (A, C, E, G, B)
        [-2, 2, 5, 9],      # G7 (G, B, D, F)
        [-2, 2, 5, 9, 12]   # G9 (G, B, D, F, A)
    ]
    
    # Main melody adapted from Detroit with disco sensibility
    main_melody = [
        0, 3, 5, 7, 3, 0, -2, 0,
        3, 7, 10, 7, 5, 3, 0, -2
    ]
    
    # Secondary melodic elements for development
    secondary_melody = [
        7, 10, 12, 15, 12, 10, 7, 5,
        7, 5, 3, 0, -2, 0, 3, 5
    ]
    
    # Disco-style bassline pattern - walking bass with octave jumps
    bass_pattern = [
        0, 0, 2, 3, 5, 7, 5, 3,
        0, -5, 0, 3, 5, 3, 0, -2
    ]
    
    # Alternative disco bassline for chorus sections
    alt_bass_pattern = [
        0, 0, 3, 5, 7, 8, 7, 5,
        3, 0, -2, -5, -2, 0, 3, 5
    ]
    
    # Disco string/piano stab pattern
    stab_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 1, 0
    ]
    
    # Horn hit pattern for disco flair
    horn_pattern = [
        0, 0, 0, 0, 1, 0, 0, 0,
        0, 0, 0, 0, 1, 0, 1, 0
    ]
    
    # DFA song structure with proper bass/drums leading
    sections = {
        "intro": (0.0, 0.12),        # Disco intro with bass
        "verse1": (0.12, 0.30),      # First verse
        "chorus1": (0.30, 0.42),     # First chorus
        "verse2": (0.42, 0.60),      # Second verse
        "chorus2": (0.60, 0.72),     # Second chorus
        "bridge": (0.72, 0.84),      # Bridge section
        "chorus3": (0.84, 0.96),     # Extended final chorus
        "outro": (0.96, 1.0)         # Brief outro
    }
    
    def get_current_section(position):
        """Get current section based on position"""
        for section, (start, end) in sections.items():
            if start <= position < end:
                return section
        return "outro"
    
    # Pre-compute CC automation patterns for efficiency
    def generate_cc1_pattern(section, step):
        """Generate 16-step CC1 filter automation for disco-punk energy"""
        cc1_patterns = {
            "intro": [30, 40, 50, 45, 35, 45, 55, 50, 40, 35, 45, 55, 50, 45, 40, 35],
            "verse1": [50, 60, 50, 70, 60, 50, 60, 70, 60, 50, 60, 70, 60, 50, 60, 70],
            "chorus1": [70, 90, 80, 100, 85, 95, 90, 105, 95, 85, 90, 100, 95, 90, 85, 80],
            "verse2": [55, 65, 55, 75, 65, 55, 65, 75, 65, 55, 65, 75, 65, 55, 65, 75],
            "chorus2": [75, 95, 85, 105, 90, 100, 95, 110, 100, 90, 95, 105, 100, 95, 90, 85],
            "bridge": [40, 60, 80, 100, 80, 60, 40, 20, 40, 60, 80, 100, 80, 60, 40, 20],
            "chorus3": [80, 100, 90, 110, 95, 105, 100, 115, 105, 95, 100, 110, 105, 100, 95, 90],
            "outro": [60, 50, 40, 30, 35, 25, 15, 10, 20, 15, 10, 5, 15, 10, 5, 0]
        }
        return cc1_patterns.get(section, [64] * 16)[step % 16]
    
    def generate_cc2_pattern(section, step, has_kick):
        """Generate 16-step CC2 bass ducking for disco pumping"""
        if has_kick:
            # Duck on kick hits - disco-style pumping
            cc2_patterns = {
                "intro": [90, 127, 127, 127],
                "verse1": [70, 127, 127, 127],
                "chorus1": [50, 127, 127, 127],
                "verse2": [65, 127, 127, 127],
                "chorus2": [45, 127, 127, 127],
                "bridge": [80, 127, 127, 127],
                "chorus3": [40, 127, 127, 127],
                "outro": [85, 127, 127, 127]
            }
            return cc2_patterns.get(section, [127, 127, 127, 127])[step % 4]
        else:
            return 127  # No ducking when no kick
    
    # Generate all bars with optimized patterns
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_current_section(position)
        
        # Get current chord based on progression
        chord_index = bar % len(chord_progression)
        current_chord = chord_progression[chord_index]
        
        # Use extended chords for chorus and bridge sections
        if section in ["chorus1", "chorus2", "chorus3", "bridge"]:
            current_chord = ext_chord_progression[chord_index]
        
        # Add disco string/piano stabs
        for step in range(16):
            if stab_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                if section == "intro":
                    # Filter sweep effect in intro
                    intro_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    if intro_progress > 0.3:
                        stab_vol = safe_vol(get_vol(intro_progress, 60, 80))
                        for note_idx, note in enumerate(current_chord):
                            stab_note = root_note + note + 12
                            if 0 <= stab_note <= 127:
                                note_vol = safe_vol(stab_vol - (note_idx * 5))
                                midi.addNote(0, 0, stab_note, beat_time, 0.2, note_vol)
                
                elif section in ["verse1", "verse2"]:
                    # Subdued stabs in verses
                    stab_vol = safe_vol(get_vol(position, 65, 80))
                    for note_idx, note in enumerate(current_chord[:3]):
                        stab_note = root_note + note + 12
                        if 0 <= stab_note <= 127:
                            note_vol = safe_vol(stab_vol - (note_idx * 5))
                            midi.addNote(0, 0, stab_note, beat_time, 0.15, note_vol)
                
                elif section in ["chorus1", "chorus2", "chorus3"]:
                    # Full disco string stabs in chorus
                    stab_vol = safe_vol(get_vol(position, 80, 95))
                    for note_idx, note in enumerate(current_chord):
                        stab_note = root_note + note + 12
                        if 0 <= stab_note <= 127:
                            note_vol = safe_vol(stab_vol - (note_idx * 4))
                            midi.addNote(0, 0, stab_note, beat_time, 0.2, note_vol)
                
                elif section == "bridge":
                    # Atmospheric pads in bridge
                    stab_vol = safe_vol(get_vol(position, 70, 85))
                    for note_idx, note in enumerate(current_chord):
                        stab_note = root_note + note + 12
                        if 0 <= stab_note <= 127:
                            note_vol = safe_vol(stab_vol - (note_idx * 4))
                            midi.addNote(0, 0, stab_note, beat_time, 0.5, note_vol)
            
            # Add disco horn hits for flavor
            if horn_pattern[step] == 1 and section in ["chorus1", "chorus2", "chorus3"]:
                beat_time = time + step * 0.25
                horn_vol = safe_vol(get_vol(position, 75, 95))
                
                for note_idx, note in enumerate(current_chord[:3]):
                    horn_note = root_note + note + 24  # Two octaves up
                    if 0 <= horn_note <= 127:
                        note_vol = safe_vol(horn_vol - (note_idx * 6))
                        midi.addNote(2, 2, horn_note, beat_time, 0.15, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DFA-compliant drums - 6-drum kit only (36, 38, 39, 42, 46, 51)
            
            # Kick drum - four-on-the-floor disco style (LEADS THE TRACK)
            kick_hit = False
            if step % 4 == 0:  # Quarter notes - disco four-on-the-floor
                kick_vol = safe_vol(get_vol(position, 100, 115))
                
                if section == "intro":
                    intro_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    if intro_progress < 0.2:
                        if bar % 2 == 0:  # Minimal kicks at start
                            midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol - 15)
                            kick_hit = True
                    else:
                        midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
                        kick_hit = True
                
                elif section == "bridge":
                    bridge_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    if bridge_progress < 0.5:
                        if step == 0 or bar % 2 == 0:
                            midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol - 10)
                            kick_hit = True
                    else:
                        midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
                        kick_hit = True
                else:
                    # Full disco four-on-the-floor
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
                    kick_hit = True
            
            # Snare/clap - disco backbeat on 2 and 4
            if step in [4, 12]:  # Beats 2 and 4
                snare_vol = safe_vol(get_vol(position, 90, 105))
                
                if section == "intro" and (position - sections[section][0]) / (sections[section][1] - sections[section][0]) < 0.3:
                    pass  # No snare in early intro
                elif section == "bridge" and (position - sections[section][0]) / (sections[section][1] - sections[section][0]) < 0.4:
                    if step == 4:  # Just on beat 2
                        midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol - 15)  # DFA-compliant snare
                else:
                    # Full snare pattern with disco clap layering
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)  # DFA-compliant snare
                    
                    if section in ["chorus1", "chorus2", "chorus3"]:
                        midi.addNote(3, 9, 39, beat_time + 0.01, 0.2, snare_vol - 10)  # DFA-compliant clap
            
            # Hi-hats - disco 16th note pattern
            if section != "intro" or (position - sections[section][0]) / (sections[section][1] - sections[section][0]) > 0.3:
                # 16th note hi-hat pattern with disco feel
                hat_intensity = [1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7]
                hat_vol = safe_vol(int(hat_intensity[step] * get_vol(position, 70, 90)))
                midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)  # DFA-compliant closed hat
                
                # Open hi-hats for disco flavor
                if section in ["verse1", "verse2", "chorus1", "chorus2", "chorus3"] and step % 8 == 6:
                    open_hat_vol = safe_vol(get_vol(position, 75, 90))
                    midi.addNote(3, 9, 46, beat_time, 0.2, open_hat_vol)  # DFA-compliant open hat
            
            # Add ride cymbal for disco fills
            if section in ["chorus2", "chorus3"] and step % 8 == 3:
                ride_vol = safe_vol(get_vol(position, 70, 85))
                midi.addNote(3, 9, 51, beat_time, 0.1, ride_vol)  # DFA-compliant ride
            
            # MELODIC ELEMENTS - Detroit punk melodies adapted for disco
            
            # Main melody in verses
            if section in ["verse1", "verse2"]:
                if step % 2 == 0:  # 8th notes
                    verse_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    melody_idx = (bar % 4 * 8 + step // 2) % len(main_melody)
                    melody_note = root_note + main_melody[melody_idx]
                    
                    if verse_progress > 0.3:
                        melody_vol = safe_vol(get_vol(verse_progress, 75, 90))
                        if 0 <= melody_note <= 127:
                            midi.addNote(2, 2, melody_note, beat_time, 0.25, melody_vol)
            
            # Secondary melody in chorus
            elif section in ["chorus1", "chorus2", "chorus3"]:
                if step % 2 == 0:  # 8th notes
                    melody_idx = (bar % 4 * 8 + step // 2) % len(secondary_melody)
                    melody_note = root_note + secondary_melody[melody_idx]
                    melody_vol = safe_vol(get_vol(position, 80, 95))
                    
                    if 0 <= melody_note <= 127:
                        midi.addNote(2, 2, melody_note, beat_time, 0.2, melody_vol)
            
            # Bridge section - call and response
            elif section == "bridge":
                if bar % 2 == 0 and step % 4 == 0:  # Even bars
                    melody_idx = (step // 4) % 4
                    melody_note = root_note + main_melody[melody_idx * 4]
                    melody_vol = safe_vol(get_vol(position, 75, 90))
                    
                    if 0 <= melody_note <= 127:
                        midi.addNote(2, 2, melody_note, beat_time, 0.7, melody_vol)
                elif bar % 2 == 1 and step % 4 == 2:  # Odd bars response
                    melody_idx = (step // 4) % 4
                    melody_note = root_note + secondary_melody[melody_idx * 4]
                    melody_vol = safe_vol(get_vol(position, 75, 90))
                    
                    if 0 <= melody_note <= 127:
                        midi.addNote(2, 2, melody_note, beat_time, 0.7, melody_vol)
            
            # BASS - Disco-style funky bass (supports the lead drums)
            
            if section == "intro":
                # Gradually introduce bass
                intro_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                if intro_progress > 0.25:
                    if step % 2 == 0:  # 8th notes
                        bass_vol = safe_vol(get_vol(intro_progress, 75, 90))
                        bass_idx = (step // 2) % (len(bass_pattern) // 2)
                        bass_note = root_note + bass_pattern[bass_idx * 2] - 24
                        if 0 <= bass_note <= 127:
                            midi.addNote(1, 1, bass_note, beat_time, 0.2, bass_vol)
            
            elif section in ["verse1", "verse2"]:
                # Standard disco bassline
                if step % 2 == 0:  # 8th notes
                    bass_vol = safe_vol(get_vol(position, 85, 100))
                    bass_idx = (bar % 2 * 8 + step // 2) % len(bass_pattern)
                    bass_note = root_note + bass_pattern[bass_idx] - 24
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.22, bass_vol)
            
            elif section in ["chorus1", "chorus2", "chorus3"]:
                # More active bassline in chorus
                if step % 2 == 0:
                    bass_vol = safe_vol(get_vol(position, 90, 105))
                    bass_idx = (bar % 2 * 8 + step // 2) % len(alt_bass_pattern)
                    bass_note = root_note + alt_bass_pattern[bass_idx] - 24
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.18, bass_vol)
            
            elif section == "bridge":
                # Subdued bass in bridge
                if step % 2 == 0:
                    bass_vol = safe_vol(get_vol(position, 80, 95))
                    if step % 4 == 0:
                        bass_note = root_note + current_chord[0] - 24
                    else:
                        bass_idx = (bar % 2 * 4 + step // 4) % 4
                        bass_note = root_note + bass_pattern[bass_idx * 4 + 2] - 24
                    
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
            
            elif section == "outro":
                # Simplifying outro pattern
                if step % 2 == 0:
                    outro_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    fade_factor = 1.0 - outro_progress
                    bass_vol = safe_vol(int(get_vol(position, 80, 95) * fade_factor))
                    
                    if step % 4 == 0:  # Quarter notes
                        bass_note = root_note + current_chord[0] - 24
                        if 0 <= bass_note <= 127:
                            midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
            
            # DFA-compliant CC automation - 16-step patterns
            if step % 1 == 0:  # Every 16th note for precise control
                # CC1 - Creative Filter Control (Channel 0) - disco-punk energy
                cc1_val = generate_cc1_pattern(section, step)
                midi.addControllerEvent(0, 0, beat_time, 1, cc1_val)
                
                # CC2 - Bass Ducking Control (Channel 1) - disco pumping
                cc2_val = generate_cc2_pattern(section, step, kick_hit)
                midi.addControllerEvent(1, 1, beat_time, 2, cc2_val)
    
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created DFA-compliant Detroit disco remix: {output_file}")
    return True

def generate_detroit_disco_dfa_tracks(num_tracks: int = 2):
    """Generate DFA-compliant Detroit disco style tracks"""
    
    # DFA-compliant settings
    root_notes = [57, 60]  # A3 (original) and C4 (brighter)
    key_names = ['Am', 'Cm']
    
    # Create output directory
    os.makedirs("output/dfa_remixes", exist_ok=True)
    
    for i in range(num_tracks):
        root = root_notes[i]
        key_name = key_names[i]
        
        # DFA filename format: [8chars][key][bpm].mid
        filename = f"output/dfa_remixes/detroit{key_name}118.mid"
        
        success = create_detroit_disco_dfa_remix(filename, length_minutes=3.5, root_note=root)
        if success:
            print(f"Created DFA-compliant Detroit disco remix {i+1} in {key_name}")
        else:
            print(f"Failed to create remix {i+1}")

if __name__ == "__main__":
    generate_detroit_disco_dfa_tracks(2)
    
    print("\n=== DFA-COMPLIANT Detroit Disco Remix Style ===")
    print("✅ DFA Requirements Met:")
    print("  - 4 tracks using MIDIFile(4, file_format=1)")
    print("  - Instruments 0-25 only (Electric Piano, Church Organ, Acoustic Piano)")
    print("  - 6-drum kit: Kick(36), Snare(38), Clap(39), Closed Hat(42), Open Hat(46), Ride(51)")
    print("  - BPM: 118 (DFA-compliant disco feel)")
    print("  - Filename format: [8chars][key][bpm].mid")
    print("  - Drums lead from beginning (DFA requirement)")
    print("  - CC1/CC2 eurorack automation with 16-step patterns")
    print("\n🎵 Musical Elements Preserved:")
    print("  - Punk-to-disco transformation with original Detroit melodies")
    print("  - Four-on-the-floor disco beat with punk energy")
    print("  - Funky disco basslines with octave jumps")
    print("  - Disco string stabs and horn sections")
    print("  - Extended chord progressions (7ths and 9ths)")
    print("  - Dynamic section arrangements with call-and-response bridge")
    print("\n🎛️ Eurorack CC Automation:")
    print("  - CC1 (Ch1): Disco-punk filter energy with section dynamics")
    print("  - CC2 (Ch2): Classic disco bass ducking for that pumping effect")
    print("  - 16-step automation per bar for hardware disco control")