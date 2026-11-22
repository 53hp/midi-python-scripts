from midiutil import MIDIFile
import random
import os

def create_offspring_dfa_remix(output_file: str, bpm: int = 118, length_minutes: float = 5.8, root_note: int = 50):
    """
    Create a DFA-style remix inspired by The Offspring's punk-pop energy.
    
    Captures:
    - Offspring's catchy punk-pop progressions and melodic hooks
    - Fast-paced energy with memorable riffs
    - DFA's disco-punk transformation with driving beats
    - Pop sensibility meets underground house attitude
    """
    # Create MIDI file with 4 tracks (format 1 as specified)
    midi = MIDIFile(4, file_format=1)
    
    # Set tempo on all tracks
    for track in range(4):
        midi.addTempo(track, 0, bpm)
    
    # Instrument assignments (0-25 range only)
    midi.addProgramChange(0, 0, 0, 24)    # Track 0: Lead Synth (Distorted Guitar)
    midi.addProgramChange(1, 1, 0, 3)     # Track 1: Bass (Electric Bass)
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Piano/Stabs (Acoustic Piano)
    # Track 3: Drums (Channel 9)
    
    # Pre-compute timing and patterns for optimization
    beats_per_bar = 4
    steps_per_beat = 4
    total_bars = int((length_minutes * 60) / (beats_per_bar * 60/bpm))
    
    # Offspring-inspired punk-pop progression in D major ("Come Out and Play" style)
    # Catchy, uplifting punk progressions with pop sensibility
    chord_progression = [
        [0, 4, 7],      # D major (D, F#, A)
        [7, 11, 14],    # A major (A, C#, E)
        [5, 9, 12],     # G major (G, B, D)
        [2, 5, 9]       # E minor (E, G, B)
    ]
    
    # Alt progression for chorus sections (more driving)
    chorus_chord_progression = [
        [0, 4, 7, 11],  # Dmaj7
        [7, 11, 14, 17],# Amaj7
        [5, 9, 12, 16], # Gmaj7
        [2, 5, 9, 12]   # Em7
    ]
    
    # Main bass pattern (Offspring's punchy, melodic basslines)
    bass_pattern = [
        0, 0, 7, 0, 5, 0, 7, 0,
        0, 0, 5, 0, 2, 0, 5, 0
    ]
    
    # Driving bass for chorus sections
    chorus_bass_pattern = [
        0, 7, 0, 5, 0, 7, 0, 2,
        0, 5, 0, 7, 0, 5, 0, 0
    ]
    
    # Lead synth pattern (adapted from Offspring's catchy guitar riffs)
    lead_pattern = [
        7, 9, 11, 9, 7, 4, 7, 9,
        11, 14, 12, 9, 7, 4, 2, 0
    ]
    
    # Chorus lead pattern (more anthemic)
    chorus_lead_pattern = [
        14, 16, 18, 16, 14, 11, 14, 16,
        18, 21, 19, 16, 14, 11, 9, 7
    ]
    
    # Stab pattern for punk-pop energy
    stab_pattern = [
        1, 0, 1, 0, 1, 0, 1, 0,
        1, 0, 1, 0, 1, 0, 1, 0
    ]
    
    # Hi-hat pattern with punk attitude
    hihat_pattern = [
        1.0, 0.8, 1.0, 0.8, 1.0, 0.8, 1.0, 0.8,
        1.0, 0.8, 1.0, 0.8, 1.0, 0.8, 1.0, 0.8
    ]
    
    # DFA remix structure optimized for Offspring's energy
    sections = {
        "intro": (0.0, 0.08),
        "build1": (0.08, 0.16),
        "verse1": (0.16, 0.28),
        "pre_chorus": (0.28, 0.34),
        "chorus1": (0.34, 0.46),
        "breakdown": (0.46, 0.52),
        "verse2": (0.52, 0.64),
        "build2": (0.64, 0.70),
        "chorus2": (0.70, 0.82),
        "bridge": (0.82, 0.88),
        "peak": (0.88, 0.94),
        "outro": (0.94, 1.0)
    }
    
    # DFA fill zones for punk energy bursts
    fill_zones = [
        (0.15, 0.16), (0.27, 0.28), (0.33, 0.34),
        (0.45, 0.46), (0.51, 0.52), (0.63, 0.64),
        (0.69, 0.70), (0.81, 0.82), (0.87, 0.88),
        (0.93, 0.94)
    ]
    
    # Punk-pop influenced fill elements
    fill_elements = [
        (37, 0.08, (75, 95)),  # Side stick
        (39, 0.12, (85, 110)), # Clap
        (43, 0.1, (70, 90)),   # Low tom
        (45, 0.1, (75, 95)),   # Mid tom
        (48, 0.1, (80, 100)),  # High tom
        (56, 0.08, (70, 85)),  # Cowbell
        (49, 0.12, (85, 105)), # Crash cymbal
        (44, 0.06, (60, 75)),  # Pedal hi-hat
        (54, 0.08, (65, 80))   # Tambourine
    ]
    
    def get_section(position):
        for section_name, (start, end) in sections.items():
            if start <= position < end:
                return section_name
        return "outro"
    
    def get_vol(position, base_min, base_max):
        section = get_section(position)
        multipliers = {
            "intro": 0.6, "build1": 0.75, "verse1": 0.85, "pre_chorus": 0.9,
            "chorus1": 1.0, "breakdown": 0.45, "verse2": 0.85, "build2": 0.95,
            "chorus2": 1.0, "bridge": 0.7, "peak": 1.0, "outro": 0.65
        }
        mult = multipliers.get(section, 0.8)
        return int((base_min + random.uniform(0, base_max - base_min)) * mult)
    
    def should_add_fill(position):
        return any(start <= position < end for start, end in fill_zones)
    
    def generate_fill_events(bar_start_time, section):
        fills = []
        if random.random() < 0.8:  # 80% chance of fill
            # More energetic fills for punk sections
            num_hits = random.randint(3, 6) if section in ["pre_chorus", "build2", "peak"] else random.randint(2, 4)
            for _ in range(num_hits):
                offset = random.uniform(0, 4.0)
                element = random.choice(fill_elements)
                note, length, vol_range = element
                volume = random.randint(*vol_range)
                fills.append((bar_start_time + offset, note, length, volume))
        return fills
    
    # Pre-compute CC automation patterns (16-step per bar)
    def get_cc1_value(section, step):
        """CC1 = Filter automation for Lead Synth (Channel 0) - Punk-pop energy"""
        patterns = {
            "intro": [25, 30, 35, 40, 35, 30, 25, 20, 25, 30, 35, 40, 35, 30, 25, 20],
            "build1": [40, 50, 60, 70, 60, 50, 40, 30, 40, 50, 60, 70, 60, 50, 40, 30],
            "verse1": [50, 55, 45, 60, 50, 55, 45, 60, 50, 55, 45, 60, 50, 55, 45, 60],
            "pre_chorus": [60, 70, 80, 90, 80, 70, 60, 50, 60, 70, 80, 90, 80, 70, 60, 50],
            "chorus1": [80, 90, 95, 90, 80, 70, 80, 90, 80, 90, 95, 90, 80, 70, 80, 90],
            "breakdown": [20, 30, 40, 50, 60, 70, 80, 90, 80, 70, 60, 50, 40, 30, 20, 10],
            "verse2": [55, 60, 50, 65, 55, 60, 50, 65, 55, 60, 50, 65, 55, 60, 50, 65],
            "build2": [65, 75, 85, 95, 85, 75, 65, 55, 65, 75, 85, 95, 85, 75, 65, 55],
            "chorus2": [85, 95, 100, 95, 85, 75, 85, 95, 85, 95, 100, 95, 85, 75, 85, 95],
            "bridge": [30, 45, 60, 75, 90, 75, 60, 45, 30, 45, 60, 75, 90, 75, 60, 45],
            "peak": [95, 105, 85, 100, 95, 105, 85, 100, 95, 105, 85, 100, 95, 105, 85, 100],
            "outro": [70, 55, 40, 25, 15, 10, 5, 5, 10, 15, 20, 25, 20, 15, 10, 5]
        }
        return min(127, patterns.get(section, [64] * 16)[step % 16])
    
    def get_cc2_value(section, step, has_kick):
        """CC2 = Bass ducking automation (Channel 1) - Punk-pop pumping"""
        if has_kick:
            duck_patterns = {
                "intro": [100, 127, 127, 127],
                "build1": [80, 127, 127, 127],
                "verse1": [70, 127, 127, 127],
                "pre_chorus": [60, 127, 127, 127],
                "chorus1": [50, 127, 127, 127],
                "breakdown": [95, 127, 127, 127],
                "verse2": [65, 127, 127, 127],
                "build2": [55, 127, 127, 127],
                "chorus2": [45, 127, 127, 127],
                "bridge": [75, 127, 127, 127],
                "peak": [35, 127, 127, 127],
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
        current_chords = chorus_chord_progression if section in ["chorus1", "chorus2", "peak"] else chord_progression
        current_bass = chorus_bass_pattern if section in ["chorus1", "chorus2", "peak"] else bass_pattern
        current_lead = chorus_lead_pattern if section in ["chorus1", "chorus2", "peak"] else lead_pattern
        
        # Generate fills for this bar
        fills = generate_fill_events(bar_start_time, section) if should_add_fill(position) else []
        
        # Process each 16th note step
        for step in range(16):
            beat_time = bar_start_time + (step / 4.0)
            chord_idx = (bar // 2) % len(current_chords)
            chord = current_chords[chord_idx]
            
            # DRUMS (Track 3, Channel 9) - Punk-pop meets house
            if step % 4 == 0:  # Four-on-the-floor kick
                kick_vol = get_vol(position, 100, 127)
                midi.addNote(3, 9, 36, beat_time, 0.1, kick_vol)
            
            if step % 8 == 4:  # Snare on 2 and 4 (punk backbeat)
                snare_vol = get_vol(position, 90, 115)
                midi.addNote(3, 9, 38, beat_time, 0.1, snare_vol)
            
            # Hi-hats with punk energy
            if section not in ["intro", "breakdown"]:
                if hihat_pattern[step % len(hihat_pattern)] > 0.7:
                    hihat_vol = int(get_vol(position, 50, 75) * hihat_pattern[step % len(hihat_pattern)])
                    midi.addNote(3, 9, 42, beat_time, 0.06, hihat_vol)
            
            # Open hi-hat for emphasis
            if section in ["chorus1", "chorus2", "peak"] and step % 8 == 6:
                open_hihat_vol = get_vol(position, 65, 85)
                midi.addNote(3, 9, 46, beat_time, 0.15, open_hihat_vol)
            
            # BASS (Track 1, Channel 1) - Offspring's melodic basslines
            if section not in ["intro"]:
                bass_note_offset = current_bass[step % len(current_bass)]
                if bass_note_offset is not None:
                    bass_note = root_note + bass_note_offset - 12  # One octave down
                    if 0 <= bass_note <= 127:
                        bass_vol = get_vol(position, 85, 110)
                        midi.addNote(1, 1, bass_note, beat_time, 0.2, bass_vol)
            
            # LEAD SYNTH (Track 0, Channel 0) - Catchy Offspring riffs
            if section in ["verse1", "verse2", "chorus1", "chorus2", "bridge", "peak"]:
                if step % 2 == 0:  # 8th note patterns
                    lead_note_offset = current_lead[step // 2 % len(current_lead)]
                    if lead_note_offset is not None:
                        lead_note = root_note + lead_note_offset
                        if 0 <= lead_note <= 127:
                            lead_vol = get_vol(position, 70, 95)
                            midi.addNote(0, 0, lead_note, beat_time, 0.3, lead_vol)
            
            # PIANO/STABS (Track 2, Channel 2) - Pop-punk chord stabs
            if section in ["pre_chorus", "chorus1", "chorus2", "build2", "peak"]:
                if stab_pattern[step % len(stab_pattern)]:
                    for note_offset in chord[:3]:  # Use first 3 notes of chord
                        stab_note = root_note + note_offset + 12  # One octave up
                        if 0 <= stab_note <= 127:
                            stab_vol = get_vol(position, 75, 100)
                            midi.addNote(2, 2, stab_note, beat_time, 0.15, stab_vol)
            
            # Cowbell - DFA signature with punk attitude
            if section in ["chorus1", "chorus2", "peak"] and step % 8 == 6:
                cowbell_vol = get_vol(position, 70, 90)
                midi.addNote(3, 9, 56, beat_time, 0.1, cowbell_vol)
            
            # Tambourine for pop-punk flavor
            if section in ["chorus1", "chorus2"] and step % 4 == 2:
                tamb_vol = get_vol(position, 60, 80)
                midi.addNote(3, 9, 54, beat_time, 0.08, tamb_vol)
            
            # Crash cymbal for section emphasis
            if section in ["chorus1", "chorus2", "peak"] and bar % 8 == 0 and step == 0:
                crash_vol = get_vol(position, 90, 115)
                midi.addNote(3, 9, 49, beat_time, 0.3, crash_vol)
            
            # CC AUTOMATION - Energetic punk-pop filtering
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

def generate_offspring_remix():
    """Generate The Offspring DFA remix"""
    
    # Musical analysis: Offspring's punk-pop energy + DFA disco-punk
    # Key: D major (uplifting punk-pop key, bright and energetic)
    # BPM: 118 (classic DFA tempo, energetic but danceable)
    root_note = 50  # D3
    key_name = 'D'
    bpm = 118
    
    # Generate 8-character filename reflecting source
    filename = f"offsprinD118.mid"
    
    try:
        success = create_offspring_dfa_remix(
            f"output/{filename}", 
            bpm=bpm, 
            length_minutes=5.8, 
            root_note=root_note
        )
        
        if success:
            print(f"✓ Successfully created: {filename}")
            print(f"✓ Musical interpretation: Offspring's catchy punk-pop riffs and progressions")
            print(f"✓ DFA elements: Disco-punk energy, driving beats, signature filtering")
            print(f"✓ Pop-punk influence: Melodic basslines, anthemic choruses, tambourine accents")
            print(f"✓ Key: {key_name} major (bright, uplifting punk-pop energy)")
            print(f"✓ BPM: {bpm} (classic DFA house tempo)")
            print(f"✓ Eurorack ready: CC1 energetic filter sweeps, CC2 punchy ducking")
            print(f"✓ File location: output/{filename}")
            return filename
        else:
            print("✗ Failed to create remix")
            return None
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return None

if __name__ == "__main__":
    print("DFA Remix Generator: The Offspring")
    print("=" * 40)
    generate_offspring_remix()