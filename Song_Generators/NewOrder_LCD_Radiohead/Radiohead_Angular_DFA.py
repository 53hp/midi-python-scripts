from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_radiohead_dfa_remix(output_file: str, length_minutes: float = 4.0, root_note: int = 54):
    """
    Create a DFA-compliant angular post-punk remix with atmospheric elements
    and driving dance floor energy inspired by alternative rock complexity
    
    DFA Compliance:
    - 4 tracks using MIDIFile(4, file_format=1)
    - Instruments 0-25 only
    - 6-drum kit limitation (36, 38, 39, 42, 46, 51)
    - BPM restricted to 108, 118, or 128 (using 128 for high energy)
    - CC1/CC2 eurorack automation with 16-step patterns
    - DFA filename format: [8chars][key][bpm].mid
    - Bass OR drums must start from beginning
    """
    
    # DFA BPM restriction - using 128 BPM (high energy DFA productions)
    tempo = 128
    
    # Create DFA-compliant MIDI file
    midi = MIDIFile(4, file_format=1)
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # DFA-compliant instrument mapping (0-25 range only)
    midi.addProgramChange(0, 0, 0, 25)    # Track 0: Guitar Harmonics (Device ch 1) - lead synth/angular melodies
    midi.addProgramChange(1, 1, 0, 4)     # Track 1: Electric Piano (Device ch 2) - angular DFA bass
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Acoustic Piano (Device ch 3) - stabs/atmospheric
    # Track 3: Drums use MIDI channel 9 (Device ch 10)
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    def safe_vol(vol):
        """Ensure volume is within valid MIDI range"""
        return max(0, min(127, int(vol)))
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position"""
        return int(start + (pos * (end - start)))
    
    # Angular chord progression in F# minor with post-punk complexity
    chord_progression = [
        [0, 3, 7],       # F# minor (F#, A, C#)
        [2, 5, 9],       # G# minor (G#, B, D#)
        [-1, 2, 6],      # E minor (E, G, B)
        [0, 3, 7]        # F# minor (F#, A, C#)
    ]
    
    # Extended chord progression for atmospheric sections
    ext_chord_progression = [
        [0, 3, 7, 10],     # F#m7 (F#, A, C#, E)
        [2, 5, 9, 12],     # G#m7 (G#, B, D#, F#)
        [-1, 2, 6, 9],     # Em7 (E, G, B, D)
        [0, 3, 7, 10]      # F#m7 (F#, A, C#, E)
    ]
    
    # Main angular melodic pattern inspired by post-punk guitar work
    main_riff = [
        0, 3, 0, -2, 0, 3, 0, -2,
        0, 3, 0, -2, 0, 3, 0, -2
    ]
    
    # Secondary melodic pattern for DFA-style development
    alt_riff = [
        7, 3, 0, -2, 0, 3, 7, 3,
        9, 7, 3, 0, -2, 0, 3, 0
    ]
    
    # Angular DFA-style bass pattern with post-punk sparseness
    dfa_bass_pattern = [
        0, -999, 0, -999, 0, -999, 0, -999,
        0, -999, 0, -999, 0, -999, 0, -999
    ]
    
    # More complex bass pattern for variation sections
    alt_bass_pattern = [
        0, -999, 0, -999, 7, -999, 7, -999,
        0, -999, 0, -999, 5, -999, 3, -999
    ]
    
    # Piano stab pattern - DFA house style
    piano_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 1, 0
    ]
    
    # DFA song structure with proper bass/drums leading
    sections = {
        "intro": (0.0, 0.12),        # DJ-friendly minimal intro with drums
        "build1": (0.12, 0.20),      # Initial build with elements
        "groove1": (0.20, 0.38),     # First main groove
        "breakdown": (0.38, 0.50),   # Atmospheric breakdown
        "build2": (0.50, 0.62),      # Second build with tension
        "groove2": (0.62, 0.80),     # Extended main groove
        "peak": (0.80, 0.94),        # Peak intensity section
        "outro": (0.94, 1.0)         # DJ-friendly fade
    }
    
    def get_current_section(position):
        """Get current section based on position"""
        for section, (start, end) in sections.items():
            if start <= position < end:
                return section
        return "outro"
    
    # Pre-compute CC automation patterns for efficiency
    def generate_cc1_pattern(section, step):
        """Generate 16-step CC1 filter automation for angular post-punk energy"""
        cc1_patterns = {
            "intro": [40, 50, 60, 55, 45, 55, 65, 60, 50, 45, 55, 65, 60, 55, 50, 45],
            "build1": [50, 70, 60, 80, 70, 60, 70, 80, 70, 60, 70, 80, 70, 60, 70, 80],
            "groove1": [60, 90, 70, 100, 80, 90, 85, 105, 90, 80, 85, 100, 90, 85, 80, 75],
            "breakdown": [20, 40, 60, 80, 100, 80, 60, 40, 20, 40, 60, 80, 100, 80, 60, 40],
            "build2": [70, 85, 90, 100, 85, 95, 100, 110, 95, 90, 95, 105, 100, 95, 90, 85],
            "groove2": [80, 100, 90, 110, 95, 105, 100, 115, 105, 95, 100, 110, 105, 100, 95, 90],
            "peak": [90, 70, 100, 60, 90, 70, 100, 60, 90, 70, 100, 60, 90, 70, 100, 60],
            "outro": [70, 60, 50, 40, 45, 35, 25, 15, 30, 25, 15, 10, 20, 15, 10, 5]
        }
        return cc1_patterns.get(section, [64] * 16)[step % 16]
    
    def generate_cc2_pattern(section, step, has_kick):
        """Generate 16-step CC2 bass ducking with gradual recovery for angular pumping"""
        if has_kick:
            # Duck on kick hits with gradual recovery for more musical pumping
            cc2_patterns = {
                "intro": [85, 105, 120, 127],     # Light ducking with gradual recovery
                "build1": [75, 100, 115, 127],    # Medium ducking with smooth recovery
                "groove1": [60, 90, 110, 127],    # Heavy ducking with musical recovery
                "breakdown": [95, 110, 122, 127], # Minimal ducking with gentle recovery
                "build2": [65, 85, 105, 127],     # Building ducking intensity
                "groove2": [55, 80, 105, 127],    # Heavy groove ducking
                "peak": [50, 75, 100, 127],       # Maximum ducking with gradual recovery
                "outro": [80, 100, 118, 127]      # Moderate ducking with smooth recovery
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
        
        # Use extended chords for atmospheric sections
        if section == "breakdown":
            current_chord = ext_chord_progression[chord_index]
        
        # Add piano/synth stabs with DFA-style sparseness
        for step in range(16):
            if piano_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                if section == "intro":
                    # Filter-like buildup of stabs
                    if bar > total_bars * 0.05:
                        section_progress = position / 0.10
                        piano_vol = safe_vol(get_vol(section_progress, 60, 80))
                        
                        for note_idx, note in enumerate(current_chord[:2]):
                            piano_note = root_note + note
                            if 0 <= piano_note <= 127:
                                note_vol = safe_vol(piano_vol - (note_idx * 5))
                                midi.addNote(2, 2, piano_note, beat_time, 0.2, note_vol)
                
                elif section in ["groove1", "groove2", "peak"]:
                    # Full disco-punk stabs
                    piano_vol = safe_vol(get_vol(position, 75, 95))
                    
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note
                        if 0 <= piano_note <= 127:
                            timing_offset = random.uniform(-0.01, 0.01)
                            velocity_var = random.randint(-5, 5)
                            note_vol = safe_vol(piano_vol - (note_idx * 5) + velocity_var)
                            midi.addNote(2, 2, piano_note, beat_time + timing_offset, 0.15, note_vol)
                
                elif section in ["build1", "build2"]:
                    # Rising filter effect on stabs
                    section_start = sections[section][0]
                    section_end = sections[section][1]
                    section_progress = (position - section_start) / (section_end - section_start)
                    
                    piano_vol = safe_vol(get_vol(section_progress, 70, 90))
                    num_notes = 1 + int(section_progress * 3)
                    
                    for note_idx, note in enumerate(current_chord[:num_notes]):
                        piano_note = root_note + note
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.2, note_vol)
                
                elif section == "breakdown":
                    # Sparse, filtered stabs
                    if step == 0 or (bar % 2 == 1):
                        piano_vol = safe_vol(get_vol(position, 65, 80))
                        
                        for note_idx, note in enumerate(current_chord):
                            piano_note = root_note + note
                            if 0 <= piano_note <= 127:
                                note_vol = safe_vol(piano_vol - (note_idx * 5))
                                midi.addNote(2, 2, piano_note, beat_time, 0.3, note_vol)
                
                elif section == "outro":
                    # Gradually simplifying stabs
                    if step == 0:
                        fade_progress = (position - 0.94) / 0.06
                        fade_factor = 1.0 - fade_progress
                        piano_vol = safe_vol(int(get_vol(position, 75, 90) * fade_factor))
                        
                        num_notes = max(1, 3 - int(fade_progress * 3))
                        
                        for note_idx, note in enumerate(current_chord[:num_notes]):
                            piano_note = root_note + note
                            if 0 <= piano_note <= 127:
                                note_vol = safe_vol(piano_vol - (note_idx * 5))
                                midi.addNote(2, 2, piano_note, beat_time, 0.3, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DFA-compliant drums - 6-drum kit only (36, 38, 39, 42, 46, 51)
            
            # Four-on-the-floor kick drum (LEADS THE TRACK)
            kick_hit = False
            if step % 4 == 0:  # Quarter notes
                kick_vol = safe_vol(get_vol(position, 100, 115))
                
                if section == "intro":
                    # Kicks present from the very beginning per DFA requirements
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)  # DFA-compliant kick
                    kick_hit = True
                elif section == "breakdown":
                    # Reduced kicks in breakdown
                    if step == 0 or position > 0.43:
                        midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol - 10)  # DFA-compliant kick
                        kick_hit = True
                else:
                    # Full kicks in main sections
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)  # DFA-compliant kick
                    kick_hit = True
                    
                    # Add ghost kicks in peak section
                    if section == "peak" and step % 8 == 4:
                        midi.addNote(3, 9, 36, beat_time + 0.125, 0.1, kick_vol - 15)  # DFA-compliant kick
            
            # Hi-hats - steady 16th notes with DFA disco feel
            if section != "intro" or position > 0.02:  # Start hi-hats almost immediately
                # 16th note pattern with accents
                hihat_intensity = [1.0, 0.6, 0.9, 0.6, 1.0, 0.6, 0.9, 0.6, 1.0, 0.6, 0.9, 0.6, 1.0, 0.6, 0.9, 0.6]
                hat_vol = safe_vol(int(hihat_intensity[step] * get_vol(position, 70, 90)))
                midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)  # DFA-compliant closed hat
                
                # Add open hi-hats for disco house feel
                if (step % 8 == 6 or step % 8 == 7) and section not in ["intro", "breakdown"]:
                    open_hat_vol = safe_vol(get_vol(position, 65, 85))
                    midi.addNote(3, 9, 46, beat_time, 0.2, open_hat_vol)  # DFA-compliant open hat
            
            # Snare/clap - on 2 and 4 with DFA layering
            if step in [4, 12]:
                snare_vol = safe_vol(get_vol(position, 90, 110))
                
                if section == "intro" and position < 0.03:
                    pass  # Very brief gap for snare only
                elif section == "breakdown" and step == 12:
                    # Reduced snare in breakdown
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol - 15)  # DFA-compliant snare
                else:
                    # Layer snare and clap for DFA sound
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)  # DFA-compliant snare
                    
                    # Add clap layer in main sections
                    if section in ["groove1", "groove2", "build2", "peak"]:
                        midi.addNote(3, 9, 39, beat_time + 0.01, 0.2, snare_vol - 10)  # DFA-compliant clap
            
            # DFA TRADEMARK: Add ride cymbal for disco elements
            if section in ["groove1", "groove2", "peak"]:
                # Ride pattern - essential DFA element
                if (bar % 2 == 1 and step == 14) or (bar % 8 == 3 and step == 10):
                    ride_vol = safe_vol(get_vol(position, 75, 90))
                    midi.addNote(3, 9, 51, beat_time, 0.1, ride_vol)  # DFA-compliant ride
            
            # ANGULAR DFA BASS - post-punk inspired (supports leading drums)
            
            if section == "intro":
                # Bass present from the very beginning to support the leading drums
                if step % 4 == 0:  # Start with quarter notes from the beginning
                    bass_vol = safe_vol(get_vol(position * 3 + 0.7, 75, 90))  # Start stronger
                    bass_note = root_note + current_chord[0] - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.25, bass_vol)
            
            elif section == "breakdown":
                # Reduced bass in breakdown
                if step % 8 == 0:  # Half notes
                    bass_vol = safe_vol(get_vol(position, 70, 85))
                    bass_note = root_note + current_chord[0] - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.4, bass_vol)
            
            elif section in ["build1", "build2"]:
                # Building intensity in bassline
                build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                
                if step % 2 == 0:  # 8th notes
                    bass_vol = safe_vol(get_vol(build_progress, 80, 100))
                    
                    if step % 4 == 0 or build_progress > 0.5:
                        bass_note = root_note + current_chord[0] - 12
                        
                        if 0 <= bass_note <= 127:
                            note_length = 0.2 + (build_progress * 0.15)
                            midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            else:  # Main groove sections - full DFA angular bass
                if step % 2 == 0:  # 8th notes
                    bass_vol = safe_vol(get_vol(position, 85, 105))
                    
                    # Choose pattern based on section for variety
                    if section in ["groove1"] or (section == "groove2" and bar % 4 < 2):
                        bass_idx = step // 2 % len(dfa_bass_pattern)
                        bass_offset = dfa_bass_pattern[bass_idx]
                    else:
                        bass_idx = step // 2 % len(alt_bass_pattern)
                        bass_offset = alt_bass_pattern[bass_idx]
                    
                    if bass_offset != -999:  # Not a rest
                        if bass_offset == 0:
                            bass_note = root_note + current_chord[0] - 12
                        else:
                            bass_note = root_note + bass_offset - 12
                        
                        if 0 <= bass_note <= 127:
                            velocity_var = random.randint(-5, 5)
                            note_vol = safe_vol(bass_vol + velocity_var)
                            note_length = 0.20 if section != "peak" else 0.18
                            midi.addNote(1, 1, bass_note, beat_time, note_length, note_vol)
            
            # LEAD SYNTH - angular melodies with post-punk complexity
            
            if section == "intro":
                # Sparse melodic hints
                if position > 0.06 and step % 8 == 0:
                    lead_vol = safe_vol(get_vol(position, 65, 80))
                    lead_note = root_note + main_riff[step // 2] + 12
                    if 0 <= lead_note <= 127:
                        midi.addNote(0, 0, lead_note, beat_time, 0.6, lead_vol)
            
            elif section in ["groove1", "groove2"]:
                # Main angular riff with DFA treatment
                if step % 2 == 0:  # 8th notes
                    lead_vol = safe_vol(get_vol(position, 75, 90))
                    
                    if bar % 4 < 2:
                        lead_idx = step // 2 % len(main_riff)
                        lead_note = root_note + main_riff[lead_idx] + 12
                    else:
                        lead_idx = step // 2 % len(alt_riff)
                        lead_note = root_note + alt_riff[lead_idx] + 12
                    
                    if 0 <= lead_note <= 127:
                        timing_offset = random.uniform(-0.01, 0.01)
                        velocity_var = random.randint(-5, 5)
                        midi.addNote(0, 0, lead_note, beat_time + timing_offset, 0.3, lead_vol + velocity_var)
            
            elif section == "peak":
                # Intense lead in peak section
                if step % 2 == 0:  # 8th notes
                    lead_vol = safe_vol(get_vol(position, 85, 100))
                    
                    if bar % 2 == 0:
                        lead_idx = step // 2 % len(main_riff)
                        lead_note = root_note + main_riff[lead_idx] + 12
                    else:
                        lead_idx = step // 2 % len(alt_riff)
                        lead_note = root_note + alt_riff[lead_idx] + 12
                    
                    if 0 <= lead_note <= 127:
                        # Add octave doubling for intensity
                        midi.addNote(0, 0, lead_note, beat_time, 0.25, lead_vol)
                        
                        if step % 4 == 0:
                            upper_note = lead_note + 12
                            if 0 <= upper_note <= 127:
                                midi.addNote(0, 0, upper_note, beat_time, 0.25, lead_vol - 15)
            
            elif section == "breakdown":
                # Atmospheric elements
                if step % 8 == 0:
                    lead_vol = safe_vol(get_vol(position, 70, 85))
                    
                    chord_tone_idx = random.randint(0, len(current_chord) - 1)
                    lead_note = root_note + current_chord[chord_tone_idx] + 24
                    
                    if 0 <= lead_note <= 127:
                        midi.addNote(0, 0, lead_note, beat_time, 1.0, lead_vol)
            
            elif section in ["build1", "build2"]:
                # Building energy with more active pattern
                build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                
                if step % 2 == 0 and random.random() < build_progress:
                    lead_vol = safe_vol(get_vol(build_progress, 70, 90))
                    
                    if step % 4 == 0:
                        lead_idx = step // 4 % 4
                        lead_note = root_note + main_riff[lead_idx * 4] + 12
                    else:
                        lead_idx = step // 4 % 4
                        lead_note = root_note + alt_riff[lead_idx * 4] + 12
                    
                    if 0 <= lead_note <= 127:
                        midi.addNote(0, 0, lead_note, beat_time, 0.25, lead_vol)
            
            elif section == "outro":
                # Fading elements
                if step % 4 == 0:
                    fade_factor = 1.0 - ((position - 0.94) / 0.06)
                    lead_vol = safe_vol(int(get_vol(position, 70, 85) * fade_factor))
                    
                    lead_idx = step // 4 % 4
                    lead_note = root_note + main_riff[lead_idx * 4] + 12
                    
                    if 0 <= lead_note <= 127:
                        midi.addNote(0, 0, lead_note, beat_time, 0.4, lead_vol)
            
            # DFA-compliant CC automation - 16-step patterns
            if step % 1 == 0:  # Every 16th note for precise control
                # CC1 - Creative Filter Control (Channel 0) - angular post-punk energy
                cc1_val = generate_cc1_pattern(section, step)
                midi.addControllerEvent(0, 0, beat_time, 1, cc1_val)
                
                # CC2 - Bass Ducking Control (Channel 1) - angular pumping with gradual recovery
                cc2_val = generate_cc2_pattern(section, step, kick_hit)
                midi.addControllerEvent(1, 1, beat_time, 2, cc2_val)
    
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created DFA-compliant angular post-punk remix: {output_file}")
    return True

def generate_radiohead_dfa_tracks(num_tracks: int = 2):
    """Generate DFA-compliant angular post-punk style tracks"""
    
    # DFA-compliant settings
    root_notes = [54, 57]  # F#3 (original) and A3 (related key)
    key_names = ['F#m', 'Am']
    
    # Create output directory
    os.makedirs("output/dfa_remixes", exist_ok=True)
    
    for i in range(num_tracks):
        root = root_notes[i]
        key_name = key_names[i]
        
        # DFA filename format: [8chars][key][bpm].mid
        filename = f"output/dfa_remixes/imightbw{key_name}128.mid"
        
        success = create_radiohead_dfa_remix(filename, length_minutes=4.0, root_note=root)
        if success:
            print(f"Created DFA-compliant angular post-punk remix {i+1} in {key_name}")
        else:
            print(f"Failed to create remix {i+1}")

if __name__ == "__main__":
    generate_radiohead_dfa_tracks(2)
    
    print("\n=== DFA-COMPLIANT Angular Post-Punk Remix Style ===")
    print("✅ DFA Requirements Met:")
    print("  - 4 tracks using MIDIFile(4, file_format=1)")
    print("  - Instruments 0-25 only (Guitar Harmonics, Electric Piano, Acoustic Piano)")
    print("  - 6-drum kit: Kick(36), Snare(38), Clap(39), Closed Hat(42), Open Hat(46), Ride(51)")
    print("  - BPM: 128 (DFA-compliant high energy)")
    print("  - Filename format: [8chars][key][bpm].mid")
    print("  - Drums lead from beginning (DFA requirement)")
    print("  - CC1/CC2 eurorack automation with 16-step patterns")
    print("\n🎵 Musical Elements Preserved:")
    print("  - Angular post-punk melodies with complex timing variations")
    print("  - Sparse DFA bass patterns with post-punk attitude")
    print("  - Complex F# minor chord progressions with extended variations")
    print("  - Atmospheric breakdown sections with ethereal elements")
    print("  - DFA-style disco-punk stab patterns and layering")
    print("  - Dynamic arrangement with tension builds and peak energy")
    print("\n🎛️ Eurorack CC Automation:")
    print("  - CC1 (Ch1): Angular filter sweeps with post-punk edge and breakdown drama")
    print("  - CC2 (Ch2): Bass ducking with gradual recovery for musical angular pumping")
    print("  - 16-step automation per bar: [duck] → [75%] → [90%] → [full] breathing pattern")
    print("  - Optimized for hardware control of angular electronic post-punk energy")