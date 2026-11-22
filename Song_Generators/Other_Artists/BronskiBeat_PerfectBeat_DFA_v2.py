from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_perfect_beat_dfa_remix(output_file: str, length_minutes: float = 4.0, root_note: int = 53):
    """
    Create a DFA-compliant remix inspired by Bronski Beat's "Hit That Perfect Beat" 
    with Hi-NRG synth-pop energy and driving disco beats
    
    DFA Compliance:
    - 4 tracks using MIDIFile(4, file_format=1)
    - Instruments 0-25 only
    - 6-drum kit limitation (36, 38, 39, 42, 46, 51)
    - BPM restricted to 108, 118, or 128 (using 128 for Hi-NRG energy)
    - CC1/CC2 eurorack automation with 16-step patterns
    - DFA filename format: [8chars][key][bpm].mid
    - Bass OR drums must start from beginning
    """
    
    # DFA BPM restriction - using 128 BPM (perfect for Hi-NRG energy)
    tempo = 128
    
    # Create DFA-compliant MIDI file
    midi = MIDIFile(4, file_format=1)
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # DFA-compliant instrument mapping (0-25 range only)
    midi.addProgramChange(0, 0, 0, 11)    # Track 0: Music Box (Device ch 1) - melodic elements
    midi.addProgramChange(1, 1, 0, 4)     # Track 1: Electric Piano (Device ch 2) - stabs/bass
    midi.addProgramChange(2, 2, 0, 19)    # Track 2: Church Organ (Device ch 3) - high synth elements
    # Track 3: Drums use MIDI channel 9 (Device ch 10)
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    def safe_vol(vol):
        """Ensure volume is within valid MIDI range"""
        return max(0, min(127, int(vol)))
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position"""
        return int(start + (pos * (end - start)))
    
    # Bronski Beat chord progression (F minor key with Hi-NRG modifications)
    chord_progression = [
        [0, 3, 7],      # F minor (F, Ab, C)
        [0, 3, 7],      # F minor (F, Ab, C)
        [5, 8, 12],     # Bb minor (Bb, Db, F)
        [5, 8, 12]      # Bb minor (Bb, Db, F)
    ]
    
    # Extended chord progression with disco sophistication
    extended_progression = [
        [0, 3, 7, 10],    # Fm7 (F, Ab, C, Eb)
        [0, 3, 7, 10],    # Fm7 (F, Ab, C, Eb)
        [5, 8, 12, 15],   # Bbm7 (Bb, Db, F, Ab)
        [5, 8, 12, 15]    # Bbm7 (Bb, Db, F, Ab)
    ]
    
    # Melodic pattern inspired by the hook with Hi-NRG energy
    main_melody = [
        0, 3, 7, 10, 12, 10, 7, 3,
        0, 3, 7, 10, 12, 10, 7, 3
    ]
    
    # Alternative melodic pattern for variation
    alt_melody = [
        7, 10, 12, 15, 12, 10, 7, 10,
        12, 10, 7, 3, 0, 3, 7, 3
    ]
    
    # Bass pattern with Hi-NRG driving feel
    bass_pattern = [
        0, 0, 0, 0, 0, 0, 0, 0, 
        0, 0, 0, 0, 0, 0, 0, 0
    ]
    
    # Octave jumping bass pattern for intensity
    octave_bass_pattern = [
        0, 12, 0, 12, 0, 12, 0, 12,
        0, 12, 0, 12, 0, 12, 0, 12
    ]
    
    # Rhythm pattern for Hi-NRG stabs
    stab_pattern = [
        1, 0, 1, 0, 1, 0, 1, 0,
        1, 0, 1, 0, 1, 0, 1, 0
    ]
    
    # DFA song structure with proper bass/drums leading
    sections = {
        "intro": (0.0, 0.15),        # Drums and bass lead
        "verse1": (0.15, 0.30),      # First verse
        "chorus1": (0.30, 0.45),     # First chorus
        "break": (0.45, 0.55),       # Breakdown
        "verse2": (0.55, 0.70),      # Second verse
        "chorus2": (0.70, 0.90),     # Extended chorus
        "outro": (0.90, 1.0)         # Fade-out
    }
    
    def get_current_section(position):
        """Get current section based on position"""
        for section, (start, end) in sections.items():
            if start <= position < end:
                return section
        return "outro"
    
    # Pre-compute CC automation patterns for efficiency
    def generate_cc1_pattern(section, step):
        """Generate 16-step CC1 filter automation for Hi-NRG energy"""
        cc1_patterns = {
            "intro": [40, 50, 60, 55, 45, 55, 65, 60, 50, 45, 55, 65, 60, 55, 50, 45],
            "verse1": [60, 70, 60, 80, 70, 60, 70, 80, 70, 60, 70, 80, 70, 60, 70, 80],
            "chorus1": [80, 100, 90, 110, 95, 105, 100, 115, 105, 95, 100, 110, 105, 100, 95, 90],
            "break": [30, 50, 70, 90, 70, 50, 30, 10, 30, 50, 70, 90, 70, 50, 30, 10],
            "verse2": [65, 75, 65, 85, 75, 65, 75, 85, 75, 65, 75, 85, 75, 65, 75, 85],
            "chorus2": [85, 105, 95, 115, 100, 110, 105, 120, 110, 100, 105, 115, 110, 105, 100, 95],
            "outro": [70, 60, 50, 40, 45, 35, 25, 15, 30, 25, 15, 10, 20, 15, 10, 5]
        }
        return cc1_patterns.get(section, [64] * 16)[step % 16]
    
    def generate_cc2_pattern(section, step, has_kick):
        """Generate 16-step CC2 bass ducking for Hi-NRG pumping"""
        if has_kick:
            # Duck on kick hits - Hi-NRG style pumping
            cc2_patterns = {
                "intro": [85, 127, 127, 127],
                "verse1": [65, 127, 127, 127],
                "chorus1": [45, 127, 127, 127],
                "break": [95, 127, 127, 127],
                "verse2": [60, 127, 127, 127],
                "chorus2": [40, 127, 127, 127],
                "outro": [80, 127, 127, 127]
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
        
        # Use extended chords for breakdown and outro
        if section in ["break", "outro"]:
            current_chord = extended_progression[chord_idx]
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DFA-compliant drums - 6-drum kit only (36, 38, 39, 42, 46, 51)
            
            # Kick drum - four-on-the-floor Hi-NRG style (LEADS THE TRACK)
            kick_hit = False
            if step % 4 == 0:  # Quarter notes - Hi-NRG four-on-the-floor
                kick_vol = safe_vol(get_vol(position, 100, 115))
                
                if section == "intro" and position < 0.05:
                    # Start with just kick to establish the beat
                    kick_vol = safe_vol(get_vol(position * 10, 90, 110))
                elif section == "break" and position < 0.50:
                    # Reduced kicks in first half of break
                    if step == 0:  # Just downbeats
                        kick_vol -= 10
                    else:
                        continue
                
                # Add velocity variations for human feel
                velocity_var = random.randint(-5, 5)
                midi.addNote(3, 9, 36, beat_time, 0.15, kick_vol + velocity_var)  # DFA-compliant kick
                kick_hit = True
            
            # Hi-hats - 16th notes with Hi-NRG energy
            if section != "intro" or position > 0.05:
                # Alternating hi-hat velocities for groove
                if step % 2 == 0:
                    hat_vol = 90  # Strong beat
                else:
                    hat_vol = random.randint(50, 60)  # Weaker offbeat
                
                if section == "break" and position < 0.50:
                    # Reduced hi-hats in break
                    if step % 4 == 0:  # Just quarter notes
                        midi.addNote(3, 9, 42, beat_time, 0.05, hat_vol - 15)  # DFA-compliant closed hat
                else:
                    # Full 16th note pattern
                    midi.addNote(3, 9, 42, beat_time, 0.05, hat_vol)  # DFA-compliant closed hat
            
            # Snare/clap on beats 2 and 4 - Hi-NRG backbeat
            if step in [4, 12]:  # Beats 2 and 4
                snare_vol = safe_vol(get_vol(position, 95, 110))
                
                if section == "intro" and position < 0.08:
                    pass  # No snare in early intro
                elif section == "break" and position < 0.50:
                    # Reduced snare in break
                    if step == 4:  # Just beat 2
                        midi.addNote(3, 9, 38, beat_time, 0.15, snare_vol - 15)  # DFA-compliant snare
                else:
                    # Full snare + clap in main sections
                    midi.addNote(3, 9, 38, beat_time, 0.15, snare_vol)  # DFA-compliant snare
                    
                    # Add clap in chorus for Hi-NRG energy
                    if section in ["chorus1", "chorus2"]:
                        midi.addNote(3, 9, 39, beat_time + 0.01, 0.10, snare_vol - 10)  # DFA-compliant clap
            
            # Add open hi-hat accents
            if section in ["chorus1", "chorus2"] and step % 8 == 6:
                open_hat_vol = safe_vol(get_vol(position, 75, 90))
                midi.addNote(3, 9, 46, beat_time, 0.15, open_hat_vol)  # DFA-compliant open hat
            
            # Add ride cymbal for peak energy
            if section == "chorus2" and step % 8 == 3:
                ride_vol = safe_vol(get_vol(position, 70, 85))
                midi.addNote(3, 9, 51, beat_time, 0.1, ride_vol)  # DFA-compliant ride
            
            # MUSIC BOX (Track 0) - Main melodic elements
            if section == "intro":
                # Sparse elements building up
                if position > 0.05 and step % 8 == 0:  # Sparse notes
                    box_vol = safe_vol(get_vol(position * 4, 60, 80))
                    
                    note_idx = step // 8 % len(current_chord)
                    box_note = root_note + current_chord[note_idx] + 12
                    
                    if 0 <= box_note <= 127:
                        midi.addNote(0, 0, box_note, beat_time, 0.3, box_vol)
            
            elif section in ["verse1", "verse2"]:
                # Melodic pattern in verses
                if step % 2 == 0:  # 8th notes
                    box_vol = safe_vol(get_vol(position, 75, 90))
                    
                    melody_idx = step // 2 % len(main_melody)
                    melody_offset = main_melody[melody_idx]
                    
                    # Map to current chord
                    note_offset = min(current_chord, key=lambda x: abs(x - (melody_offset % 12)))
                    box_note = root_note + note_offset + (12 * (melody_offset // 12))
                    
                    if 0 <= box_note <= 127:
                        midi.addNote(0, 0, box_note, beat_time, 0.2, box_vol)
            
            elif section in ["chorus1", "chorus2"]:
                # More active pattern in chorus with alternating melodies
                if step % 2 == 0:  # 8th notes
                    box_vol = safe_vol(get_vol(position, 85, 100))
                    
                    if bar % 2 == 0:
                        melody_idx = step // 2 % len(main_melody)
                        melody_offset = main_melody[melody_idx]
                    else:
                        melody_idx = step // 2 % len(alt_melody)
                        melody_offset = alt_melody[melody_idx]
                    
                    # Map to current chord
                    note_offset = min(current_chord, key=lambda x: abs(x - (melody_offset % 12)))
                    box_note = root_note + note_offset + (12 * (melody_offset // 12))
                    
                    if 0 <= box_note <= 127:
                        midi.addNote(0, 0, box_note, beat_time, 0.15, box_vol)
            
            elif section == "break":
                # Sparser pattern in breakdown
                if step % 4 == 0:  # Quarter notes
                    box_vol = safe_vol(get_vol(position, 70, 85))
                    
                    note_idx = (bar % 2) * 2 + (step // 4)
                    box_note = root_note + current_chord[note_idx % len(current_chord)] + 12
                    
                    if 0 <= box_note <= 127:
                        midi.addNote(0, 0, box_note, beat_time, 0.35, box_vol)
            
            elif section == "outro":
                # Fading melodic elements
                if step % 2 == 0:  # 8th notes
                    fade_factor = 1.0 - ((position - 0.90) / 0.10)
                    box_vol = safe_vol(int(get_vol(position, 70, 85) * fade_factor))
                    
                    melody_idx = step // 2 % len(main_melody)
                    box_note = root_note + main_melody[melody_idx % len(main_melody)] + 12
                    
                    if 0 <= box_note <= 127:
                        midi.addNote(0, 0, box_note, beat_time, 0.2, box_vol)
            
            # ELECTRIC PIANO (Track 1) - Rhythmic stabs and bass
            
            # Hi-NRG stabs
            if stab_pattern[step] == 1:
                if section in ["verse1", "verse2", "chorus1", "chorus2"]:
                    # Main stab pattern
                    piano_vol = safe_vol(get_vol(position, 75, 90))
                    
                    # Use root and fifth for cleaner Hi-NRG sound
                    for note_idx in [0, 2]:
                        if note_idx < len(current_chord):
                            piano_note = root_note + current_chord[note_idx]
                            if 0 <= piano_note <= 127:
                                note_vol = safe_vol(piano_vol - (note_idx * 5))
                                midi.addNote(1, 1, piano_note, beat_time, 0.12, note_vol)
                
                elif section == "break" and step % 4 == 0:  # Sparser in break
                    piano_vol = safe_vol(get_vol(position, 65, 80))
                    
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(1, 1, piano_note, beat_time, 0.3, note_vol)
                
                elif section == "intro" and position > 0.10:
                    # Build up in intro
                    piano_vol = safe_vol(get_vol((position - 0.10) * 5, 60, 75))
                    
                    piano_note = root_note + current_chord[0]
                    if 0 <= piano_note <= 127:
                        midi.addNote(1, 1, piano_note, beat_time, 0.15, piano_vol)
                
                elif section == "outro":
                    # Fading stabs
                    fade_factor = 1.0 - ((position - 0.90) / 0.10)
                    piano_vol = safe_vol(int(get_vol(position, 70, 85) * fade_factor))
                    
                    for note_idx, note in enumerate(current_chord[:2]):
                        piano_note = root_note + note
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(1, 1, piano_note, beat_time, 0.15, note_vol)
            
            # DRIVING BASS - Hi-NRG style (supports the leading drums)
            
            if section == "intro":
                # Simple bass from the beginning
                if step % 4 == 0:  # Quarter notes
                    bass_vol = safe_vol(get_vol(position * 2 + 0.5, 80, 95))
                    bass_note = root_note + current_chord[0] - 12
                    
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
            
            elif section in ["verse1", "verse2"]:
                # Driving 16th note bass pattern
                bass_vol = safe_vol(get_vol(position, 85, 100))
                
                bass_offset = bass_pattern[step]
                bass_note = root_note + current_chord[0] + bass_offset - 12
                
                if 0 <= bass_note <= 127:
                    # Very short notes for Hi-NRG feel
                    midi.addNote(1, 1, bass_note, beat_time, 0.12, bass_vol)
            
            elif section in ["chorus1", "chorus2"]:
                # Octave jumping bass in chorus
                if step % 2 == 0:  # 8th notes
                    bass_vol = safe_vol(get_vol(position, 90, 105))
                    
                    bass_idx = step // 2 % len(octave_bass_pattern)
                    octave_offset = octave_bass_pattern[bass_idx]
                    
                    bass_note = root_note + current_chord[0] + (octave_offset - 12)
                    
                    if 0 <= bass_note <= 127:
                        # Short notes for maximum energy
                        midi.addNote(1, 1, bass_note, beat_time, 0.12, bass_vol)
            
            elif section == "break":
                # Sparser bass in breakdown
                if step % 4 == 0:  # Quarter notes
                    bass_vol = safe_vol(get_vol(position, 75, 90))
                    bass_note = root_note + current_chord[0] - 12
                    
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.35, bass_vol)
            
            elif section == "outro":
                # Fading bass pattern
                if step % 2 == 0:  # 8th notes
                    fade_factor = 1.0 - ((position - 0.90) / 0.10)
                    bass_vol = safe_vol(int(get_vol(position, 85, 100) * fade_factor))
                    
                    bass_note = root_note + current_chord[0] - 12
                    
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.15, bass_vol)
            
            # CHURCH ORGAN (Track 2) - High synth elements
            if section in ["chorus1", "chorus2"]:
                # High energy synth line in chorus
                if step % 4 == 0:  # Quarter notes
                    synth_vol = safe_vol(get_vol(position, 80, 95))
                    
                    melody_idx = step // 4 % 4
                    synth_note = root_note + main_melody[melody_idx * 4] + 24  # 2 octaves up
                    
                    if 0 <= synth_note <= 127:
                        midi.addNote(2, 2, synth_note, beat_time, 0.3, synth_vol)
            
            elif section in ["verse2"] and step % 8 == 0:
                # Occasional high synth accents
                synth_vol = safe_vol(get_vol(position, 75, 90))
                
                synth_note = root_note + current_chord[step // 8 % len(current_chord)] + 24
                
                if 0 <= synth_note <= 127:
                    midi.addNote(2, 2, synth_note, beat_time, 0.4, synth_vol)
            
            elif section == "break" and step % 8 == 0:
                # Atmospheric high notes
                synth_vol = safe_vol(get_vol(position, 70, 85))
                
                chord_idx = step // 8 % len(current_chord)
                synth_note = root_note + current_chord[chord_idx] + 24
                
                if 0 <= synth_note <= 127:
                    midi.addNote(2, 2, synth_note, beat_time, 0.8, synth_vol)
            
            # DFA-compliant CC automation - 16-step patterns
            if step % 1 == 0:  # Every 16th note for precise control
                # CC1 - Creative Filter Control (Channel 0) - Hi-NRG energy sweeps
                cc1_val = generate_cc1_pattern(section, step)
                midi.addControllerEvent(0, 0, beat_time, 1, cc1_val)
                
                # CC2 - Bass Ducking Control (Channel 1) - Hi-NRG pumping
                cc2_val = generate_cc2_pattern(section, step, kick_hit)
                midi.addControllerEvent(1, 1, beat_time, 2, cc2_val)
    
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created DFA-compliant Bronski Beat Hi-NRG remix: {output_file}")
    return True

def generate_perfect_beat_dfa_tracks(num_tracks: int = 2):
    """Generate DFA-compliant Bronski Beat Hi-NRG style tracks"""
    
    # DFA-compliant settings
    root_notes = [53, 56]  # F3 (original) and Ab3 (related key)
    key_names = ['Fm', 'Abm']
    
    # Create output directory
    os.makedirs("output/dfa_remixes", exist_ok=True)
    
    for i in range(num_tracks):
        root = root_notes[i]
        key_name = key_names[i]
        
        # DFA filename format: [8chars][key][bpm].mid
        filename = f"output/dfa_remixes/perfbeat{key_name}128.mid"
        
        success = create_perfect_beat_dfa_remix(filename, length_minutes=4.0, root_note=root)
        if success:
            print(f"Created DFA-compliant Bronski Beat Hi-NRG remix {i+1} in {key_name}")
        else:
            print(f"Failed to create remix {i+1}")

if __name__ == "__main__":
    generate_perfect_beat_dfa_tracks(2)
    
    print("\n=== DFA-COMPLIANT Bronski Beat Hi-NRG Remix Style ===")
    print("✅ DFA Requirements Met:")
    print("  - 4 tracks using MIDIFile(4, file_format=1)")
    print("  - Instruments 0-25 only (Music Box, Electric Piano, Church Organ)")
    print("  - 6-drum kit: Kick(36), Snare(38), Clap(39), Closed Hat(42), Open Hat(46), Ride(51)")
    print("  - BPM: 128 (DFA-compliant Hi-NRG energy)")
    print("  - Filename format: [8chars][key][bpm].mid")
    print("  - Drums lead from beginning (DFA requirement)")
    print("  - CC1/CC2 eurorack automation with 16-step patterns")
    print("\n🎵 Musical Elements Preserved:")
    print("  - Hi-NRG synth-pop melodies with alternating patterns")
    print("  - Four-on-the-floor disco beat with 16th note hi-hats")
    print("  - Driving synth bass with octave jumps in chorus")
    print("  - Rhythmic stabs and high synth accents")
    print("  - F minor chord progressions with extended variations")
    print("  - Dynamic section arrangements with breakdown/build")
    print("\n🎛️ Eurorack CC Automation:")
    print("  - CC1 (Ch1): Hi-NRG filter sweeps with peak energy in chorus")
    print("  - CC2 (Ch2): Classic disco bass ducking for pumping effect")
    print("  - 16-step automation per bar optimized for dance floor control")