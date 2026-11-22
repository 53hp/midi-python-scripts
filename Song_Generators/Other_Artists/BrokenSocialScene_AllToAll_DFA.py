from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_all_to_all_dfa_remix(output_file: str, length_minutes: float = 4.0, root_note: int = 59):
    """
    Create a DFA-compliant remix inspired by Broken Social Scene's atmospheric indie sound
    
    DFA Compliance:
    - 4 tracks using MIDIFile(4, file_format=1)
    - Instruments 0-25 only
    - 6-drum kit limitation (36, 38, 39, 42, 46, 51)
    - BPM restricted to 108, 118, or 128 (using 118)
    - CC1/CC2 eurorack automation with 16-step patterns
    - DFA filename format: [8chars][key][bpm].mid
    - Bass OR drums must start from beginning
    """
    
    # DFA BPM restriction - using 118 BPM (close to original and DFA-compliant)
    tempo = 118
    
    # Create DFA-compliant MIDI file
    midi = MIDIFile(4, file_format=1)
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # DFA-compliant instrument mapping (0-25 range only)
    midi.addProgramChange(0, 0, 0, 4)     # Track 0: Electric Piano (Device ch 1) - atmospheric pads/leads
    midi.addProgramChange(1, 1, 0, 19)    # Track 1: Church Organ (Device ch 2) - bass/low-end  
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Acoustic Piano (Device ch 3) - arp patterns
    # Track 3: Drums use MIDI channel 9 (Device ch 10)
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    def safe_vol(vol):
        """Ensure volume is within valid MIDI range"""
        return max(0, min(127, int(vol)))
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position"""
        return int(start + (pos * (end - start)))
    
    # Broken Social Scene chord progression (approximated in B minor)
    chord_progression = [
        [0, 3, 7],      # Bm (B, D, F#)
        [-2, 2, 5],     # A major (A, C#, E) 
        [-4, 0, 3],     # G major (G, B, D)
        [-5, -1, 2]     # F# major (F#, A#, C#)
    ]
    
    # Extended chord progression with added color tones for atmospheric sections
    ext_chord_progression = [
        [0, 3, 7, 10],      # Bm7 (B, D, F#, A)
        [-2, 2, 5, 9],      # A7 (A, C#, E, G)
        [-4, 0, 3, 7],      # G major 7 (G, B, D, F#)
        [-5, -1, 2, 6]      # F# major 7 (F#, A#, C#, E#)
    ]
    
    # Main arpeggio pattern - signature Broken Social Scene style
    arp_pattern = [
        0, 7, 3, 7, 0, 7, 3, 10,
        0, 7, 3, 7, 0, 7, 3, 0
    ]
    
    # Secondary pattern for development sections
    secondary_pattern = [
        7, 10, 12, 10, 7, 3, 0, -5,
        7, 3, 0, -2, 0, 3, 7, 10
    ]
    
    # Bass pattern - driving indie rock foundation with DFA disco-punk edge
    bass_pattern = [
        0, 0, -999, 0, 0, -999, 0, 0,
        -999, 0, 0, -999, 0, 0, -999, 0
    ]
    
    # DFA song structure (bass leads from beginning per requirements)
    sections = {
        "intro": (0.0, 0.15),        # Atmospheric intro with bass
        "build": (0.15, 0.25),       # Building elements
        "verse1": (0.25, 0.40),      # First verse
        "chorus1": (0.40, 0.55),     # First chorus
        "verse2": (0.55, 0.70),      # Second verse
        "chorus2": (0.70, 0.85),     # Second chorus
        "outro": (0.85, 1.0)         # Gradual fade out
    }
    
    def get_current_section(position):
        """Get current section based on position"""
        for section, (start, end) in sections.items():
            if start <= position < end:
                return section
        return "outro"
    
    # Pre-compute CC automation patterns for efficiency
    def generate_cc1_pattern(section, step):
        """Generate 16-step CC1 filter automation pattern for atmospheric sweeps"""
        cc1_patterns = {
            "intro": [20, 30, 40, 35, 25, 35, 45, 40, 30, 25, 35, 45, 40, 35, 30, 25],
            "build": [40, 55, 70, 60, 45, 60, 75, 65, 50, 65, 80, 70, 55, 70, 65, 55],
            "verse1": [50, 60, 50, 70, 60, 50, 60, 70, 60, 50, 60, 70, 60, 50, 60, 70],
            "chorus1": [60, 80, 70, 90, 75, 85, 80, 95, 85, 75, 80, 90, 85, 80, 75, 70],
            "verse2": [55, 65, 55, 75, 65, 55, 65, 75, 65, 55, 65, 75, 65, 55, 65, 75],
            "chorus2": [70, 90, 80, 100, 85, 95, 90, 105, 95, 85, 90, 100, 95, 90, 85, 80],
            "outro": [50, 40, 30, 20, 35, 25, 15, 10, 20, 15, 10, 5, 15, 10, 5, 0]
        }
        return cc1_patterns.get(section, [64] * 16)[step % 16]
    
    def generate_cc2_pattern(section, step, has_kick):
        """Generate 16-step CC2 bass ducking automation pattern"""
        if has_kick:
            # Duck on kick hits - DFA-style pumping
            cc2_patterns = {
                "intro": [95, 127, 127, 127],
                "build": [80, 127, 127, 127],
                "verse1": [70, 127, 127, 127],
                "chorus1": [50, 127, 127, 127],
                "verse2": [65, 127, 127, 127],
                "chorus2": [40, 127, 127, 127],
                "outro": [90, 127, 127, 127]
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
        if section in ["chorus1", "chorus2"]:
            current_chord = ext_chord_progression[chord_index]
        
        # Add atmospheric pads every 4 bars - defining element of Broken Social Scene
        if bar % 4 == 0:
            beat_time = time
            
            if section == "intro":
                # Ethereal intro pads
                pad_vol = safe_vol(get_vol(position, 65, 80))
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 3))
                        midi.addNote(0, 0, pad_note, beat_time, 7.5, note_vol)
            
            elif section in ["verse1", "verse2"]:
                # Full pads in verses
                pad_vol = safe_vol(get_vol(position, 70, 85))
                for note_idx, note in enumerate(current_chord):
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 4))
                        midi.addNote(0, 0, pad_note, beat_time, 7.5, note_vol)
            
            elif section in ["chorus1", "chorus2"]:
                # Fuller pads in chorus with octave doubling
                pad_vol = safe_vol(get_vol(position, 75, 90))
                for note_idx, note in enumerate(current_chord):
                    # Spread voicings
                    pad_note = root_note + note + (note_idx % 2) * 12
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 3))
                        midi.addNote(0, 0, pad_note, beat_time, 7.5, note_vol)
            
            elif section in ["build", "outro"]:
                # Simpler pads in transitions
                pad_vol = safe_vol(get_vol(position, 65, 80))
                for note_idx, note in enumerate(current_chord[:3]):  # Just triads
                    pad_note = root_note + note
                    if 0 <= pad_note <= 127:
                        note_vol = safe_vol(pad_vol - (note_idx * 4))
                        midi.addNote(0, 0, pad_note, beat_time, 3.8, note_vol)
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DFA-compliant drums - 6-drum kit only (36, 38, 39, 42, 46, 51)
            
            # Kick drum - four-on-the-floor with indie rock variations
            kick_hit = False
            if step % 4 == 0:  # Quarter notes
                if section != "intro" or position > 0.05:  # Start early in intro
                    kick_vol = safe_vol(get_vol(position, 95, 110))
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)  # DFA-compliant kick
                    kick_hit = True
                    
                    # Add extra kick hits in chorus for energy
                    if section in ["chorus1", "chorus2"] and bar % 4 == 3 and step == 12:
                        midi.addNote(3, 9, 36, beat_time + 0.125, 0.15, kick_vol - 10)
            
            # Snare/clap on beats 2 and 4 - indie rock backbeat
            if step in [4, 12]:
                if section != "intro" or position > 0.12:
                    snare_vol = safe_vol(get_vol(position, 85, 100))
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)  # DFA-compliant snare
                    
                    # Layer with clap in chorus for more punch
                    if section in ["chorus1", "chorus2"]:
                        midi.addNote(3, 9, 39, beat_time + 0.01, 0.18, snare_vol - 5)  # DFA-compliant clap
            
            # Hi-hats - steady indie rock pattern
            if section != "intro" or position > 0.08:
                if step % 2 == 0:  # 8th notes
                    hat_vol = safe_vol(get_vol(position, 65, 85))
                    midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)  # DFA-compliant closed hat
                    
                    # Open hats on offbeats in chorus
                    if section in ["chorus1", "chorus2"] and step % 4 == 2:
                        midi.addNote(3, 9, 46, beat_time, 0.15, hat_vol - 10)  # DFA-compliant open hat
            
            # Add ride cymbal in peak sections
            if section in ["chorus2"] and step % 8 == 6:
                ride_vol = safe_vol(get_vol(position, 70, 85))
                midi.addNote(3, 9, 51, beat_time, 0.12, ride_vol)  # DFA-compliant ride
            
            # ARPEGGIO PATTERNS - signature Broken Social Scene element
            if section in ["verse1", "verse2", "chorus1", "chorus2"]:
                if step % 2 == 0:  # 8th notes
                    arp_idx = (bar % 2 * 8 + step // 2) % len(arp_pattern)
                    
                    # Different patterns by section
                    if section in ["verse1", "verse2"]:
                        arp_note = root_note + arp_pattern[arp_idx]
                        arp_vol = safe_vol(get_vol(position, 75, 90))
                    else:  # chorus
                        arp_note = root_note + secondary_pattern[arp_idx]
                        arp_vol = safe_vol(get_vol(position, 80, 95))
                    
                    if 0 <= arp_note <= 127:
                        midi.addNote(2, 2, arp_note, beat_time, 0.12, arp_vol)
            
            # Simpler patterns in transitional sections
            elif section == "build":
                if step % 4 == 0:  # Quarter notes
                    build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    arp_idx = (step // 4) % 4
                    
                    if build_progress > 0.5 or step % 8 == 0:
                        arp_note = root_note + arp_pattern[arp_idx * 4]
                        arp_vol = safe_vol(get_vol(build_progress, 70, 85))
                        
                        if 0 <= arp_note <= 127:
                            midi.addNote(2, 2, arp_note, beat_time, 0.2, arp_vol)
            
            # BASS - driving foundation (STARTS FROM BEGINNING per DFA requirements)
            if bass_pattern[step] != -999:
                bass_vol = safe_vol(get_vol(position, 85, 100))
                bass_note = root_note + current_chord[0] - 24  # 2 octaves down
                
                if 0 <= bass_note <= 127:
                    # Apply fade in outro
                    if section == "outro":
                        outro_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                        if outro_progress > 0.7:
                            if random.random() > 0.5:  # Increasingly sparse
                                continue
                            bass_vol = safe_vol(int(bass_vol * (1.0 - outro_progress)))
                    
                    midi.addNote(1, 1, bass_note, beat_time, 0.18, bass_vol)
            
            # DFA-compliant CC automation - 16-step patterns
            if step % 1 == 0:  # Every 16th note for precise control
                # CC1 - Creative Filter Control (Channel 0) - atmospheric sweeps
                cc1_val = generate_cc1_pattern(section, step)
                midi.addControllerEvent(0, 0, beat_time, 1, cc1_val)
                
                # CC2 - Bass Ducking Control (Channel 1) - disco-punk pumping
                cc2_val = generate_cc2_pattern(section, step, kick_hit)
                midi.addControllerEvent(1, 1, beat_time, 2, cc2_val)
    
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created DFA-compliant Broken Social Scene remix: {output_file}")
    return True

def generate_all_to_all_dfa_tracks(num_tracks: int = 2):
    """Generate DFA-compliant Broken Social Scene style tracks"""
    
    # DFA-compliant settings
    root_notes = [59, 62]  # B3 (original) and D4 (brighter)
    key_names = ['Bm', 'Dm']
    
    # Create output directory
    os.makedirs("output/dfa_remixes", exist_ok=True)
    
    for i in range(num_tracks):
        root = root_notes[i]
        key_name = key_names[i]
        
        # DFA filename format: [8chars][key][bpm].mid
        filename = f"output/dfa_remixes/alltoall{key_name}118.mid"
        
        success = create_all_to_all_dfa_remix(filename, length_minutes=4.0, root_note=root)
        if success:
            print(f"Created DFA-compliant Broken Social Scene remix {i+1} in {key_name}")
        else:
            print(f"Failed to create remix {i+1}")

if __name__ == "__main__":
    generate_all_to_all_dfa_tracks(2)
    
    print("\n=== DFA-COMPLIANT Broken Social Scene Remix Style ===")
    print("✅ DFA Requirements Met:")
    print("  - 4 tracks using MIDIFile(4, file_format=1)")
    print("  - Instruments 0-25 only (Electric Piano, Church Organ, Acoustic Piano)")
    print("  - 6-drum kit: Kick(36), Snare(38), Clap(39), Closed Hat(42), Open Hat(46), Ride(51)")
    print("  - BPM: 118 (DFA-compliant, close to original)")
    print("  - Filename format: [8chars][key][bpm].mid")
    print("  - Bass leads from beginning (DFA requirement)")
    print("  - CC1/CC2 eurorack automation with 16-step patterns")
    print("\n🎵 Musical Elements Preserved:")
    print("  - Atmospheric pad layers (signature Broken Social Scene sound)")
    print("  - Complex arpeggio patterns with section variations")
    print("  - Indie rock chord progressions in B minor")
    print("  - Extended chords for atmospheric depth")
    print("  - Driving bass foundation with disco-punk edge")
    print("  - Dynamic song structure with build/release")
    print("\n🎛️ Eurorack CC Automation:")
    print("  - CC1 (Ch1): Atmospheric filter sweeps with indie rock dynamics")
    print("  - CC2 (Ch2): Bass ducking control for disco-punk pumping effect")
    print("  - 16-step automation per bar optimized for hardware control")