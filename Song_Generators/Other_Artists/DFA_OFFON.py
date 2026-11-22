#!/usr/bin/env python3
"""
DFA Remix Generator - OFFON Remix
Transform veggi, Ella Rosa - OFFON into DFA-style disco-punk
Based on: G minor, 130 BPM (rounded to 128), UK Garage/Breakbeat source
"""

from midiutil import MIDIFile
import os
import random

def create_offon_dfa_remix():
    """Generate DFA-style remix of OFFON"""
    
    # Configuration
    BPM = 128  # Closest allowed BPM to original 130
    KEY = "Gm"  # G minor from analysis
    FILENAME = f"offonnowGm128.mid"  # 8chars + key + bpm
    DURATION_BARS = 64  # ~2 minutes of remix
    
    # Create 4-track MIDI file
    midi = MIDIFile(4, file_format=1)
    
    # Track setup with eurorack-friendly instruments (0-25)
    tracks = {
        0: {"name": "Lead Synth", "channel": 0, "instrument": 4},   # Electric Piano 1
        1: {"name": "Bass", "channel": 1, "instrument": 12},        # Vibraphone
        2: {"name": "Piano/Stabs", "channel": 2, "instrument": 19}, # Church Organ
        3: {"name": "Drums", "channel": 9, "instrument": 0}         # Standard Drum Kit
    }
    
    # Initialize tracks
    for track, config in tracks.items():
        midi.addTrackName(track, 0, config["name"])
        midi.addTempo(track, 0, BPM)
        if track < 3:  # Not drums
            midi.addProgramChange(track, config["channel"], 0, config["instrument"])
    
    # Original analysis elements for DFA transformation
    original_bass_notes = [43, 55, 55, 55, 44, 52, 44]  # G1,G2,G2,G2,G#1,E2,G#1
    original_melody = [60, 63, 60]  # C4, D#4, C4
    
    # G minor scale for DFA adaptation
    g_minor_scale = [55, 57, 58, 60, 62, 63, 65, 67]  # G, A, Bb, C, D, Eb, F, G
    
    # Chord progression from analysis: Nm → Nm → Lm → Nm (adapted to G minor context)
    chord_progression = [
        [55, 58, 62],  # Gm (Nm interpreted as root minor)
        [55, 58, 62],  # Gm
        [53, 57, 60],  # Fm (Lm as minor chord a tone down)
        [55, 58, 62]   # Gm
    ]
    
    # Section structure for DFA dynamics
    sections = {
        "intro": (0, 1),      # Bars 0-1
        "verse1": (1, 16),    # Bars 1-15
        "buildup1": (16, 20), # Bars 16-19
        "chorus1": (20, 28),  # Bars 20-27
        "break": (28, 32),    # Bars 28-31
        "verse2": (32, 40),   # Bars 32-39
        "buildup2": (40, 44), # Bars 40-43
        "chorus2": (44, 52),  # Bars 44-51
        "peak": (52, 60),     # Bars 52-59
        "outro": (60, 64)     # Bars 60-63
    }
    
    def get_section(bar):
        """Determine which section a bar belongs to"""
        for section, (start, end) in sections.items():
            if start <= bar < end:
                return section
        return "outro"
    
    def add_cc_automation():
        """Add eurorack-compatible CC automation every bar"""
        for bar in range(DURATION_BARS):
            time = bar * 4  # 4 beats per bar
            section = get_section(bar)
            position = bar / DURATION_BARS
            
            # Calculate CC values based on section dynamics
            if section in ["intro", "break"]:
                cc74_value = int(20 + (position * 40))
                cc71_value = int(25 + (position * 35))
            elif section in ["buildup1", "buildup2"]:
                section_start = sections[section][0]
                section_progress = (bar - section_start) / (sections[section][1] - section_start)
                cc74_value = int(60 + (section_progress * 40))
                cc71_value = int(50 + (section_progress * 50))
            elif section in ["chorus1", "chorus2", "peak"]:
                cc74_value = int(90 + (random.random() * 20))
                cc71_value = int(85 + (random.random() * 25))
            else:  # verse
                cc74_value = int(45 + (position * 30))
                cc71_value = int(40 + (position * 35))
            
            # Ensure values stay in valid MIDI range
            cc74_value = max(0, min(127, cc74_value))
            cc71_value = max(0, min(127, cc71_value))
            
            # Add CC automation
            midi.addControllerEvent(0, 0, time, 74, cc74_value)  # Filter cutoff on lead
            midi.addControllerEvent(1, 1, time, 71, cc71_value)  # Filter resonance on bass
    
    def add_bass_track():
        """Create DFA-style driving bassline starting immediately"""
        # Bass starts from bar 0 (requirement)
        for bar in range(DURATION_BARS):
            section = get_section(bar)
            time = bar * 4
            
            if section == "intro":
                # Sparse intro pattern
                if bar % 2 == 0:
                    midi.addNote(1, 1, 55, time, 0.75, 85)  # G
            elif section in ["verse1", "verse2"]:
                # Transform original bass pattern into DFA driving rhythm
                pattern_pos = bar % 4
                if pattern_pos == 0:
                    midi.addNote(1, 1, 55, time, 0.5, 90)      # G (strong)
                    midi.addNote(1, 1, 55, time + 2, 0.25, 75) # G (off-beat)
                elif pattern_pos == 1:
                    midi.addNote(1, 1, 58, time, 0.5, 85)      # Bb
                    midi.addNote(1, 1, 62, time + 1.5, 0.5, 80) # D
                elif pattern_pos == 2:
                    midi.addNote(1, 1, 60, time, 0.75, 88)     # C
                    midi.addNote(1, 1, 55, time + 3, 0.25, 70) # G
                else:
                    midi.addNote(1, 1, 44, time, 0.5, 85)      # G# (chromatic approach)
                    midi.addNote(1, 1, 55, time + 2, 0.5, 90)  # Back to G
            elif section in ["chorus1", "chorus2", "peak"]:
                # Driving disco-punk bassline
                for beat in range(4):
                    if beat in [0, 2]:
                        midi.addNote(1, 1, 55, time + beat, 0.4, 95)  # Strong G
                    elif beat == 1:
                        midi.addNote(1, 1, 58, time + beat, 0.3, 85)  # Bb
                    else:
                        midi.addNote(1, 1, 62, time + beat, 0.3, 80)  # D
            elif section in ["buildup1", "buildup2"]:
                # Building intensity
                for sixteenth in range(16):
                    if sixteenth % 4 == 0:
                        note = original_bass_notes[sixteenth // 4 % len(original_bass_notes)]
                        midi.addNote(1, 1, note, time + sixteenth/4, 0.2, 70 + sixteenth)
            elif section == "break":
                # Minimal break
                if bar % 2 == 0:
                    midi.addNote(1, 1, 55, time, 2.0, 60)  # Long G
    
    def add_lead_track():
        """Create lead synth track (one octave down from optimal)"""
        for bar in range(DURATION_BARS):
            section = get_section(bar)
            time = bar * 4
            
            if section == "intro":
                continue  # No lead in intro
            elif section in ["verse1", "verse2"]:
                # Sparse melodic elements based on original
                if bar % 4 == 0:
                    midi.addNote(0, 0, 60 - 12, time + 1, 1.0, 70)    # C3 (down octave)
                elif bar % 4 == 2:
                    midi.addNote(0, 0, 63 - 12, time, 0.5, 75)        # Eb3
                    midi.addNote(0, 0, 60 - 12, time + 2.5, 1.0, 70)  # C3
            elif section in ["chorus1", "chorus2"]:
                # DFA-style arpeggiated lead
                chord_idx = (bar // 2) % len(chord_progression)
                chord = chord_progression[chord_idx]
                for i, note in enumerate(chord):
                    midi.addNote(0, 0, note - 12 + 24, time + i * 0.75, 0.5, 80)  # Arpeggiated
            elif section == "peak":
                # Peak energy lead
                scale_pos = bar % len(g_minor_scale)
                base_note = g_minor_scale[scale_pos] + 12  # Higher octave for peak
                midi.addNote(0, 0, base_note, time, 0.25, 90)
                midi.addNote(0, 0, base_note + 7, time + 0.5, 0.25, 85)  # Fifth above
                midi.addNote(0, 0, base_note, time + 2, 0.25, 90)
                midi.addNote(0, 0, base_note + 3, time + 3.5, 0.5, 80)   # Minor third
            elif section in ["buildup1", "buildup2"]:
                # Building lead elements
                if bar % 2 == 1:
                    for eighth in range(8):
                        note = g_minor_scale[eighth % len(g_minor_scale)] + 12
                        midi.addNote(0, 0, note, time + eighth/2, 0.2, 60 + eighth * 5)
    
    def add_stabs_track():
        """Create piano/stabs track for DFA character"""
        for bar in range(DURATION_BARS):
            section = get_section(bar)
            time = bar * 4
            
            if section in ["chorus1", "chorus2", "peak"]:
                # Classic DFA stabs on off-beats
                chord_idx = (bar // 2) % len(chord_progression)
                chord_notes = chord_progression[chord_idx]
                
                # Stabs on beats 2 and 4
                for beat in [1.5, 3.5]:
                    for note in chord_notes:
                        midi.addNote(2, 2, note + 12, time + beat, 0.15, 95)
            elif section in ["buildup1", "buildup2"]:
                # Building stabs
                if bar % 2 == 1:
                    chord_idx = bar % len(chord_progression)
                    chord_notes = chord_progression[chord_idx]
                    for i, note in enumerate(chord_notes):
                        midi.addNote(2, 2, note + 12, time + i, 0.3, 75)
    
    def add_drums_track():
        """Create DFA-style drum pattern (UK Garage influenced)"""
        # Drum mapping (only allowed sounds)
        kick = 36
        snare = 38
        clap = 39
        closed_hat = 42
        open_hat = 46
        ride = 51
        
        for bar in range(DURATION_BARS):
            section = get_section(bar)
            time = bar * 4
            
            if section == "intro":
                # Minimal intro - just some hats
                if bar >= 4:  # Start drums at bar 4
                    for beat in range(4):
                        midi.addNote(3, 9, closed_hat, time + beat + 0.5, 0.1, 50)
            elif section in ["verse1", "verse2"]:
                # Basic house pattern with UK Garage influence
                # Kick on 1 and 3
                midi.addNote(3, 9, kick, time, 0.1, 90)
                midi.addNote(3, 9, kick, time + 2, 0.1, 85)
                
                # Snare on 2 and 4
                midi.addNote(3, 9, snare, time + 1, 0.1, 85)
                midi.addNote(3, 9, snare, time + 3, 0.1, 85)
                
                # UK Garage style busy hats (16th pattern)
                hat_pattern = [1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0, 1]
                for i, hit in enumerate(hat_pattern):
                    if hit:
                        velocity = 45 + (i % 3) * 10
                        midi.addNote(3, 9, closed_hat, time + i/4, 0.05, velocity)
            elif section in ["chorus1", "chorus2"]:
                # Driving DFA pattern
                # Strong kick pattern
                kick_pattern = [1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0]
                for i, hit in enumerate(kick_pattern):
                    if hit:
                        midi.addNote(3, 9, kick, time + i/4, 0.1, 95)
                
                # Snare with claps
                midi.addNote(3, 9, snare, time + 1, 0.1, 90)
                midi.addNote(3, 9, clap, time + 1.25, 0.1, 75)
                midi.addNote(3, 9, snare, time + 3, 0.1, 90)
                midi.addNote(3, 9, clap, time + 3.25, 0.1, 75)
                
                # Open hats for energy
                midi.addNote(3, 9, open_hat, time + 0.75, 0.1, 70)
                midi.addNote(3, 9, open_hat, time + 2.75, 0.1, 70)
                
                # Busy closed hats
                for sixteenth in [0.5, 1.5, 2.5, 3.5]:
                    midi.addNote(3, 9, closed_hat, time + sixteenth, 0.05, 60)
            elif section == "peak":
                # Peak energy drums
                # Every quarter note kick
                for beat in range(4):
                    midi.addNote(3, 9, kick, time + beat, 0.1, 100)
                
                # Constant snare/clap layer
                for beat in [1, 3]:
                    midi.addNote(3, 9, snare, time + beat, 0.1, 95)
                    midi.addNote(3, 9, clap, time + beat + 0.125, 0.1, 80)
                
                # Ride for peak energy
                for eighth in range(8):
                    midi.addNote(3, 9, ride, time + eighth/2, 0.05, 65)
            elif section in ["buildup1", "buildup2"]:
                # Building drums
                section_start = sections[section][0]
                progress = (bar - section_start) + 1
                
                # Increasing kick density
                if progress >= 2:
                    midi.addNote(3, 9, kick, time, 0.1, 80 + progress * 3)
                    midi.addNote(3, 9, kick, time + 2, 0.1, 75 + progress * 3)
                
                # Building hat rolls
                if progress >= 3:
                    for sixteenth in range(16):
                        velocity = 40 + progress * 5 + (sixteenth % 4) * 2
                        midi.addNote(3, 9, closed_hat, time + sixteenth/4, 0.05, min(90, velocity))
            elif section == "break":
                # Minimal break
                if bar % 2 == 0:
                    midi.addNote(3, 9, kick, time, 0.1, 70)
                    midi.addNote(3, 9, closed_hat, time + 2, 0.05, 40)
    
    # Generate all tracks
    add_cc_automation()
    add_bass_track()     # Bass starts from beginning (requirement)
    add_lead_track()
    add_stabs_track()
    add_drums_track()
    
    # Create output directory and save
    output_dir = "C:/Output"
    os.makedirs(output_dir, exist_ok=True)
    
    filepath = os.path.join(output_dir, FILENAME)
    
    with open(filepath, "wb") as output_file:
        midi.writeFile(output_file)
    
    return filepath, {
        "original_bpm": 130,
        "dfa_bpm": BPM,
        "key": KEY,
        "filename": FILENAME,
        "duration_bars": DURATION_BARS,
        "sections": len(sections),
        "musical_interpretation": "UK Garage to DFA disco-punk transformation"
    }

if __name__ == "__main__":
    filepath, info = create_offon_dfa_remix()
    
    print("=" * 50)
    print("DFA REMIX GENERATOR - OFFON REMIX")
    print("=" * 50)
    print(f"Original: veggi, Ella Rosa - OFFON")
    print(f"Analysis: G minor, 130 BPM, UK Garage/Breakbeat")
    print(f"DFA Transformation: Disco-punk driving basslines")
    print()
    print("REMIX DETAILS:")
    print(f"- File: {info['filename']}")
    print(f"- Key: {info['key']}")
    print(f"- BPM: {info['original_bpm']} → {info['dfa_bpm']}")
    print(f"- Duration: {info['duration_bars']} bars")
    print(f"- Sections: {info['sections']} dynamic sections")
    print()
    print("DFA ELEMENTS ADDED:")
    print("- Driving disco-punk bassline (starts immediately)")
    print("- UK Garage influenced drum patterns")
    print("- Classic DFA stabs on off-beats")
    print("- Eurorack CC automation (74=filter, 71=resonance)")
    print("- Peak-time energy builds and breakdowns")
    print()
    print(f"File saved: {filepath}")
    print("Ready for eurorack/hardware setup!")
    print("=" * 50)