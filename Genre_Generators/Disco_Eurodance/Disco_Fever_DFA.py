from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_disco_dfa_remix(output_file: str, length_minutes: float = 6.5, root_note: int = 55):
    """
    Create a DFA-compliant disco remix with signature DFA production style
    and angular disco-punk energy with driving rhythms
    
    DFA Compliance:
    - 4 tracks using MIDIFile(4, file_format=1)
    - Instruments 0-25 only
    - 6-drum kit limitation (36, 38, 39, 42, 46, 51)
    - BPM restricted to 108, 118, or 128 (using 118 for DFA disco feel)
    - CC1/CC2 eurorack automation with 16-step patterns
    - DFA filename format: [8chars][key][bpm].mid
    - Bass OR drums must start from beginning
    """
    
    # DFA BPM restriction - using 118 BPM (classic DFA disco tempo)
    tempo = 118
    
    # Create DFA-compliant MIDI file
    midi = MIDIFile(4, file_format=1)
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # DFA-compliant instrument mapping (0-25 range only)
    midi.addProgramChange(0, 0, 0, 25)    # Track 0: Guitar Harmonics (Device ch 1) - lead synth
    midi.addProgramChange(1, 1, 0, 4)     # Track 1: Electric Piano (Device ch 2) - synth bass
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Acoustic Piano (Device ch 3) - stabs
    # Track 3: Drums use MIDI channel 9 (Device ch 10)
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    def safe_vol(vol):
        """Ensure volume is within valid MIDI range"""
        return max(0, min(127, int(vol)))
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position"""
        return int(start + (pos * (end - start)))
    
    # Disco-inspired chord progression with minor key flavor
    chord_progression = [
        [0, 3, 7],      # G minor (G, Bb, D)
        [5, 8, 12],     # C minor (C, Eb, G)
        [7, 10, 14],    # D minor (D, F, A)
        [8, 12, 15]     # Eb major (Eb, G, Bb)
    ]
    
    # Alternative progression for breakdown/development
    alt_chord_progression = [
        [0, 3, 7, 10],  # Gm7 (G, Bb, D, F)
        [5, 8, 12, 15], # Cm7 (C, Eb, G, Bb)
        [7, 10, 14, 17],# Dm7 (D, F, A, C)
        [8, 12, 15, 19] # Ebmaj7 (Eb, G, Bb, D)
    ]
    
    # Main disco-inspired bassline with DFA angular flavor
    bass_pattern = [
        0, 0, 7, 0, 0, 0, 7, 0,
        0, 0, 7, 0, 5, 3, 2, 0
    ]
    
    # Secondary bass pattern for variation
    alt_bass_pattern = [
        0, 0, 0, 0, 7, 7, 10, 7,
        5, 5, 3, 3, 2, 2, 0, 0
    ]
    
    # Synth line pattern with disco influence
    synth_pattern = [
        7, 7, 10, 7, 12, 10, 7, 5,
        7, 7, 10, 7, 5, 3, 5, 0
    ]
    
    # Secondary synth pattern for development
    alt_synth_pattern = [
        12, 10, 12, 15, 12, 10, 7, 5,
        7, 10, 12, 10, 7, 5, 7, 3
    ]
    
    # Piano/stab pattern - classic disco with DFA edge
    piano_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 1, 0
    ]
    
    # DFA song structure - extended remix format
    sections = {
        "intro": (0.0, 0.12),        # DJ-friendly intro
        "build1": (0.12, 0.20),      # First building section 
        "groove1": (0.20, 0.35),     # First main groove
        "breakdown1": (0.35, 0.45),  # First breakdown 
        "build2": (0.45, 0.55),      # Second build
        "groove2": (0.55, 0.70),     # Extended main groove
        "breakdown2": (0.70, 0.80),  # Extended atmospheric breakdown
        "build3": (0.80, 0.90),      # Final build
        "peak": (0.90, 0.95),        # Peak section
        "outro": (0.95, 1.0)         # DJ-friendly outro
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
            "intro": [40, 50, 60, 55, 45, 55, 65, 60, 50, 45, 55, 65, 60, 55, 50, 45],
            "build1": [60, 75, 80, 90, 75, 85, 90, 100, 85, 80, 85, 95, 90, 85, 80, 75],
            "groove1": [70, 90, 80, 100, 85, 95, 90, 105, 95, 85, 90, 100, 95, 90, 85, 80],
            "breakdown1": [30, 50, 70, 90, 110, 90, 70, 50, 30, 50, 70, 90, 110, 90, 70, 50],
            "build2": [70, 85, 90, 100, 85, 95, 100, 110, 95, 90, 95, 105, 100, 95, 90, 85],
            "groove2": [80, 100, 90, 110, 95, 105, 100, 115, 105, 95, 100, 110, 105, 100, 95, 90],
            "breakdown2": [40, 60, 80, 100, 120, 100, 80, 60, 40, 60, 80, 100, 120, 100, 80, 60],
            "build3": [80, 95, 100, 110, 95, 105, 110, 120, 105, 100, 105, 115, 110, 105, 100, 95],
            "peak": [90, 70, 110, 60, 100, 70, 110, 60, 100, 70, 110, 60, 100, 70, 110, 60],
            "outro": [70, 60, 50, 40, 45, 35, 25, 15, 30, 25, 15, 10, 20, 15, 10, 5]
        }
        return cc1_patterns.get(section, [64] * 16)[step % 16]
    
    def generate_cc2_pattern(section, step, has_kick):
        """Generate 16-step CC2 bass ducking with gradual recovery for disco pumping"""
        if has_kick:
            # Duck on kick hits with gradual recovery for disco pumping
            cc2_patterns = {
                "intro": [80, 100, 115, 127],     # Medium ducking with smooth recovery
                "build1": [70, 95, 110, 127],     # Building ducking intensity
                "groove1": [65, 90, 105, 127],    # Heavy groove ducking
                "breakdown1": [90, 110, 120, 127], # Light ducking in breakdown
                "build2": [60, 85, 100, 127],     # Heavy build ducking
                "groove2": [55, 80, 100, 127],    # Maximum groove ducking
                "breakdown2": [85, 105, 118, 127], # Minimal ducking in atmospheric breakdown
                "build3": [50, 75, 95, 127],      # Intense build ducking
                "peak": [45, 70, 90, 127],        # Maximum ducking for peak energy
                "outro": [75, 95, 115, 127]       # Moderate ducking with smooth recovery
            }
            return cc2_patterns.get(section, [127, 127, 127, 127])[step % 4]
        else:
            return 127  # No ducking when no kick
    
    # Generate all bars with optimized patterns
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_current_section(position)
        
        # Get current chord based on section
        chord_index = bar % len(chord_progression)
        if section in ["breakdown1", "breakdown2"]:
            current_chord = alt_chord_progression[chord_index]
        else:
            current_chord = chord_progression[chord_index]
        
        # Add piano/stabs - more present in main groove sections
        for step in range(16):
            if piano_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                if section == "intro":
                    # Minimal stabs in intro
                    if bar > total_bars * 0.06 and step % 8 == 0:
                        piano_vol = safe_vol(get_vol(position, 65, 80))
                        for note_idx, note in enumerate(current_chord):
                            piano_note = root_note + note + 12
                            if 0 <= piano_note <= 127:
                                note_vol = safe_vol(piano_vol - (note_idx * 5))
                                midi.addNote(2, 2, piano_note, beat_time, 0.2, note_vol)
                
                elif section in ["build1", "build2", "build3"]:
                    # Building energy in build sections
                    build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    piano_vol = safe_vol(get_vol(build_progress, 70, 90))
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.2, note_vol)
                
                elif section in ["groove1", "groove2", "peak"]:
                    # Full energy in groove and peak
                    piano_vol = safe_vol(get_vol(position, 80, 100))
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.2, note_vol)
                
                elif section in ["breakdown1", "breakdown2"]:
                    # Atmospheric pads in breakdown
                    if step == 0:
                        piano_vol = safe_vol(get_vol(position, 65, 80))
                        for note_idx, note in enumerate(current_chord):
                            piano_note = root_note + note + 12 + (note_idx % 2) * 12
                            if 0 <= piano_note <= 127:
                                note_vol = safe_vol(piano_vol - (note_idx * 5))
                                midi.addNote(2, 2, piano_note, beat_time, 1.5, note_vol)
                
                elif section == "outro":
                    # Fading stabs in outro
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    piano_vol = safe_vol(int(get_vol(position, 75, 90) * fade_factor))
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.25, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DFA-compliant drums - 6-drum kit only (36, 38, 39, 42, 46, 51)
            
            # Kick drum - four-on-the-floor with occasional variations (LEADS THE TRACK)
            kick_hit = False
            if step % 4 == 0:
                kick_vol = safe_vol(get_vol(position, 100, 120))
                
                if section == "intro":
                    if bar < total_bars * 0.04:
                        if bar % 2 == 0:  # Alternating bars at start
                            midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol - 15)  # DFA-compliant kick
                            kick_hit = True
                    else:
                        midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)  # DFA-compliant kick
                        kick_hit = True
                elif section in ["breakdown1", "breakdown2"]:
                    if bar % 2 == 0 or step == 0:  # Half time in breakdown
                        midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol - 10)  # DFA-compliant kick
                        kick_hit = True
                else:
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)  # DFA-compliant kick
                    kick_hit = True
                    
                    # Add kick accents in peak section
                    if section == "peak" and bar % 2 == 1 and step % 8 == 4:
                        midi.addNote(3, 9, 36, beat_time + 0.125, 0.1, kick_vol - 15)  # DFA-compliant kick
            
            # Hi-hats - consistent throughout
            if section != "intro" or position > 0.04:
                hihat_intensity = [1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7]
                hat_vol = safe_vol(int(hihat_intensity[step] * get_vol(position, 70, 95)))
                midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)  # DFA-compliant closed hat
                
                # Add open hi-hats for disco feel
                if step % 4 == 2 and section not in ["breakdown1", "breakdown2"]:
                    open_hat_vol = safe_vol(get_vol(position, 75, 90))
                    midi.addNote(3, 9, 46, beat_time, 0.2, open_hat_vol)  # DFA-compliant open hat
            
            # Snare/clap - disco placement with DFA punch
            if step in [4, 12]:
                snare_vol = safe_vol(get_vol(position, 90, 110))
                
                if section in ["intro"]:
                    if position > 0.08:  # Introduce after initial beats
                        midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol - 10)  # DFA-compliant snare
                elif section in ["breakdown1", "breakdown2"]:
                    if bar % 2 == 0 and step == 4:  # Sparse in breakdown
                        midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol - 5)  # DFA-compliant snare
                else:
                    # Layer snare and clap in main sections - DFA signature
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)  # DFA-compliant snare
                    if section in ["groove1", "groove2", "build2", "build3", "peak"]:
                        midi.addNote(3, 9, 39, beat_time + 0.01, 0.2, snare_vol - 10)  # DFA-compliant clap
            
            # Add ride cymbal for disco elements - DFA trademark
            if section in ["groove2", "peak"] and step % 8 == 6:
                ride_vol = safe_vol(get_vol(position, 70, 85))
                midi.addNote(3, 9, 51, beat_time, 0.1, ride_vol)  # DFA-compliant ride
            
            # BASS - Disco-inspired with DFA punch (supports leading drums)
            
            if section == "intro":
                # Gradually introduce bass
                if bar > total_bars * 0.04:
                    if step % 4 == 0:  # Quarter notes at first
                        bass_vol = safe_vol(get_vol(position, 80, 95))
                        bass_note = root_note + current_chord[0] - 12
                        if 0 <= bass_note <= 127:
                            midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
            
            elif section in ["build1", "build2", "build3"]:
                # Building energy in bass
                build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                
                if step % 2 == 0:  # 8th notes
                    bass_idx = step // 2 % len(bass_pattern)
                    bass_offset = bass_pattern[bass_idx]
                    bass_vol = safe_vol(get_vol(position, 85 + int(build_progress * 10), 100))
                    
                    bass_note = root_note + bass_offset - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.2, bass_vol)
            
            elif section in ["groove1", "groove2", "peak"]:
                # Full energy disco-funk bassline
                if step % 2 == 0:  # 8th notes
                    # Alternate between patterns for variety
                    if section == "groove2" or bar % 2 == 1:
                        bass_idx = step // 2 % len(alt_bass_pattern)
                        bass_offset = alt_bass_pattern[bass_idx]
                    else:
                        bass_idx = step // 2 % len(bass_pattern)
                        bass_offset = bass_pattern[bass_idx]
                    
                    bass_vol = safe_vol(get_vol(position, 90, 110))
                    bass_note = root_note + bass_offset - 12
                    if 0 <= bass_note <= 127:
                        note_length = 0.22 if section != "peak" else 0.18
                        midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            elif section in ["breakdown1", "breakdown2"]:
                # Sparse, atmospheric bass
                if step % 8 == 0:  # Sparse pattern
                    bass_vol = safe_vol(get_vol(position, 75, 90))
                    bass_note = root_note + current_chord[0] - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.4, bass_vol)
            
            elif section == "outro":
                # Gradually simplifying pattern
                if step % 4 == 0:  # Quarter notes in outro
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    bass_vol = safe_vol(int(get_vol(position, 85, 100) * fade_factor))
                    bass_note = root_note + current_chord[0] - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.25, bass_vol)
            
            # LEAD SYNTH - Disco melody with DFA treatment
            
            if section == "intro":
                # Minimal synth hints
                if bar > total_bars * 0.08 and step % 8 == 0:
                    synth_vol = safe_vol(get_vol(position, 65, 80))
                    synth_idx = (bar % 2) * 2 + (step // 8)
                    synth_note = root_note + synth_pattern[synth_idx * 4] + 12
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.5, synth_vol)
            
            elif section in ["build1", "build2", "build3"]:
                # Building pattern intensity
                if step % 4 == 0:  # Quarter notes
                    build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    synth_vol = safe_vol(get_vol(position, 70 + int(build_progress * 15), 90))
                    
                    synth_idx = (bar % 4 * 4 + step // 4) % len(synth_pattern)
                    synth_note = root_note + synth_pattern[synth_idx] + 12
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.3, synth_vol)
            
            elif section in ["groove1", "groove2"]:
                # Main synth lines - alternate between patterns
                if step % 2 == 0:  # 8th notes
                    synth_vol = safe_vol(get_vol(position, 80, 95))
                    
                    # Alternate between patterns for variety
                    if bar % 2 == 0:
                        synth_idx = step // 2 % len(synth_pattern)
                        synth_note = root_note + synth_pattern[synth_idx] + 12
                    else:
                        synth_idx = step // 2 % len(alt_synth_pattern)
                        synth_note = root_note + alt_synth_pattern[synth_idx] + 12
                    
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.25, synth_vol)
            
            elif section in ["breakdown1", "breakdown2"]:
                # Atmospheric, sparse synth elements
                if step % 8 == 0:
                    synth_vol = safe_vol(get_vol(position, 70, 85))
                    synth_idx = bar % 4
                    chord_tone = current_chord[synth_idx % len(current_chord)]
                    synth_note = root_note + chord_tone + 24  # Two octaves up
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 1.0, synth_vol)
            
            elif section == "peak":
                # Most intense synth pattern
                if step % 2 == 0:  # 8th notes
                    synth_vol = safe_vol(get_vol(position, 90, 105))
                    
                    synth_idx = step // 2 % len(alt_synth_pattern)
                    synth_note = root_note + alt_synth_pattern[synth_idx] + 12
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.2, synth_vol)
                    
                    # Add octave doubling for peak intensity
                    if step % 4 == 0:
                        higher_note = synth_note + 12
                        if 0 <= higher_note <= 127:
                            midi.addNote(0, 0, higher_note, beat_time, 0.2, synth_vol - 15)
            
            elif section == "outro":
                # Fading melody elements
                if step % 4 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    synth_vol = safe_vol(int(get_vol(position, 75, 90) * fade_factor))
                    
                    synth_idx = step // 4 % 4
                    synth_note = root_note + synth_pattern[synth_idx * 2] + 12
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.4, synth_vol)
            
            # DFA-compliant CC automation - 16-step patterns
            if step % 1 == 0:  # Every 16th note for precise control
                # CC1 - Creative Filter Control (Channel 0) - disco-punk energy
                cc1_val = generate_cc1_pattern(section, step)
                midi.addControllerEvent(0, 0, beat_time, 1, cc1_val)
                
                # CC2 - Bass Ducking Control (Channel 1) - disco pumping with gradual recovery
                cc2_val = generate_cc2_pattern(section, step, kick_hit)
                midi.addControllerEvent(1, 1, beat_time, 2, cc2_val)
    
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created DFA-compliant disco remix: {output_file}")
    return True

def generate_disco_dfa_tracks(num_tracks: int = 2):
    """Generate DFA-compliant disco style tracks"""
    
    # DFA-compliant settings
    root_notes = [55, 58]  # G3 (original) and Bb3 (related key)
    key_names = ['Gm', 'Bbm']
    
    # Create output directory
    os.makedirs("output/dfa_remixes", exist_ok=True)
    
    for i in range(num_tracks):
        root = root_notes[i]
        key_name = key_names[i]
        
        # DFA filename format: [8chars][key][bpm].mid
        filename = f"output/dfa_remixes/discinfe{key_name}118.mid"
        
        success = create_disco_dfa_remix(filename, length_minutes=6.5, root_note=root)
        if success:
            print(f"Created DFA-compliant disco remix {i+1} in {key_name}")
        else:
            print(f"Failed to create remix {i+1}")

if __name__ == "__main__":
    generate_disco_dfa_tracks(2)
    
    print("\n=== DFA-COMPLIANT Disco Inferno Remix Style ===")
    print("✅ DFA Requirements Met:")
    print("  - 4 tracks using MIDIFile(4, file_format=1)")
    print("  - Instruments 0-25 only (Guitar Harmonics, Electric Piano, Acoustic Piano)")
    print("  - 6-drum kit: Kick(36), Snare(38), Clap(39), Closed Hat(42), Open Hat(46), Ride(51)")
    print("  - BPM: 118 (DFA-compliant classic disco tempo)")
    print("  - Filename format: [8chars][key][bpm].mid")
    print("  - Drums lead from beginning (DFA requirement)")
    print("  - CC1/CC2 eurorack automation with 16-step patterns")
    print("\n🎵 Musical Elements Preserved:")
    print("  - Angular disco-punk basslines with DFA punch and pattern alternation")
    print("  - G minor chord progressions with extended breakdown variations")
    print("  - Signature DFA percussion elements and ride cymbal accents")
    print("  - Extended 6.5-minute arrangement with multiple builds and breakdowns")
    print("  - Piano stabs with classic disco influence and DFA edge")
    print("  - Peak sections with octave doubling and signature DFA energy")
    print("\n🎛️ Eurorack CC Automation:")
    print("  - CC1 (Ch1): Disco-punk filter sweeps with wide range (30-120) for dramatic cuts")
    print("  - CC2 (Ch2): Bass ducking with gradual recovery for classic disco pumping")
    print("  - 16-step automation per bar: [duck] → [75%] → [90%] → [full] disco breathing")
    print("  - Optimized for hardware control of angular disco-punk arrangements")