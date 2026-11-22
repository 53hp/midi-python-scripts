from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_national_anthem_dfa_remix(output_file: str, bpm: int = 118, length_minutes: float = 6.0, root_note: int = 52):
    """
    Create a DFA-style remix of Radiohead's "National Anthem".
    
    Features include:
    - DFA disco-punk production style
    - Driving bassline inspired by the original's iconic bass
    - Atmospheric breakdown sections
    - Signature DFA percussion fills and cowbell
    - Extended club arrangement with proper builds
    
    Parameters:
    output_file (str): Path for the output MIDI file
    bpm (int): Tempo in beats per minute (restricted to 108, 118, or 128)
    length_minutes (float): Length of the remix in minutes
    root_note (int): Root note for the song (52 = E3, matches original key)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping (0-25 range only)
    midi.addProgramChange(0, 0, 0, 4)     # Track 0: Lead Synth (Electric Piano - Channel 0)
    midi.addProgramChange(1, 1, 0, 19)    # Track 1: Bass (Church Organ - Channel 1)
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Piano/Stabs (Acoustic Piano - Channel 2)
    # Track 3: Drums (Channel 9)
    
    # Calculate total bars for track length
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of National Anthem DFA remix at {bpm} BPM...")
    
    # National Anthem-inspired chord progression in E minor
    chord_progression = [
        [0, 3, 7],      # Em (E, G, B)
        [0, 3, 7],      # Em (E, G, B) - repeated for emphasis
        [-1, 2, 5],     # D#dim (D#, F#, A)
        [2, 5, 9]       # F#m (F#, A, C#)
    ]
    
    # Alternative progression for development sections
    alt_chord_progression = [
        [0, 3, 7, 10],  # Em7 (E, G, B, D)
        [5, 9, 12, 16], # Am7 (A, C, E, G)
        [7, 10, 14, 17],# Bm7 (B, D, F#, A)
        [2, 5, 9, 12]   # F#m7 (F#, A, C#, E)
    ]
    
    # Bass pattern inspired by National Anthem's iconic bassline - DFA disco-punk style
    bass_pattern = [
        0, 0, 2, 3, 5, 3, 2, 0,
        -2, -2, 0, 2, 3, 2, 0, -2
    ]
    
    # Alternative bass pattern for variation sections
    alt_bass_pattern = [
        0, 0, 0, -2, -2, -1, 0, 0,
        -2, -2, -2, 0, 0, 2, 3, 0
    ]
    
    # Lead synth pattern - one octave down from optimal range as required
    lead_pattern = [
        7, 10, 12, 10, 7, 5, 3, 5,
        7, 5, 3, 0, -2, 0, 3, 5
    ]
    
    # Piano/stab pattern - DFA disco-punk style
    piano_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 1, 0
    ]
    
    # Track structure for DFA remix - section-based dynamics
    sections = {
        "intro": (0.0, 0.12),       # Minimal intro - bass starts immediately
        "build1": (0.12, 0.22),     # First build
        "verse": (0.22, 0.35),      # Verse section 
        "chorus": (0.35, 0.50),     # Chorus with full arrangement
        "breakdown": (0.50, 0.62),  # Atmospheric breakdown
        "build2": (0.62, 0.72),     # Second build with tension
        "peak": (0.72, 0.88),       # Peak section - maximum energy
        "outro": (0.88, 1.0)        # Outro fade
    }
    
    # Define fill zones for DFA-style percussion fills
    fill_zones = [
        (0.21, 0.22),   # End of first build
        (0.34, 0.35),   # End of verse
        (0.49, 0.50),   # End of chorus
        (0.61, 0.62),   # End of breakdown
        (0.71, 0.72),   # End of second build
        (0.87, 0.88),   # End of peak
    ]
    
    # DFA-style percussion elements for fills
    fill_elements = [
        (37, 0.1, (80, 100)),  # Side stick
        (39, 0.15, (85, 110)), # Clap
        (43, 0.12, (75, 95)),  # Low tom
        (45, 0.12, (80, 100)), # Mid tom
        (48, 0.12, (75, 95)),  # High tom
        (56, 0.1, (70, 90)),   # Cowbell - DFA trademark!
        (54, 0.1, (65, 85)),   # Tambourine
    ]
    
    # 16-step CC automation patterns for eurorack optimization
    cc1_patterns = {
        "intro": [20, 25, 30, 25, 20, 15, 20, 25, 30, 35, 30, 25, 20, 25, 30, 35],
        "verse": [30, 40, 50, 40, 30, 20, 30, 40, 50, 60, 50, 40, 30, 40, 50, 60],
        "chorus": [40, 60, 80, 60, 40, 20, 40, 60, 80, 70, 60, 50, 40, 60, 80, 70],
        "breakdown": [10, 30, 50, 70, 90, 70, 50, 30, 10, 30, 50, 70, 90, 70, 50, 30],
        "build2": [30, 40, 50, 60, 70, 80, 70, 60, 50, 60, 70, 80, 90, 80, 70, 60],
        "peak": [60, 80, 90, 80, 60, 50, 60, 80, 90, 85, 80, 75, 60, 80, 90, 85]
    }
    
    cc2_patterns = {
        "intro": [110, 127, 110, 127, 110, 127, 110, 127, 110, 127, 110, 127, 110, 127, 110, 127],
        "verse": [90, 127, 90, 127, 90, 127, 90, 127, 90, 127, 90, 127, 90, 127, 90, 127],
        "chorus": [60, 127, 60, 127, 60, 127, 60, 127, 60, 127, 60, 127, 60, 127, 60, 127],
        "breakdown": [120, 127, 120, 127, 120, 127, 120, 127, 120, 127, 120, 127, 120, 127, 120, 127],
        "build2": [80, 127, 70, 127, 60, 127, 50, 127, 40, 127, 30, 127, 20, 127, 10, 127],
        "peak": [40, 127, 40, 127, 40, 127, 40, 127, 40, 127, 40, 127, 40, 127, 40, 127]
    }
    
    def get_section(pos):
        """Determine which section the current position is in"""
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "outro"
    
    def safe_vol(vol):
        """Ensure volume is within valid MIDI range (0-127)"""
        return max(0, min(127, int(vol)))
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position in the track"""
        return safe_vol(int(start + (pos * (end - start))))
    
    def is_in_fill_zone(pos):
        """Check if current position is in a fill zone"""
        for start, end in fill_zones:
            if start <= pos < end:
                return True
        return False
    
    # Pre-compute all patterns and timing for optimization
    event_count = 0
    max_events_per_step = 6  # Reduced density management
    
    # Track active notes to prevent overlaps
    active_notes = {0: {}, 1: {}, 2: {}, 3: {}}  # Track -> {note: end_time}
    
    def add_note_safe(track, channel, note, start_time, duration, volume):
        """Add note while checking for overlaps"""
        nonlocal event_count
        
        # Check if this note is already playing
        if note in active_notes[track]:
            # If note is still playing, don't add overlapping note
            if active_notes[track][note] > start_time:
                return False
        
        # Add the note
        midi.addNote(track, channel, note, start_time, duration, volume)
        active_notes[track][note] = start_time + duration
        event_count += 1
        return True
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_section(position)
        
        # Log progress every 20 bars
        if bar % 20 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Get current chord based on progression
        chord_index = bar % len(chord_progression)
        if section in ["breakdown", "build2"]:
            current_chord = alt_chord_progression[chord_index]
        else:
            current_chord = chord_progression[chord_index]
        
        # Add CC automation - 16-step per bar for eurorack optimization
        cc1_pattern = cc1_patterns.get(section, cc1_patterns["intro"])
        cc2_pattern = cc2_patterns.get(section, cc2_patterns["intro"])
        
        for step in range(16):
            cc_time = time + step * 0.25
            
            # CC1 - Creative Filter Control (Channel 0 = Device Channel 1)
            midi.addControllerEvent(0, 0, cc_time, 1, cc1_pattern[step])
            
            # CC2 - Bass Ducking Control (Channel 1 = Device Channel 2)  
            midi.addControllerEvent(1, 1, cc_time, 2, cc2_pattern[step])
        
        # Add atmospheric chord pads - reduced overlap
        if bar % 2 == 0:  # Only every other bar to reduce density
            for step in range(4):  # Reduced from 8 to 4
                beat_time = time + step * 1.0  # Whole notes instead of half notes
                
                if section in ["intro", "verse", "chorus", "peak"]:
                    pad_vol = get_vol(position, 60, 80)
                    for note_idx, note in enumerate(current_chord[:2]):  # Only 2 notes
                        pad_note = root_note + note
                        if 0 <= pad_note <= 127:
                            note_vol = safe_vol(pad_vol - (note_idx * 8))
                            add_note_safe(0, 0, pad_note, beat_time, 0.9, note_vol)  # Shorter duration
                
                elif section == "breakdown":
                    # Atmospheric breakdown with wider voicing
                    pad_vol = get_vol(position, 70, 90)
                    for note_idx, note in enumerate(current_chord[:2]):  # Reduced notes
                        pad_note = root_note + note + (note_idx % 2) * 12
                        if 0 <= pad_note <= 127:
                            note_vol = safe_vol(pad_vol - (note_idx * 6))
                            add_note_safe(0, 0, pad_note, beat_time, 0.9, note_vol)
        
        # Add piano/synth stabs - more spaced out
        for step in range(16):
            if piano_pattern[step % len(piano_pattern)] == 1:
                beat_time = time + step * 0.25
                
                if section in ["chorus", "peak", "build2"]:
                    stab_vol = get_vol(position, 85, 100)
                    # Only use root note for stabs to avoid overlaps
                    stab_note = root_note + current_chord[0] + 12
                    if 0 <= stab_note <= 127:
                        add_note_safe(2, 2, stab_note, beat_time, 0.08, stab_vol)  # Very short
        
        # Add lead synth - one octave down from optimal range, reduced density
        for step in range(16):
            if step % 8 == 0 and section in ["verse", "chorus", "peak"]:  # Reduced from every 4 to every 8
                beat_time = time + step * 0.25
                lead_vol = get_vol(position, 70, 85)
                
                lead_idx = step // 8 % len(lead_pattern)
                lead_note = root_note + lead_pattern[lead_idx] - 12  # One octave down
                if 0 <= lead_note <= 127:
                    add_note_safe(0, 0, lead_note, beat_time, 0.6, lead_vol)  # Shorter duration
        
        # Generate DFA-style fills for this bar - reduced quantity
        fills = []
        if is_in_fill_zone(position):
            # Generate 1-2 fill hits per bar in fill zones (reduced from 2-4)
            num_fills = random.randint(1, 2)
            used_times = set()
            for _ in range(num_fills):
                # Quantize fill times to avoid conflicts
                fill_step = random.choice([1, 3, 5, 7, 9, 11, 13, 15])  # Only odd steps
                fill_time = time + fill_step * 0.25
                
                if fill_time not in used_times:
                    used_times.add(fill_time)
                    fill_element = random.choice(fill_elements)
                    note, length, vol_range = fill_element
                    volume = random.randint(vol_range[0], vol_range[1])
                    fills.append((fill_time, note, length, volume))
        
        # Process each 16th note for rhythm section
        for step in range(16):
            beat_time = time + step * 0.25
            step_events = 0
            
            # Bass - present from beginning (priority 1)
            if step % 2 == 0 and step_events < max_events_per_step:
                bass_vol = get_vol(position, 95, 115)
                
                # Choose pattern based on section
                if section in ["chorus", "peak", "outro"]:
                    bass_idx = step // 2 % len(bass_pattern)
                    bass_offset = bass_pattern[bass_idx]
                else:
                    bass_idx = step // 2 % len(alt_bass_pattern)
                    bass_offset = alt_bass_pattern[bass_idx]
                
                bass_note = root_note + bass_offset - 12  # Bass octave
                if 0 <= bass_note <= 127:
                    if add_note_safe(1, 1, bass_note, beat_time, 0.18, bass_vol):  # Slightly shorter
                        step_events += 1
            
            # DRUMS - Priority 1 elements
            drum_channel = 9
            
            if section != "breakdown" or (section == "breakdown" and position > sections[section][0] + 0.6 * (sections[section][1] - sections[section][0])):
                # Kick drum - four on the floor (priority 1)
                if step % 4 == 0 and step_events < max_events_per_step:
                    kick_vol = 110
                    if add_note_safe(3, drum_channel, 36, beat_time, 0.08, kick_vol):  # Shorter drums
                        step_events += 1
                
                # Snare on 2 and 4 (priority 1)
                if step in [4, 12] and step_events < max_events_per_step:
                    snare_vol = 95
                    if add_note_safe(3, drum_channel, 38, beat_time, 0.08, snare_vol):
                        step_events += 1
                
                # Hi-hats (priority 1) - reduced density
                if step % 4 == 2 and step_events < max_events_per_step:  # Only on offbeats
                    hat_vol = 85
                    if add_note_safe(3, drum_channel, 42, beat_time, 0.06, hat_vol):
                        step_events += 1
                
                # Open hi-hat accents (lower priority) - more spaced
                if section in ["chorus", "peak"] and step == 14 and step_events < max_events_per_step:
                    open_hat_vol = 80
                    if add_note_safe(3, drum_channel, 46, beat_time, 0.12, open_hat_vol):
                        step_events += 1
                
                # Cowbell - DFA trademark (lower priority) - less frequent
                if section in ["peak"] and step == 6 and bar % 4 == 0 and step_events < max_events_per_step:
                    cowbell_vol = 75
                    if add_note_safe(3, drum_channel, 56, beat_time, 0.08, cowbell_vol):
                        step_events += 1
        
        # Add DFA-style fills for this bar
        for beat_time, note, length, vol in fills:
            add_note_safe(3, 9, note, beat_time, length, vol)
    
    # Create output directory
    os.makedirs("output/remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    print(f"Total events generated: {event_count}")
    
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_national_anthem_dfa_remix(bpm=118, length_minutes=6.0):
    """Generate a DFA-style remix of Radiohead's 'National Anthem'"""
    
    try:
        # Validate BPM - only 108, 118, or 128 allowed
        valid_bpms = [108, 118, 128]
        if bpm not in valid_bpms:
            print(f"Invalid BPM {bpm}. Defaulting to 118 BPM (disco-punk tempo).")
            bpm = 118
        
        # E minor key (original key of National Anthem)
        root_note = 52  # E3
        key_name = 'Em'
        
        # Generate filename: [8chars][key][bpm].mid
        filename = f"output/remixes/anthemEmDFA{key_name}{bpm}.mid"
        
        success = create_national_anthem_dfa_remix(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created DFA remix of National Anthem in {key_name} at {bpm} BPM")
            print(f"Musical interpretation: Transformed National Anthem's iconic bassline into disco-punk driving rhythm")
            print(f"DFA elements: Cowbell accents, atmospheric breakdowns, filter automation, extended club arrangement")
            print(f"BPM choice: {bpm} provides the perfect disco-punk energy for the original's dark intensity")
            return filename
        else:
            print("Failed to create track.")
            return None
    
    except Exception as e:
        print(f"Error in generation: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting DFA remix of Radiohead's National Anthem...")
    selected_bpm = 118  # Disco-punk tempo perfect for National Anthem
    filename = generate_national_anthem_dfa_remix(bpm=selected_bpm, length_minutes=6.0)
    if filename:
        print(f"Track created successfully: {filename}")
    else:
        print("Failed to create track.")