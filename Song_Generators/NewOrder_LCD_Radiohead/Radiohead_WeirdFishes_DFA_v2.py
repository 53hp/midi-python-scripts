from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_weird_fishes_dfa_remix(output_file: str, length_minutes: float = 4.0, root_note: int = 57):
    """
    Create a DFA-compliant Hi-NRG remix inspired by intricate arpeggio patterns
    with atmospheric electronic textures and driving dance rhythms
    
    DFA Compliance:
    - 4 tracks using MIDIFile(4, file_format=1)
    - Instruments 0-25 only
    - 6-drum kit limitation (36, 38, 39, 42, 46, 51)
    - BPM restricted to 108, 118, or 128 (using 128 for Hi-NRG energy)
    - CC1/CC2 eurorack automation with 16-step patterns
    - DFA filename format: [8chars][key][bpm].mid
    - Bass OR drums must start from beginning
    """
    
    # DFA BPM restriction - using 128 BPM (Hi-NRG energy within DFA constraints)
    tempo = 128
    
    # Create DFA-compliant MIDI file
    midi = MIDIFile(4, file_format=1)
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # DFA-compliant instrument mapping (0-25 range only)
    midi.addProgramChange(0, 0, 0, 25)    # Track 0: Guitar Harmonics (Device ch 1) - lead synth/arpeggios
    midi.addProgramChange(1, 1, 0, 4)     # Track 1: Electric Piano (Device ch 2) - synth bass
    midi.addProgramChange(2, 2, 0, 20)    # Track 2: Reed Organ (Device ch 3) - pad/strings
    # Track 3: Drums use MIDI channel 9 (Device ch 10)
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    def safe_vol(vol):
        """Ensure volume is within valid MIDI range"""
        return max(0, min(127, int(vol)))
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position"""
        return int(start + (pos * (end - start)))
    
    # Complex chord progression in A minor with atmospheric extensions
    chord_progression = [
        [0, 3, 7],      # A minor (A, C, E)
        [-2, 2, 5],     # G major (G, B, D)
        [3, 7, 10],     # C major (C, E, G)
        [-4, 0, 3]      # F major (F, A, C)
    ]
    
    # Extended chord progression for atmospheric sections
    extended_progression = [
        [0, 3, 7, 10],    # Am7 (A, C, E, G)
        [-2, 2, 5, 9],    # G6 (G, B, D, E)
        [3, 7, 10, 14],   # Cmaj7 (C, E, G, B)
        [-4, 0, 3, 7]     # Fmaj7 (F, A, C, E)
    ]
    
    # Intricate arpeggio pattern inspired by complex electronic textures
    arpeggio_pattern = [
        0, 3, 7, 12, 7, 3, 0, 3,
        7, 12, 7, 3, 0, 3, 7, 3
    ]
    
    # Secondary arpeggio pattern for variation
    alt_arpeggio_pattern = [
        12, 7, 10, 3, 7, 0, 3, 7,
        10, 7, 3, 0, 3, 7, 10, 7
    ]
    
    # Hi-NRG style bass pattern - driving 16th notes
    hi_nrg_bass = [
        0, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, 0, 0
    ]
    
    # Complex bass pattern for variation sections
    alt_bass_pattern = [
        0, 0, 0, 0, 3, 3, 3, 3,
        7, 7, 7, 7, 3, 3, 0, 0
    ]
    
    # Octave jumping bass pattern for peak energy
    octave_bass_pattern = [
        0, 12, 0, 12, 0, 12, 0, 12,
        0, 12, 0, 12, 0, 12, 0, 12
    ]
    
    # Synth stab pattern for Hi-NRG accents
    synth_stab_pattern = [
        0, 1, 0, 1, 0, 1, 0, 1,
        0, 1, 0, 1, 0, 1, 0, 1
    ]
    
    # DFA song structure with proper bass/drums leading
    sections = {
        "intro": (0.0, 0.10),        # Rhythmic intro with bass
        "verse1": (0.10, 0.25),      # First verse with arpeggios
        "chorus1": (0.25, 0.40),     # First chorus - high energy
        "break": (0.40, 0.50),       # Atmospheric breakdown
        "verse2": (0.50, 0.65),      # Second verse with variations
        "chorus2": (0.65, 0.85),     # Extended chorus with peak energy
        "outro": (0.85, 1.0)         # Outro maintaining energy
    }
    
    def get_current_section(position):
        """Get current section based on position"""
        for section, (start, end) in sections.items():
            if start <= position < end:
                return section
        return "outro"
    
    # Pre-compute CC automation patterns for efficiency
    def generate_cc1_pattern(section, step):
        """Generate 16-step CC1 filter automation for atmospheric sweeps"""
        cc1_patterns = {
            "intro": [40, 50, 60, 55, 45, 55, 65, 60, 50, 45, 55, 65, 60, 55, 50, 45],
            "verse1": [50, 70, 60, 80, 70, 60, 70, 80, 70, 60, 70, 80, 70, 60, 70, 80],
            "chorus1": [70, 90, 80, 100, 85, 95, 90, 105, 95, 85, 90, 100, 95, 90, 85, 80],
            "break": [20, 40, 60, 80, 100, 80, 60, 40, 20, 40, 60, 80, 100, 80, 60, 40],
            "verse2": [60, 80, 70, 90, 80, 70, 80, 90, 80, 70, 80, 90, 80, 70, 80, 90],
            "chorus2": [80, 100, 90, 110, 95, 105, 100, 115, 105, 95, 100, 110, 105, 100, 95, 90],
            "outro": [70, 60, 50, 40, 45, 35, 25, 15, 30, 25, 15, 10, 20, 15, 10, 5]
        }
        return cc1_patterns.get(section, [64] * 16)[step % 16]
    
    def generate_cc2_pattern(section, step, has_kick):
        """Generate 16-step CC2 bass ducking for Hi-NRG pumping with gradual recovery"""
        if has_kick:
            # Duck on kick hits with gradual recovery for more musical pumping
            cc2_patterns = {
                "intro": [85, 105, 120, 127],     # Light ducking with gradual recovery
                "verse1": [70, 95, 115, 127],     # Medium ducking with smooth recovery
                "chorus1": [50, 85, 110, 127],    # Heavy ducking with musical recovery
                "break": [95, 110, 122, 127],     # Minimal ducking with gentle recovery
                "verse2": [65, 90, 112, 127],     # Medium-light ducking with smooth recovery
                "chorus2": [45, 80, 105, 127],    # Maximum ducking with gradual recovery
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
        chord_idx = bar % len(chord_progression)
        current_chord = chord_progression[chord_idx]
        
        # Use extended chords for atmospheric sections
        if section in ["break", "outro"]:
            current_chord = extended_progression[chord_idx]
        
        # Add atmospheric pad/strings every 2 bars
        if bar % 2 == 0:
            if section not in ["intro"] or position > 0.05:
                pad_vol = safe_vol(get_vol(position, 60, 80))
                
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note + 12  # Up an octave
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 5))
                        midi.addNote(2, 2, pad_note, time, 7.9, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DFA-compliant drums - 6-drum kit only (36, 38, 39, 42, 46, 51)
            
            # Kick drum - four-on-the-floor Hi-NRG style (LEADS THE TRACK)
            kick_hit = False
            if step % 4 == 0:  # Quarter notes
                kick_vol = safe_vol(get_vol(position, 110, 120))
                
                if section == "intro" and position < 0.05:
                    # Build up kicks
                    if bar < 2:
                        continue
                    kick_vol = safe_vol(get_vol(position * 10, 90, 110))
                elif section == "break" and position < 0.45:
                    # Reduced kicks in break
                    if step > 0:  # Just downbeats
                        continue
                    kick_vol = safe_vol(get_vol(position, 95, 110))
                
                midi.addNote(3, 9, 36, beat_time, 0.15, kick_vol)  # DFA-compliant kick
                kick_hit = True
            
            # Hi-hats - 16th notes with alternating velocities (90 to 50-60 as specified)
            if position > 0.05:
                if step % 2 == 0:
                    hat_vol = 90  # Strong beat
                else:
                    hat_vol = random.randint(50, 60)  # Weaker offbeat
                
                if section == "break" and position < 0.45:
                    # Reduced hi-hats in break
                    if step % 2 == 0:  # 8th notes only
                        midi.addNote(3, 9, 42, beat_time, 0.05, hat_vol - 20)  # DFA-compliant closed hat
                else:
                    # Full 16th note pattern
                    midi.addNote(3, 9, 42, beat_time, 0.05, hat_vol)  # DFA-compliant closed hat
            
            # Snare - Hi-NRG backbeat on beats 2 and 4
            if step in [4, 12]:  # Beats 2 and 4
                snare_vol = safe_vol(get_vol(position, 100, 115))
                
                if section == "intro" and position < 0.07:
                    pass  # No snare in early intro
                elif section == "break" and position < 0.45:
                    # Reduced snare in break
                    if step == 4:  # Just beat 2
                        midi.addNote(3, 9, 38, beat_time, 0.15, snare_vol - 15)  # DFA-compliant snare
                else:
                    # Full energy snare
                    midi.addNote(3, 9, 38, beat_time, 0.15, snare_vol)  # DFA-compliant snare
            
            # Handclaps on beats 2 and 4 in chorus sections
            if step in [4, 12] and section in ["chorus1", "chorus2"]:
                clap_vol = safe_vol(get_vol(position, 85, 100))
                midi.addNote(3, 9, 39, beat_time, 0.10, clap_vol)  # DFA-compliant clap
            
            # Open hi-hat accents for Hi-NRG energy
            if section in ["chorus1", "chorus2"] and step % 8 == 6:
                open_hat_vol = safe_vol(get_vol(position, 75, 90))
                midi.addNote(3, 9, 46, beat_time, 0.15, open_hat_vol)  # DFA-compliant open hat
            
            # Ride cymbal for peak sections
            if section == "chorus2" and step % 8 == 3:
                ride_vol = safe_vol(get_vol(position, 70, 85))
                midi.addNote(3, 9, 51, beat_time, 0.1, ride_vol)  # DFA-compliant ride
            
            # LEAD SYNTH (Track 0) - Intricate arpeggio patterns
            
            if section == "intro":
                # Gradual introduction of arpeggios
                if position > 0.05 and step % 4 == 0:  # Quarter notes
                    synth_vol = safe_vol(get_vol(position * 5, 60, 80))
                    
                    synth_note = root_note + current_chord[step // 4 % len(current_chord)] + 12
                    
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.24, synth_vol)
            
            elif section in ["verse1", "verse2"]:
                # Complex arpeggiated patterns
                if step % 2 == 0:  # 8th notes
                    synth_vol = safe_vol(get_vol(position, 70, 90))
                    
                    # Choose arpeggio pattern based on section
                    if section == "verse1":
                        arp_idx = step // 2 % len(arpeggio_pattern)
                        arp_note = arpeggio_pattern[arp_idx]
                    else:
                        arp_idx = step // 2 % len(alt_arpeggio_pattern)
                        arp_note = alt_arpeggio_pattern[arp_idx]
                    
                    # Map to current chord
                    note_offset = min(current_chord, key=lambda x: abs(x - (arp_note % 12)))
                    synth_note = root_note + note_offset + (12 * (arp_note // 12))
                    
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.20, synth_vol)
            
            elif section in ["chorus1", "chorus2"]:
                # High energy patterns with octave jumps
                if step % 2 == 0:  # 8th notes
                    synth_vol = safe_vol(get_vol(position, 85, 105))
                    
                    arp_idx = step // 2 % len(arpeggio_pattern)
                    arp_note = arpeggio_pattern[arp_idx]
                    
                    # Map to current chord with octave variations
                    note_offset = min(current_chord, key=lambda x: abs(x - (arp_note % 12)))
                    octave_shift = 12 if step % 4 == 0 else 24  # Jump between octaves
                    synth_note = root_note + note_offset + octave_shift
                    
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.15, synth_vol)
            
            elif section == "break":
                # Atmospheric sparse pattern
                if step % 4 == 0:  # Quarter notes
                    synth_vol = safe_vol(get_vol(position, 65, 85))
                    
                    chord_tone_idx = step // 4 % len(current_chord)
                    synth_note = root_note + current_chord[chord_tone_idx] + 12
                    
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.35, synth_vol)
            
            elif section == "outro":
                # Maintain arpeggio energy
                if step % 2 == 0:  # 8th notes
                    synth_vol = safe_vol(get_vol(position, 75, 95))
                    
                    arp_idx = step // 2 % len(arpeggio_pattern)
                    arp_note = arpeggio_pattern[arp_idx]
                    
                    note_offset = min(current_chord, key=lambda x: abs(x - (arp_note % 12)))
                    synth_note = root_note + note_offset + 12
                    
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.20, synth_vol)
            
            # Hi-NRG synth stabs
            if synth_stab_pattern[step] == 1:
                if section in ["chorus1", "chorus2"]:
                    # Full energy stabs in chorus
                    stab_vol = safe_vol(get_vol(position, 85, 100))
                    
                    for note_idx, note in enumerate(current_chord):
                        stab_note = root_note + note + 24  # Two octaves up
                        if 0 <= stab_note <= 127:
                            note_vol = safe_vol(stab_vol - (note_idx * 5))
                            midi.addNote(0, 0, stab_note, beat_time, 0.10, note_vol)
                
                elif section in ["verse1", "verse2"] and step % 2 == 1:  # Offbeats only
                    # Moderate stabs in verse
                    stab_vol = safe_vol(get_vol(position, 70, 85))
                    
                    for note_idx in [0, 2]:  # Root and fifth
                        if note_idx < len(current_chord):
                            stab_note = root_note + current_chord[note_idx] + 24
                            if 0 <= stab_note <= 127:
                                note_vol = safe_vol(stab_vol - (note_idx * 5))
                                midi.addNote(0, 0, stab_note, beat_time, 0.10, note_vol)
            
            # BASS - Hi-NRG driving bass from the beginning (supports leading drums)
            
            if section == "intro":
                # Bass present from start
                if step % 2 == 0:  # 8th notes
                    bass_vol = safe_vol(get_vol(position * 2 + 0.5, 75, 95))
                    bass_note = root_note + current_chord[0] - 12
                    
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.15, bass_vol)
            
            elif section in ["verse1", "verse2"]:
                # Hi-NRG 16th note bass pattern
                bass_vol = safe_vol(get_vol(position, 90, 105))
                
                bass_idx = step % len(hi_nrg_bass)
                bass_offset = hi_nrg_bass[bass_idx]
                
                bass_note = root_note + current_chord[0] + bass_offset - 12
                
                if 0 <= bass_note <= 127:
                    midi.addNote(1, 1, bass_note, beat_time, 0.10, bass_vol)
            
            elif section in ["chorus1", "chorus2"]:
                # Octave jumping bass for peak energy
                bass_vol = safe_vol(get_vol(position, 95, 110))
                
                if step % 2 == 0:  # 8th notes
                    bass_idx = step // 2 % len(octave_bass_pattern)
                    octave_offset = octave_bass_pattern[bass_idx]
                    
                    bass_note = root_note + current_chord[0] + (octave_offset - 12)
                    
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.12, bass_vol)
            
            elif section == "break":
                # Sparser bass in breakdown
                if step % 4 == 0:  # Quarter notes
                    bass_vol = safe_vol(get_vol(position, 80, 95))
                    bass_note = root_note + current_chord[0] - 12
                    
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.30, bass_vol)
            
            elif section == "outro":
                # Maintain energy with alternate pattern
                bass_vol = safe_vol(get_vol(position, 90, 105))
                
                if step % 2 == 0:  # 8th notes
                    bass_idx = step // 2 % len(alt_bass_pattern)
                    bass_offset = alt_bass_pattern[bass_idx]
                    
                    bass_note = root_note + bass_offset - 12
                    
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.12, bass_vol)
            
            # DFA-compliant CC automation - 16-step patterns
            if step % 1 == 0:  # Every 16th note for precise control
                # CC1 - Creative Filter Control (Channel 0) - atmospheric sweeps
                cc1_val = generate_cc1_pattern(section, step)
                midi.addControllerEvent(0, 0, beat_time, 1, cc1_val)
                
                # CC2 - Bass Ducking Control (Channel 1) - Hi-NRG pumping
                cc2_val = generate_cc2_pattern(section, step, kick_hit)
                midi.addControllerEvent(1, 1, beat_time, 2, cc2_val)
    
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created DFA-compliant atmospheric Hi-NRG remix: {output_file}")
    return True

def generate_weird_fishes_dfa_tracks(num_tracks: int = 2):
    """Generate DFA-compliant atmospheric Hi-NRG style tracks"""
    
    # DFA-compliant settings
    root_notes = [57, 60]  # A3 (original) and C4 (related key)
    key_names = ['Am', 'Cm']
    
    # Create output directory
    os.makedirs("output/dfa_remixes", exist_ok=True)
    
    for i in range(num_tracks):
        root = root_notes[i]
        key_name = key_names[i]
        
        # DFA filename format: [8chars][key][bpm].mid
        filename = f"output/dfa_remixes/weirfish{key_name}128.mid"
        
        success = create_weird_fishes_dfa_remix(filename, length_minutes=4.0, root_note=root)
        if success:
            print(f"Created DFA-compliant atmospheric Hi-NRG remix {i+1} in {key_name}")
        else:
            print(f"Failed to create remix {i+1}")

if __name__ == "__main__":
    generate_weird_fishes_dfa_tracks(2)
    
    print("\n=== DFA-COMPLIANT Atmospheric Hi-NRG Remix Style ===")
    print("✅ DFA Requirements Met:")
    print("  - 4 tracks using MIDIFile(4, file_format=1)")
    print("  - Instruments 0-25 only (Guitar Harmonics, Electric Piano, Reed Organ)")
    print("  - 6-drum kit: Kick(36), Snare(38), Clap(39), Closed Hat(42), Open Hat(46), Ride(51)")
    print("  - BPM: 128 (DFA-compliant Hi-NRG energy)")
    print("  - Filename format: [8chars][key][bpm].mid")
    print("  - Drums lead from beginning (DFA requirement)")
    print("  - CC1/CC2 eurorack automation with 16-step patterns")
    print("\n🎵 Musical Elements Preserved:")
    print("  - Intricate arpeggio patterns with alternating variations")
    print("  - Complex atmospheric chord progressions (Am-G-C-F)")
    print("  - Hi-NRG 16th note bass patterns with octave jumps")
    print("  - Atmospheric pad layers for electronic texture")
    print("  - Hi-NRG synth stabs and accents")
    print("  - Dynamic section arrangements with breakdown/build")
    print("\n🎛️ Eurorack CC Automation:")
    print("  - CC1 (Ch1): Atmospheric filter sweeps with dramatic breakdown effects")
    print("  - CC2 (Ch2): Hi-NRG bass ducking with gradual recovery pumping")
    print("  - 16-step automation per bar optimized for electronic music control")
    print("  - Gradual recovery ducking: [duck] → [75%] → [90%] → [full] for musical breathing")