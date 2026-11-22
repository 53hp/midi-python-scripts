from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_dfa_style_remix(output_file: str, bpm: int = 118, length_minutes: float = 5.0, root_note: int = 50):
    """
    Create a DFA-style remix of a jazz hip-hop track.
    
    Features disco-punk elements, driving basslines, cowbell, and dance floor energy
    characteristic of DFA Records productions.
    
    Parameters:
    output_file (str): Path for the output MIDI file
    bpm (int): Tempo in beats per minute (118 BPM works well for disco-punk)
    length_minutes (float): Length of the track in minutes
    root_note (int): Root note for the song (50 = D3)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping (DFA-style)
    midi.addProgramChange(0, 0, 0, 81)    # Track 0: Synth Lead (Device ch 1)
    midi.addProgramChange(1, 1, 0, 38)    # Track 1: Synth Bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Piano/Stabs (Device ch 3)
    # Track 3: Drums (Device ch 10)
    
    # Calculate total bars based on song length and tempo
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # Chord progression - adapted from jazz progression but simplified for disco-punk
    chord_progression = [
        [0, 4, 7, 11],    # Dmaj7 (D, F#, A, C#)
        [-2, 2, 5, 9],    # Cmaj7 (C, E, G, B)
        [-4, 0, 3, 7],    # Bbmaj7 (Bb, D, F, A)
        [-5, -1, 2, 5]    # Am7 (A, C, E, G)
    ]
    
    # Simplified chord progression for DFA-style stabs
    disco_chord_progression = [
        [0, 4, 7],       # D major
        [-2, 2, 5],      # C major
        [-4, 0, 3],      # Bb major
        [-5, -1, 2]      # A minor
    ]
    
    # Synth lead pattern - angular, post-punk style
    lead_pattern = [
        0, -999, 7, -999, 4, -999, 11, -999,
        0, -999, 4, -999, 7, -999, 11, -999
    ]
    
    # Secondary lead pattern for variation
    alt_lead_pattern = [
        7, 4, 0, 4, 7, 11, 7, 4,
        0, -5, 0, 4, 7, 4, 0, -5
    ]
    
    # Disco-punk bassline pattern - driving and energetic
    bass_pattern = [
        0, 0, 0, 0, 7, 7, 7, 7,
        0, 0, 0, 0, 7, 7, 0, 0
    ]
    
    # Alternative bass pattern for breakdowns
    alt_bass_pattern = [
        0, 0, 7, 0, 0, 0, 7, 0, 
        0, 0, 7, 0, 0, 7, 5, 0
    ]
    
    # Piano/synth stab pattern
    stab_pattern = [
        1, 0, 0, 0, 1, 0, 0, 0,
        1, 0, 0, 0, 1, 0, 1, 0
    ]
    
    # Track structure - DFA-style arrangement
    sections = {
        "intro": (0.0, 0.12),        # DJ-friendly intro
        "build1": (0.12, 0.25),      # First build section
        "groove1": (0.25, 0.40),     # First main groove
        "breakdown": (0.40, 0.55),   # Filtered breakdown 
        "build2": (0.55, 0.65),      # Second build
        "groove2": (0.65, 0.85),     # Main groove with variations
        "outro": (0.85, 1.0)         # Extended outro for DJ mixing
    }
    
    # Define where random cowbell fills should occur - classic DFA element
    fill_zones = [
        (0.23, 0.25),   # End of first build
        (0.38, 0.40),   # End of first groove
        (0.63, 0.65),   # End of second build
        (0.83, 0.85)    # End of second groove
    ]
    
    def is_in_fill_zone(pos):
        """Determine if the current position is in a fill zone"""
        for start, end in fill_zones:
            if start <= pos < end:
                return True
        return False
    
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
        return safe_vol(start + (pos * (end - start)))
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_section(position)
        
        # Log progress every 10 bars
        if bar % 10 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Get current chord based on section
        chord_index = bar % 4
        current_chord = chord_progression[chord_index]
        current_simple_chord = disco_chord_progression[chord_index]
        
        # Process each 16th note in the bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # SYNTH STABS - Track 2 - DFA-style piano/synth stabs
            if stab_pattern[step] == 1:
                # Different stab handling per section
                if section == "intro":
                    # Filter-like buildup of stabs
                    if bar > total_bars * 0.06:  # Start after a few bars
                        section_progress = position / 0.12  # Progress through intro
                        stab_vol = get_vol(section_progress, 60, 80)
                        
                        # Add simple chord stabs
                        for note_idx, note in enumerate(current_simple_chord):
                            stab_note = root_note + note + 12  # Up an octave
                            if 0 <= stab_note <= 127:
                                note_vol = safe_vol(stab_vol - (note_idx * 5))
                                midi.addNote(2, 2, stab_note, beat_time, 0.2, note_vol)
                
                elif section in ["groove1", "groove2"]:
                    # Full disco-punk stabs in main groove
                    stab_vol = get_vol(position, 80, 100)
                    
                    for note_idx, note in enumerate(current_simple_chord):
                        stab_note = root_note + note + 12
                        if 0 <= stab_note <= 127:
                            timing_offset = random.uniform(-0.01, 0.01)  # Slight timing variation
                            velocity_var = random.randint(-5, 5)
                            note_vol = safe_vol(stab_vol - (note_idx * 5) + velocity_var)
                            
                            # Shorter stabs for disco-punk feel
                            note_length = 0.15
                            midi.addNote(2, 2, stab_note, beat_time + timing_offset, note_length, note_vol)
                
                elif section in ["build1", "build2"]:
                    # Rising filter effect on stabs
                    section_start = 0.12 if section == "build1" else 0.55
                    section_end = 0.25 if section == "build1" else 0.65
                    section_progress = (position - section_start) / (section_end - section_start)
                    
                    stab_vol = get_vol(section_progress, 70, 90)
                    
                    # Rising intensity with more notes as we progress
                    num_notes = 1 + int(section_progress * 3)  # 1 to 4 notes as we build
                    
                    for note_idx, note in enumerate(current_simple_chord[:num_notes]):
                        stab_note = root_note + note + 12
                        if 0 <= stab_note <= 127:
                            note_vol = safe_vol(stab_vol - (note_idx * 5))
                            midi.addNote(2, 2, stab_note, beat_time, 0.2, note_vol)
                
                elif section == "breakdown":
                    # Sparse, filtered stabs
                    if step == 0:  # Only on downbeat
                        stab_vol = get_vol(position, 65, 85)
                        
                        # Just two notes for minimal feel
                        for note_idx, note in enumerate(current_simple_chord[:2]):
                            stab_note = root_note + note + 12
                            if 0 <= stab_note <= 127:
                                note_vol = safe_vol(stab_vol - (note_idx * 8))
                                midi.addNote(2, 2, stab_note, beat_time, 0.5, note_vol)
                
                elif section == "outro":
                    # Gradually simplifying stabs
                    if step == 0:  # Just downbeats in outro
                        fade_progress = (position - 0.85) / 0.15
                        fade_factor = 1.0 - fade_progress
                        stab_vol = safe_vol(get_vol(position, 75, 90) * fade_factor)
                        
                        # Reduce number of notes as we fade
                        num_notes = max(1, 3 - int(fade_progress * 3))
                        
                        for note_idx, note in enumerate(current_simple_chord[:num_notes]):
                            stab_note = root_note + note + 12
                            if 0 <= stab_note <= 127:
                                note_vol = safe_vol(stab_vol - (note_idx * 5))
                                midi.addNote(2, 2, stab_note, beat_time, 0.3, note_vol)
            
            # BASS - Track 1 - driving disco-punk bassline
            if section == "intro":
                # Gradual introduction of bassline
                if step % 4 == 0 and bar > total_bars * 0.04:  # Start with quarter notes
                    section_progress = position / 0.12
                    bass_vol = get_vol(section_progress, 70, 90)
                    
                    bass_note = root_note + current_simple_chord[0] - 12  # Root note, down an octave
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
            
            elif section in ["groove1", "groove2"]:
                # Full driving bassline
                if step % 2 == 0:  # 8th notes for disco energy
                    bass_vol = get_vol(position, 90, 110)
                    
                    # Use different pattern in second groove for variation
                    current_pattern = alt_bass_pattern if section == "groove2" else bass_pattern
                    bass_idx = step // 2 % len(current_pattern)
                    bass_offset = current_pattern[bass_idx]
                    
                    # Calculate actual note based on chord
                    if bass_offset == 0:
                        bass_note = root_note + current_simple_chord[0] - 12
                    else:
                        bass_note = root_note + bass_offset - 12
                    
                    if 0 <= bass_note <= 127:
                        velocity_var = random.randint(-5, 5)
                        note_vol = safe_vol(bass_vol + velocity_var)
                        
                        # Slightly shorter notes for punchy disco bass
                        note_length = 0.18
                        midi.addNote(1, 1, bass_note, beat_time, note_length, note_vol)
            
            elif section in ["build1", "build2"]:
                # Filtering bassline build
                if step % 2 == 0:  # 8th notes
                    section_start = 0.12 if section == "build1" else 0.55
                    section_end = 0.25 if section == "build1" else 0.65
                    section_progress = (position - section_start) / (section_end - section_start)
                    
                    bass_vol = get_vol(section_progress, 80, 100)
                    
                    # Simplified pattern during build
                    if step % 4 == 0 or section_progress > 0.5:  # Add notes as we build
                        bass_note = root_note + current_simple_chord[0] - 12
                        if 0 <= bass_note <= 127:
                            midi.addNote(1, 1, bass_note, beat_time, 0.2, bass_vol)
            
            elif section == "breakdown":
                # Minimal bassline with filter
                if step % 8 == 0:  # Sparse, just on main beats
                    bass_vol = get_vol(position, 75, 90)
                    bass_note = root_note + current_simple_chord[0] - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.5, bass_vol)
            
            elif section == "outro":
                # Gradual simplification
                if step % 2 == 0 and random.random() > (position - 0.85) / 0.15:  # Increasingly sparse
                    fade_factor = 1.0 - ((position - 0.85) / 0.15)
                    bass_vol = safe_vol(get_vol(position, 85, 100) * fade_factor)
                    
                    bass_idx = step // 2 % len(bass_pattern)
                    bass_offset = bass_pattern[bass_idx]
                    
                    if bass_offset == 0:
                        bass_note = root_note + current_simple_chord[0] - 12
                    else:
                        bass_note = root_note + bass_offset - 12
                    
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.2, bass_vol)
            
            # SYNTH LEAD - Track 0 - disco-punk lead elements
            
            # Different lead handling per section
            if section == "intro":
                # Minimal lead hints
                if bar > total_bars * 0.08 and step % 8 == 0:
                    lead_vol = get_vol(position, 65, 80)
                    lead_idx = step // 8
                    lead_offset = lead_pattern[lead_idx * 8]
                    
                    if lead_offset != -999:
                        lead_note = root_note + lead_offset + 12
                        if 0 <= lead_note <= 127:
                            midi.addNote(0, 0, lead_note, beat_time, 0.3, lead_vol)
            
            elif section in ["groove1", "groove2"]:
                # Angular post-punk lead elements
                if step % 2 == 0 and random.random() > 0.4:  # Random pattern for interest
                    lead_vol = get_vol(position, 75, 95)
                    
                    # Use different pattern in each section
                    if section == "groove1":
                        # More sparse in first groove
                        if lead_pattern[step] != -999:
                            lead_note = root_note + lead_pattern[step] + 12
                            if 0 <= lead_note <= 127:
                                # Add timing variation
                                timing_offset = random.uniform(-0.02, 0.02)
                                velocity_var = random.randint(-10, 10)
                                note_vol = safe_vol(lead_vol + velocity_var)
                                
                                # Variable length for interest
                                note_length = random.uniform(0.1, 0.3)
                                midi.addNote(0, 0, lead_note, beat_time + timing_offset, note_length, note_vol)
                    else:  # groove2 - more active lead
                        lead_idx = step // 2 % len(alt_lead_pattern)
                        lead_note = root_note + alt_lead_pattern[lead_idx] + 12
                        if 0 <= lead_note <= 127:
                            timing_offset = random.uniform(-0.02, 0.02)
                            velocity_var = random.randint(-10, 10)
                            note_vol = safe_vol(lead_vol + velocity_var)
                            note_length = random.uniform(0.1, 0.25)
                            midi.addNote(0, 0, lead_note, beat_time + timing_offset, note_length, note_vol)
            
            elif section in ["build1", "build2"]:
                # Building intensity in lead
                section_start = 0.12 if section == "build1" else 0.55
                section_end = 0.25 if section == "build1" else 0.65
                section_progress = (position - section_start) / (section_end - section_start)
                
                # Increasing density as we build
                if random.random() < section_progress and step % 2 == 0:
                    lead_vol = get_vol(section_progress, 70, 90)
                    
                    # Rising pitch during build
                    octave_shift = 12 + int(section_progress * 12)
                    chord_idx = random.randint(0, len(current_chord) - 1)
                    lead_note = root_note + current_chord[chord_idx] + octave_shift
                    
                    if 0 <= lead_note <= 127:
                        note_length = 0.1
                        midi.addNote(0, 0, lead_note, beat_time, note_length, lead_vol)
            
            elif section == "breakdown":
                # Sparse atmospheric elements
                if step % 8 == 0 and random.random() > 0.5:
                    lead_vol = get_vol(position, 65, 80)
                    
                    # Use higher chord tones for atmosphere
                    chord_idx = random.randint(2, len(current_chord) - 1)
                    lead_note = root_note + current_chord[chord_idx] + 24  # Two octaves up
                    
                    if 0 <= lead_note <= 127:
                        midi.addNote(0, 0, lead_note, beat_time, 0.5, lead_vol)
            
            elif section == "outro":
                # Gradually fading lead elements
                if step % 4 == 0 and random.random() > (position - 0.85) / 0.15:
                    fade_factor = 1.0 - ((position - 0.85) / 0.15)
                    lead_vol = safe_vol(get_vol(position, 70, 85) * fade_factor)
                    
                    lead_idx = step // 4 % 4
                    lead_offset = lead_pattern[lead_idx * 4]
                    
                    if lead_offset != -999:
                        lead_note = root_note + lead_offset + 12
                        if 0 <= lead_note <= 127:
                            midi.addNote(0, 0, lead_note, beat_time, 0.3, lead_vol)
            
            # DRUMS - Track 3 - DFA-style disco-punk drums
            
            # Kick drum - four-on-the-floor with occasional variations
            if step % 4 == 0:  # Quarter notes
                kick_vol = get_vol(position, 100, 120)
                
                if section == "intro":
                    # Building kicks
                    if bar < 2 and step > 0:
                        continue  # First two bars, kick only on the 1
                    
                    section_progress = position / 0.12
                    kick_vol = get_vol(section_progress, 85, 105)
                
                elif section == "breakdown":
                    # Filter-style kicks
                    filter_progress = (position - 0.40) / 0.15
                    if filter_progress < 0.3 and step > 0:
                        continue  # Sparse in early breakdown
                    kick_vol = get_vol(filter_progress, 75, 100)
                
                elif section == "outro":
                    # Fading kicks
                    fade_factor = 1.0 - ((position - 0.85) / 0.15)
                    kick_vol = safe_vol(kick_vol * fade_factor)
                
                # Add velocity variation
                velocity_var = random.randint(-5, 5)
                midi.addNote(3, 9, 36, beat_time, 0.2, safe_vol(kick_vol + velocity_var))
            
            # Snare/clap - disco-punk style
            if step in [4, 12]:  # On beats 2 and 4
                snare_vol = get_vol(position, 95, 110)
                
                if section == "intro" and bar < 4:
                    # Gradual intro of snare
                    if bar < 2:
                        continue
                    snare_vol = get_vol(position * 2, 70, 90)
                
                elif section == "breakdown":
                    # Filtered snare in breakdown
                    filter_progress = (position - 0.40) / 0.15
                    if filter_progress < 0.5 and step == 4:
                        continue  # Even more minimal
                    snare_vol = get_vol(filter_progress, 75, 95)
                
                elif section == "outro":
                    # Fading snare
                    fade_factor = 1.0 - ((position - 0.85) / 0.15)
                    snare_vol = safe_vol(snare_vol * fade_factor)
                
                # Layer snare and clap for disco-punk sound
                midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)  # Snare
                midi.addNote(3, 9, 39, beat_time + 0.02, 0.2, safe_vol(snare_vol - 15))  # Clap
            
            # Hi-hats - dance floor energy
            if step % 2 == 0:  # 8th note pattern
                hat_vol = get_vol(position, 75, 95)
                
                if section == "intro":
                    # Start with just hats
                    section_progress = position / 0.12
                    hat_vol = get_vol(section_progress, 60, 80)
                
                elif section == "breakdown":
                    # Minimal hats in breakdown
                    filter_progress = (position - 0.40) / 0.15
                    hat_vol = get_vol(filter_progress, 60, 80)
                    # Skip some hats early in breakdown
                    if filter_progress < 0.4 and step % 4 != 0:
                        continue
                
                elif section == "outro":
                    # Fading hats
                    fade_factor = 1.0 - ((position - 0.85) / 0.15)
                    hat_vol = safe_vol(hat_vol * fade_factor)
                
                # Accents on main beats
                velocity_var = random.randint(-10, 5)
                if step % 4 == 0:
                    velocity_var += 10  # Stronger on main beats
                
                # Open hi-hat variations
                if section in ["groove1", "groove2"] and step % 4 == 2:
                    midi.addNote(3, 9, 46, beat_time, 0.2, safe_vol(hat_vol + velocity_var - 10))
                else:
                    midi.addNote(3, 9, 42, beat_time, 0.1, safe_vol(hat_vol + velocity_var))
            
            # SIGNATURE DFA COWBELL - crucial element!
            if section in ["groove1", "groove2"]:
                # Regular cowbell pattern
                if step % 8 == 6:  # Classic off-beat cowbell
                    cowbell_vol = get_vol(position, 70, 90)
                    midi.addNote(3, 9, 56, beat_time, 0.1, cowbell_vol)
            
            # Add special disco-punk percussion fills
            if is_in_fill_zone(position):
                # Random fills with increasing intensity toward end of fill zone
                fill_intensity = 0.7
                if random.random() < fill_intensity and step % 2 == 1:  # Off-beat fills
                    fill_vol = get_vol(position, 75, 95)
                    
                    # Use various percussion sounds
                    if random.random() > 0.4:
                        # More cowbell! (DFA signature)
                        fill_note = 56  # Cowbell
                    else:
                        # Other percussion
                        fill_note = random.choice([39, 46, 54, 70])  # Clap, open hat, tambourine, maracas
                    
                    timing_offset = random.uniform(-0.03, 0.03)  # Slightly loose timing
                    midi.addNote(3, 9, fill_note, beat_time + timing_offset, 0.1, fill_vol)
    
    # Create output directory
    os.makedirs("output/dfa_remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_dfa_remix():
    """Generate a DFA-style remix"""
    
    try:
        # Using D as base key
        root_note = 50  # D3
        key_name = 'D'
        bpm = 118  # Classic DFA tempo
        
        now = datetime.now()
        filename = f"output/dfa_remixes/DFA_DISCO_REMIX_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_dfa_style_remix(filename, bpm=bpm, length_minutes=5.0, root_note=root_note)
        if success:
            print(f"Created DFA-style remix in {key_name} at {bpm} BPM")
            return filename
        else:
            print("Failed to create remix.")
            return None
    
    except Exception as e:
        print(f"Error in generate_remix: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting DFA-style remix generation...")
    filename = generate_dfa_remix()
    if filename:
        print(f"Remix created successfully: {filename}")
    else:
        print("Failed to create remix.")