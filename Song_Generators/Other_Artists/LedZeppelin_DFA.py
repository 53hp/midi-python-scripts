from midiutil import MIDIFile
import random
import os

def create_led_zeppelin_dfa_remix(output_file: str, bpm: int = 128, length_minutes: float = 7.5, root_note: int = 52):
    """
    Create a DFA-style remix inspired by Led Zeppelin's epic rock anthems.
    
    Captures:
    - Zeppelin's powerful riffs and blues-rock progressions
    - Epic song structures with dynamic builds
    - DFA's disco-punk energy and extended arrangements
    - Driving four-on-the-floor with rock attitude
    """
    # Create MIDI file with 4 tracks (format 1 as specified)
    midi = MIDIFile(4, file_format=1)
    
    # Set tempo on all tracks
    for track in range(4):
        midi.addTempo(track, 0, bpm)
    
    # Instrument assignments (0-25 range only)
    midi.addProgramChange(0, 0, 0, 5)     # Track 0: Lead Synth (Electric Guitar sound)
    midi.addProgramChange(1, 1, 0, 4)     # Track 1: Bass (Electric Bass)
    midi.addProgramChange(2, 2, 0, 2)     # Track 2: Piano/Stabs (Electric Piano)
    # Track 3: Drums (Channel 9)
    
    # Pre-compute timing and patterns for optimization
    beats_per_bar = 4
    steps_per_beat = 4
    total_bars = int((length_minutes * 60) / (beats_per_bar * 60/bpm))
    
    # Zeppelin-inspired progression in E minor (Kashmir/Black Dog influence)
    # Based on iconic Zeppelin riffs and blues-rock harmony
    chord_progression = [
        [0, 3, 7],      # Em (E, G, B)
        [0, 3, 7, 10],  # Em7 (E, G, B, D)
        [5, 8, 12],     # Am (A, C, E)
        [7, 10, 14]     # Bm (B, D, F#)
    ]
    
    # Alt progression for epic sections (Kashmir-style)
    epic_chord_progression = [
        [0, 3, 7, 10, 14],  # Em9
        [5, 8, 12, 15],     # Am7
        [7, 10, 14, 17],    # Bm7
        [-5, -2, 2, 5]      # Chromatic descent
    ]
    
    # Main bass pattern (inspired by John Paul Jones' driving lines)
    bass_pattern = [
        0, 0, 0, 7, 0, 0, 5, 0,
        0, 0, 7, 0, 5, 3, 0, 0
    ]
    
    # Epic bass pattern for peak sections
    epic_bass_pattern = [
        0, 7, 0, 5, 0, 7, 0, 3,
        0, 5, 0, 7, 0, 5, 0, 0
    ]
    
    # Lead synth pattern (adapted from iconic Zeppelin riffs)
    lead_pattern = [
        0, 3, 5, 7, 10, 7, 5, 3,
        0, 7, 5, 3, 7, 10, 12, 7
    ]
    
    # Epic lead for climax sections (inspired by "Kashmir" riff)
    epic_lead_pattern = [
        7, 10, 12, 15, 12, 10, 7, 5,
        7, 12, 10, 7, 12, 15, 17, 12
    ]
    
    # Stab pattern for dramatic emphasis
    stab_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 1, 0
    ]
    
    # Hi-hat pattern with rock attitude
    hihat_pattern = [
        1.0, 0.7, 1.0, 0.7, 1.0, 0.7, 1.0, 0.7,
        1.0, 0.7, 1.0, 0.7, 1.0, 0.7, 1.0, 0.7
    ]
    
    # Extended DFA remix structure (Zeppelin-length epic)
    sections = {
        "intro": (0.0, 0.06),
        "build1": (0.06, 0.12),
        "verse1": (0.12, 0.24),
        "pre_chorus": (0.24, 0.30),
        "chorus1": (0.30, 0.42),
        "break1": (0.42, 0.48),
        "verse2": (0.48, 0.60),
        "build2": (0.60, 0.66),
        "chorus2": (0.66, 0.78),
        "epic_break": (0.78, 0.84),
        "epic_build": (0.84, 0.90),
        "peak": (0.90, 0.96),
        "outro": (0.96, 1.0)
    }
    
    # DFA fill zones for dramatic transitions
    fill_zones = [
        (0.11, 0.12), (0.23, 0.24), (0.29, 0.30),
        (0.41, 0.42), (0.47, 0.48), (0.59, 0.60),
        (0.65, 0.66), (0.77, 0.78), (0.83, 0.84),
        (0.89, 0.90), (0.95, 0.96)
    ]
    
    # Rock-influenced fill elements with DFA flavor
    fill_elements = [
        (37, 0.1, (80, 105)),  # Side stick
        (39, 0.15, (85, 115)), # Clap
        (43, 0.12, (75, 100)), # Low tom
        (45, 0.12, (80, 105)), # Mid tom
        (48, 0.12, (85, 110)), # High tom
        (56, 0.1, (75, 95)),   # Cowbell
        (49, 0.15, (90, 120)), # Crash cymbal (epic moments)
        (51, 0.12, (80, 100)), # Ride cymbal
        (57, 0.15, (85, 115))  # Crash 2
    ]
    
    def get_section(position):
        for section_name, (start, end) in sections.items():
            if start <= position < end:
                return section_name
        return "outro"
    
    def get_vol(position, base_min, base_max):
        section = get_section(position)
        multipliers = {
            "intro": 0.5, "build1": 0.7, "verse1": 0.8, "pre_chorus": 0.85,
            "chorus1": 0.95, "break1": 0.4, "verse2": 0.85, "build2": 0.9,
            "chorus2": 1.0, "epic_break": 0.3, "epic_build": 0.95,
            "peak": 1.0, "outro": 0.6
        }
        mult = multipliers.get(section, 0.8)
        return int((base_min + random.uniform(0, base_max - base_min)) * mult)
    
    def should_add_fill(position):
        return any(start <= position < end for start, end in fill_zones)
    
    def generate_fill_events(bar_start_time, section):
        fills = []
        if random.random() < 0.85:  # 85% chance of fill
            # More dramatic fills for epic sections
            num_hits = random.randint(3, 8) if section in ["epic_break", "epic_build", "peak"] else random.randint(2, 5)
            for _ in range(num_hits):
                offset = random.uniform(0, 4.0)
                element = random.choice(fill_elements)
                note, length, vol_range = element
                volume = random.randint(*vol_range)
                fills.append((bar_start_time + offset, note, length, volume))
        return fills
    
    # Pre-compute CC automation patterns (16-step per bar)
    def get_cc1_value(section, step):
        """CC1 = Filter automation for Lead Synth (Channel 0) - Epic sweeps"""
        patterns = {
            "intro": [15, 20, 25, 30, 25, 20, 15, 10, 15, 20, 25, 30, 25, 20, 15, 10],
            "build1": [30, 45, 60, 75, 60, 45, 30, 15, 30, 45, 60, 75, 60, 45, 30, 15],
            "verse1": [40, 50, 35, 45, 40, 50, 35, 45, 40, 50, 35, 45, 40, 50, 35, 45],
            "pre_chorus": [50, 60, 70, 80, 70, 60, 50, 40, 50, 60, 70, 80, 70, 60, 50, 40],
            "chorus1": [70, 85, 90, 85, 70, 55, 70, 85, 70, 85, 90, 85, 70, 55, 70, 85],
            "break1": [10, 25, 40, 55, 70, 85, 100, 85, 70, 55, 40, 25, 10, 5, 10, 15],
            "verse2": [45, 55, 40, 50, 45, 55, 40, 50, 45, 55, 40, 50, 45, 55, 40, 50],
            "build2": [55, 70, 85, 100, 85, 70, 55, 40, 55, 70, 85, 100, 85, 70, 55, 40],
            "chorus2": [75, 90, 95, 90, 75, 60, 75, 90, 75, 90, 95, 90, 75, 60, 75, 90],
            "epic_break": [5, 20, 35, 50, 65, 80, 95, 110, 95, 80, 65, 50, 35, 20, 5, 0],
            "epic_build": [60, 75, 90, 105, 120, 105, 90, 75, 60, 75, 90, 105, 120, 105, 90, 75],
            "peak": [100, 115, 90, 105, 100, 115, 90, 105, 100, 115, 90, 105, 100, 115, 90, 105],
            "outro": [80, 65, 50, 35, 20, 15, 10, 5, 10, 15, 20, 25, 20, 15, 10, 5]
        }
        return min(127, patterns.get(section, [64] * 16)[step % 16])
    
    def get_cc2_value(section, step, has_kick):
        """CC2 = Bass ducking automation (Channel 1) - Rock-style pumping"""
        if has_kick:
            duck_patterns = {
                "intro": [110, 127, 127, 127],
                "build1": [90, 127, 127, 127],
                "verse1": [75, 127, 127, 127],
                "pre_chorus": [65, 127, 127, 127],
                "chorus1": [45, 127, 127, 127],
                "break1": [100, 127, 127, 127],
                "verse2": [70, 127, 127, 127],
                "build2": [55, 127, 127, 127],
                "chorus2": [40, 127, 127, 127],
                "epic_break": [95, 127, 127, 127],
                "epic_build": [35, 127, 127, 127],
                "peak": [25, 127, 127, 127],
                "outro": [85, 127, 127, 127]
            }
            return duck_patterns.get(section, [60, 127, 127, 127])[step % 4]
        return 127
    
    # Main generation loop
    for bar in range(total_bars):
        position = bar / total_bars
        section = get_section(position)
        bar_start_time = bar * beats_per_bar
        
        # Choose patterns based on section
        current_chords = epic_chord_progression if section in ["epic_break", "epic_build", "peak"] else chord_progression
        current_bass = epic_bass_pattern if section in ["chorus2", "epic_build", "peak"] else bass_pattern
        current_lead = epic_lead_pattern if section in ["epic_build", "peak", "chorus2"] else lead_pattern
        
        # Generate fills for this bar
        fills = generate_fill_events(bar_start_time, section) if should_add_fill(position) else []
        
        # Process each 16th note step
        for step in range(16):
            beat_time = bar_start_time + (step / 4.0)
            chord_idx = (bar // 2) % len(current_chords)
            chord = current_chords[chord_idx]
            
            # DRUMS (Track 3, Channel 9) - Rock-influenced house beat
            if step % 4 == 0:  # Four-on-the-floor kick
                kick_vol = get_vol(position, 105, 127)
                midi.addNote(3, 9, 36, beat_time, 0.1, kick_vol)
            
            if step % 8 == 4:  # Snare on 2 and 4 (rock backbeat)
                snare_vol = get_vol(position, 95, 120)
                midi.addNote(3, 9, 38, beat_time, 0.1, snare_vol)
            
            # Hi-hats with rock attitude
            if section not in ["intro", "break1", "epic_break"]:
                if hihat_pattern[step % len(hihat_pattern)] > 0.6:
                    hihat_vol = int(get_vol(position, 55, 80) * hihat_pattern[step % len(hihat_pattern)])
                    midi.addNote(3, 9, 42, beat_time, 0.08, hihat_vol)
            
            # Open hi-hat for epic moments
            if section in ["epic_build", "peak"] and step % 8 == 6:
                open_hihat_vol = get_vol(position, 75, 100)
                midi.addNote(3, 9, 46, beat_time, 0.2, open_hihat_vol)
            
            # BASS (Track 1, Channel 1) - Driving Zeppelin-inspired bassline
            if section not in ["intro"]:
                bass_note_offset = current_bass[step % len(current_bass)]
                if bass_note_offset is not None:
                    bass_note = root_note + bass_note_offset - 12  # One octave down
                    if 0 <= bass_note <= 127:
                        bass_vol = get_vol(position, 90, 115)
                        midi.addNote(1, 1, bass_note, beat_time, 0.25, bass_vol)
            
            # LEAD SYNTH (Track 0, Channel 0) - Zeppelin riffs as house leads
            if section in ["verse1", "verse2", "chorus1", "chorus2", "epic_build", "peak"]:
                if step % 2 == 0:  # 8th note riffing
                    lead_note_offset = current_lead[step // 2 % len(current_lead)]
                    if lead_note_offset is not None:
                        lead_note = root_note + lead_note_offset
                        if 0 <= lead_note <= 127:
                            lead_vol = get_vol(position, 75, 105)
                            midi.addNote(0, 0, lead_note, beat_time, 0.35, lead_vol)
            
            # PIANO/STABS (Track 2, Channel 2) - Power chord stabs
            if section in ["pre_chorus", "chorus1", "chorus2", "epic_build", "peak"]:
                if stab_pattern[step % len(stab_pattern)]:
                    for note_offset in chord[:3]:  # Use first 3 notes of chord
                        stab_note = root_note + note_offset + 12  # One octave up
                        if 0 <= stab_note <= 127:
                            stab_vol = get_vol(position, 80, 110)
                            midi.addNote(2, 2, stab_note, beat_time, 0.2, stab_vol)
            
            # Cowbell - DFA signature (more prominent in epic sections)
            if section in ["chorus1", "chorus2", "epic_build", "peak"] and step % 8 == 6:
                cowbell_vol = get_vol(position, 80, 105)
                midi.addNote(3, 9, 56, beat_time, 0.12, cowbell_vol)
            
            # Crash cymbals for epic moments
            if section in ["epic_build", "peak"] and bar % 8 == 0 and step == 0:
                crash_vol = get_vol(position, 100, 127)
                midi.addNote(3, 9, 49, beat_time, 0.5, crash_vol)
            
            # CC AUTOMATION - Epic sweeps and dramatic ducking
            # CC1: Filter automation on Lead Synth (Channel 0)
            cc1_val = get_cc1_value(section, step)
            midi.addControllerEvent(0, 0, beat_time, 1, cc1_val)
            
            # CC2: Bass ducking automation (Channel 1)
            has_kick = (step % 4 == 0)
            cc2_val = get_cc2_value(section, step, has_kick)
            midi.addControllerEvent(1, 1, beat_time, 2, cc2_val)
        
        # Add fills for this bar
        for beat_time, note, length, vol in fills:
            midi.addNote(3, 9, note, beat_time, length, vol)
    
    # Create output directory
    os.makedirs("output", exist_ok=True)
    
    # Write MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    return True

def generate_led_zeppelin_remix():
    """Generate the Led Zeppelin DFA remix"""
    
    # Musical analysis: Zeppelin's epic rock + DFA disco-punk energy
    # Key: E minor (classic rock key, dark and powerful)
    # BPM: 128 (peak-time house energy for epic material)
    root_note = 52  # E3
    key_name = 'Em'
    bpm = 128
    
    # Generate 8-character filename reflecting source
    filename = f"zeppelinEm128.mid"
    
    try:
        success = create_led_zeppelin_dfa_remix(
            f"output/{filename}", 
            bpm=bpm, 
            length_minutes=7.5, 
            root_note=root_note
        )
        
        if success:
            print(f"✓ Successfully created: {filename}")
            print(f"✓ Musical interpretation: Zeppelin's epic riffs and blues-rock progressions")
            print(f"✓ DFA elements: Extended arrangement, dramatic builds, signature cowbell")
            print(f"✓ Rock influence: Power chord stabs, driving basslines, epic crashes")
            print(f"✓ Key: {key_name} (classic rock tonality)")
            print(f"✓ BPM: {bpm} (peak-time energy for epic material)")
            print(f"✓ Eurorack ready: CC1 epic filter sweeps, CC2 rock-style ducking")
            print(f"✓ File location: output/{filename}")
            return filename
        else:
            print("✗ Failed to create remix")
            return None
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return None

if __name__ == "__main__":
    print("DFA Remix Generator: Led Zeppelin")
    print("=" * 40)
    generate_led_zeppelin_remix()