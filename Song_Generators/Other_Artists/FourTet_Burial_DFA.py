from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_fourtet_burial_dfa_remix(output_file: str, length_minutes: float = 7.0, root_note: int = 48):
    """
    Create a DFA-compliant Four Tet + Burial style remix with organic textures and ghostly atmosphere
    
    DFA Compliance:
    - 4 tracks using MIDIFile(4, file_format=1)
    - Instruments 0-25 only
    - 6-drum kit limitation (36, 38, 39, 42, 46, 51)
    - BPM restricted to 108, 118, or 128
    - CC1/CC2 eurorack automation with 16-step patterns
    - DFA filename format: [8chars][key][bpm].mid
    """
    
    # DFA BPM restriction - choose 118 for atmospheric dance music
    tempo = 118
    
    # Create DFA-compliant MIDI file
    midi = MIDIFile(4, file_format=1)
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # DFA-compliant instrument mapping (0-25 range only)
    midi.addProgramChange(0, 0, 0, 4)     # Track 0: Electric Piano (Device ch 1) - organic textures + vocal chops
    midi.addProgramChange(1, 1, 0, 1)     # Track 1: Bright Acoustic Piano (Device ch 2) - burial bass
    midi.addProgramChange(2, 2, 0, 19)    # Track 2: Church Organ (Device ch 3) - atmospheric pads
    # Track 3: Drums use MIDI channel 9 (Device ch 10)
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    def safe_vol(vol):
        """Ensure volume is within valid MIDI range"""
        return max(0, min(127, int(vol)))
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position"""
        return int(start + (pos * (end - start)))
    
    def get_organic_timing_offset(step, position):
        """Calculate organic timing offset for Four Tet feel"""
        if 0.6 < position < 0.8:
            return random.uniform(-0.08, 0.08)  # More dramatic offsets in breakdown
        elif position > 0.8:
            return random.uniform(-0.03, 0.03)  # Subtle offsets in peak
        else:
            return random.uniform(-0.02, 0.02)  # Gentle offsets elsewhere
    
    # Four Tet-inspired organic arp pattern with Burial's melancholy
    organic_pattern = [
        0, 4, 7, 12, 7, 3, 0, -5,
        4, 7, 12, 15, 12, 7, 4, 0
    ]
    
    # Secondary organic pattern for textural depth (field recording simulation)
    field_recording_pattern = [
        -12, -999, -7, -999, -999, -5, -999, -999,
        -999, -10, -999, -999, -8, -999, -999, -12
    ]
    
    # Burial-style sub bass pattern - sparse and haunting
    burial_bass = [
        0, -999, -999, 0, -7, -999, -999, -5,
        0, -999, -999, 0, -7, -999, -5, -999
    ]
    
    # Burial-style vocal chop patterns
    vocal_chop_patterns = [
        # Pattern 1 - stuttered vocal hits
        [12, 14, 12, -999, 15, -999, 14, -999, 12, -999, -999, -999, 14, -999, -999, -999],
        # Pattern 2 - chopped vocal phrase
        [19, -999, 17, 16, -999, 14, -999, -999, 12, -999, 14, -999, -999, -999, -999, -999],
        # Pattern 3 - reversed vocal simulation
        [15, 14, 12, 10, -999, -999, -999, -999, 14, 12, -999, -999, -999, -999, -999, -999]
    ]
    
    # Atmospheric pad chord progressions
    atmospheric_chords = [
        [0, 4, 7, 11],     # maj7 - Four Tet brightness
        [-2, 2, 5, 9],     # min7 - Burial darkness
        [-5, -1, 2, 7],    # suspended tension
        [0, 3, 7, 10]      # minor maj7 - haunting
    ]
    
    # DFA song structure with proper bass/drums leading
    sections = {
        "intro": (0.0, 0.15),
        "build1": (0.15, 0.25),
        "groove1": (0.25, 0.4),
        "breakdown1": (0.4, 0.6),
        "build2": (0.6, 0.7),
        "groove2": (0.7, 0.85),
        "peak": (0.85, 0.95),
        "outro": (0.95, 1.0)
    }
    
    def get_current_section(position):
        """Get current section based on position"""
        for section, (start, end) in sections.items():
            if start <= position < end:
                return section
        return "outro"
    
    # Pre-compute CC automation patterns for efficiency
    def generate_cc1_pattern(section, step):
        """Generate 16-step CC1 filter automation pattern"""
        cc1_patterns = {
            "intro": [30, 35, 40, 30, 25, 30, 35, 40, 35, 30, 25, 30, 35, 40, 35, 30],
            "build1": [40, 50, 60, 50, 40, 45, 55, 65, 55, 45, 40, 50, 60, 70, 60, 50],
            "groove1": [50, 70, 60, 80, 50, 70, 60, 80, 50, 70, 60, 80, 50, 70, 60, 80],
            "breakdown1": [20, 80, 30, 90, 40, 100, 30, 70, 20, 60, 30, 80, 40, 90, 30, 70],
            "build2": [60, 70, 80, 90, 80, 70, 75, 85, 90, 80, 75, 85, 90, 95, 90, 85],
            "groove2": [70, 90, 80, 100, 70, 90, 80, 100, 70, 90, 80, 100, 70, 90, 80, 100],
            "peak": [80, 60, 90, 50, 80, 60, 90, 50, 80, 60, 90, 50, 80, 60, 90, 50],
            "outro": [50, 40, 30, 20, 40, 30, 20, 10, 30, 20, 10, 5, 20, 10, 5, 0]
        }
        return cc1_patterns.get(section, [64] * 16)[step % 16]
    
    def generate_cc2_pattern(section, step, has_kick):
        """Generate 16-step CC2 bass ducking automation pattern"""
        if has_kick:
            # Duck on kick hits
            cc2_patterns = {
                "intro": [90, 127, 127, 127],
                "build1": [70, 127, 127, 127],
                "groove1": [50, 127, 127, 127],
                "breakdown1": [100, 127, 127, 127],
                "build2": [40, 127, 127, 127],
                "groove2": [30, 127, 127, 127],
                "peak": [20, 127, 127, 127],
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
        
        # Choose vocal chop pattern based on section
        if position < 0.4:
            current_vocal_chops = vocal_chop_patterns[0]  # Stuttered hits
        elif position < 0.7:
            current_vocal_chops = vocal_chop_patterns[1]  # Chopped phrases
        else:
            current_vocal_chops = vocal_chop_patterns[2]  # Reversed vocals
        
        # Atmospheric pad swells - start early for ambiance
        if position > 0.15 and bar % 8 == 0:
            chord_index = int((position * 4)) % len(atmospheric_chords)
            current_chord = atmospheric_chords[chord_index]
            
            pad_vol = safe_vol(get_vol(position, 40, 75))
            
            for note in current_chord:
                offset = random.uniform(0, 0.3)
                note_val = root_note + note + 24
                if 0 <= note_val <= 127:
                    midi.addNote(2, 2, note_val, time + offset, 8.0, pad_vol)
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DFA-compliant drums - 6-drum kit only (36, 38, 39, 42, 46, 51)
            
            # Atmospheric drums - Burial-inspired but danceable
            kick_hit = False
            if step % 4 == 0:  # Four on the floor but ghostly
                kick_vol = safe_vol(get_vol(position, 85, 110))
                organic_offset = get_organic_timing_offset(step, position) * 0.3
                midi.addNote(3, 9, 36, beat_time + organic_offset, 0.2, kick_vol)  # DFA-compliant kick
                kick_hit = True
            
            # Organic hi-hats with Four Tet irregularity
            if step % 2 == 0:
                hat_vol = safe_vol(70 + random.randint(-10, 15))
                organic_offset = get_organic_timing_offset(step, position)
                midi.addNote(3, 9, 42, beat_time + organic_offset, 0.15, hat_vol)  # DFA-compliant closed hat
            
            # Burial-style sparse snare
            if step in [4, 12] and position > 0.2:
                if random.random() > 0.3:  # Sometimes skip for atmosphere
                    snare_vol = safe_vol(get_vol(position, 75, 95))
                    organic_offset = get_organic_timing_offset(step, position) * 0.5
                    midi.addNote(3, 9, 38, beat_time + organic_offset, 0.2, snare_vol)  # DFA-compliant snare
            
            # Add DFA ride cymbal in peak sections
            if section == "peak" and step % 8 == 6:
                ride_vol = safe_vol(get_vol(position, 60, 80))
                midi.addNote(3, 9, 51, beat_time, 0.1, ride_vol)  # DFA-compliant ride
            
            # Four Tet organic textures with vocal chops
            if position > 0.1:  # Start after brief intro
                if organic_pattern[step] != -999:
                    organic_vol = safe_vol(get_vol(position, 70, 95))
                    organic_offset = get_organic_timing_offset(step, position)
                    note_val = root_note + organic_pattern[step]
                    if 0 <= note_val <= 127:
                        midi.addNote(0, 0, note_val, beat_time + organic_offset, 0.18, organic_vol)
                
                # Burial-style vocal chops
                if position > 0.25 and current_vocal_chops[step] != -999:
                    vocal_vol = safe_vol(get_vol(position, 45, 75))
                    if random.random() > 0.4:  # Keep it sparse
                        organic_offset = get_organic_timing_offset(step, position)
                        note_val = root_note + current_vocal_chops[step] + 12
                        if 0 <= note_val <= 127:
                            midi.addNote(0, 0, note_val, beat_time + organic_offset, 0.08, vocal_vol)
            
            # Field recording simulation pattern
            if position > 0.35 and field_recording_pattern[step] != -999:
                if random.random() > 0.7:  # Very sparse
                    field_vol = safe_vol(random.randint(25, 45))
                    organic_offset = get_organic_timing_offset(step, position)
                    note_val = root_note + field_recording_pattern[step] + 24
                    if 0 <= note_val <= 127:
                        midi.addNote(0, 0, note_val, beat_time + organic_offset, 0.3, field_vol)
            
            # Burial-style sub bass - sparse and haunting (LEADS THE TRACK)
            if position > 0.0:  # Bass starts from beginning per DFA requirements
                if burial_bass[step] != -999:
                    bass_vol = safe_vol(get_vol(position, 90, 115))
                    organic_offset = get_organic_timing_offset(step, position) * 0.2
                    note_val = root_note + burial_bass[step] - 12
                    if 0 <= note_val <= 127:
                        midi.addNote(1, 1, note_val, beat_time + organic_offset, 0.4, bass_vol)
            
            # DFA-compliant CC automation - 16-step patterns
            if step % 1 == 0:  # Every 16th note for precise control
                # CC1 - Creative Filter Control (Channel 0)
                cc1_val = generate_cc1_pattern(section, step)
                midi.addControllerEvent(0, 0, beat_time, 1, cc1_val)
                
                # CC2 - Bass Ducking Control (Channel 1)
                cc2_val = generate_cc2_pattern(section, step, kick_hit)
                midi.addControllerEvent(1, 1, beat_time, 2, cc2_val)
            
            # Additional ghostly percussion fills in later sections
            if position > 0.6:
                # DFA-compliant clap simulation
                if random.random() > 0.85:
                    clap_vol = safe_vol(random.randint(30, 50))
                    organic_offset = get_organic_timing_offset(step, position)
                    midi.addNote(3, 9, 39, beat_time + organic_offset, 0.05, clap_vol)  # DFA-compliant clap
                
                # Four Tet-style organic percussion with open hat
                if step % 7 == 0 and random.random() > 0.6:
                    organic_offset = get_organic_timing_offset(step, position)
                    midi.addNote(3, 9, 46, beat_time + organic_offset, 0.1, 65)  # DFA-compliant open hat
    
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created DFA-compliant Four Tet + Burial remix: {output_file}")
    return True

def generate_fourtet_burial_dfa_tracks(num_tracks: int = 2):
    """Generate DFA-compliant Four Tet + Burial style tracks"""
    
    # DFA-compliant settings
    root_notes = [41, 45]  # F2 (darker) and A2 (brighter)
    key_names = ['Fm', 'Am']
    
    # Create output directory
    os.makedirs("output/dfa_remixes", exist_ok=True)
    
    for i in range(num_tracks):
        root = root_notes[i]
        key_name = key_names[i]
        
        # DFA filename format: [8chars][key][bpm].mid
        filename = f"output/dfa_remixes/fourburl{key_name}118.mid"
        
        success = create_fourtet_burial_dfa_remix(filename, length_minutes=7.0, root_note=root)
        if success:
            print(f"Created DFA-compliant Four Tet + Burial remix {i+1} in {key_name}")
        else:
            print(f"Failed to create remix {i+1}")

if __name__ == "__main__":
    generate_fourtet_burial_dfa_tracks(2)
    
    print("\n=== DFA-COMPLIANT Four Tet + Burial Remix Style ===")
    print("✅ DFA Requirements Met:")
    print("  - 4 tracks using MIDIFile(4, file_format=1)")
    print("  - Instruments 0-25 only (Electric Piano, Bright Piano, Church Organ)")
    print("  - 6-drum kit: Kick(36), Snare(38), Clap(39), Closed Hat(42), Open Hat(46), Ride(51)")
    print("  - BPM: 118 (DFA-compliant)")
    print("  - Filename format: [8chars][key][bpm].mid")
    print("  - Bass leads from beginning (DFA requirement)")
    print("  - CC1/CC2 eurorack automation with 16-step patterns")
    print("\n🎵 Musical Elements Preserved:")
    print("  - Four Tet organic textures with timing variations")
    print("  - Burial-style vocal chop simulation")
    print("  - Atmospheric pad layers")
    print("  - Ghostly sub bass patterns")
    print("  - Field recording texture simulation")
    print("  - Organic timing offsets throughout")
    print("\n🎛️ Eurorack CC Automation:")
    print("  - CC1 (Ch1): Creative filter control with section-responsive patterns")
    print("  - CC2 (Ch2): Bass ducking control synced to kick pattern")
    print("  - 16-step automation per bar for hardware compatibility")