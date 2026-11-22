from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_knives_out_recreation(output_file: str, bpm: int = 108, length_minutes: float = 4.5, root_note: int = 55):
    """
    Create a MIDI recreation of "Knives Out" by Radiohead.
    
    Features:
    - Intricate guitar arpeggios
    - Jazz-influenced chord progression
    - Atmospheric background elements
    - Subtle percussion
    - Melancholic mood and tension
    
    Root note 55 = G3 (approximation of original key)
    BPM set to 108 (slightly faster than original for clarity)
    Original song is around 98 BPM
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 4)     # Track 0: Electric Piano for guitar arpeggio (Device ch 1)
    midi.addProgramChange(1, 1, 0, 8)     # Track 1: Bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 11)    # Track 2: Vibraphone for harmonic elements (Device ch 3)
    # Track 3: Drums (Device ch 10)
    
    # Calculate total bars for track length
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # Knives Out chord progression (approximated)
    # Original is in G minor with jazz influences
    chord_progression = [
        [0, 3, 7],      # G minor (G, Bb, D)
        [0, 3, 7],      # G minor (G, Bb, D)
        [5, 8, 12],     # C minor (C, Eb, G)
        [5, 8, 12],     # C minor (C, Eb, G)
        [3, 7, 10],     # Bb major (Bb, D, F)
        [3, 7, 10],     # Bb major (Bb, D, F)
        [-2, 3, 7],     # Eb major (Eb, G, Bb)
        [-2, 3, 7]      # Eb major (Eb, G, Bb)
    ]
    
    # Extended chord progression with added 7ths for color
    ext_chord_progression = [
        [0, 3, 7, 10],     # Gm7 (G, Bb, D, F)
        [0, 3, 7, 10],     # Gm7 (G, Bb, D, F)
        [5, 8, 12, 15],    # Cm7 (C, Eb, G, Bb)
        [5, 8, 12, 15],    # Cm7 (C, Eb, G, Bb)
        [3, 7, 10, 14],    # Bbmaj7 (Bb, D, F, A)
        [3, 7, 10, 14],    # Bbmaj7 (Bb, D, F, A)
        [-2, 3, 7, 10],    # Ebmaj7 (Eb, G, Bb, D)
        [-2, 3, 7, 10]     # Ebmaj7 (Eb, G, Bb, D)
    ]
    
    # Characteristic guitar arpeggio pattern - the signature of the song
    arp_pattern = [
        0, 3, 7, 10, 7, 3, 0, 3,
        7, 10, 7, 3, 0, 3, 7, 10
    ]
    
    # Secondary arpeggio pattern for variation
    alt_arp_pattern = [
        7, 10, 7, 3, 0, 3, 7, 10,
        7, 3, 0, 3, 7, 10, 7, 3
    ]
    
    # Bass pattern - steady eighth notes with some movement
    bass_pattern = [
        0, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, 3, 5
    ]
    
    # Alternative bass pattern for variation
    alt_bass_pattern = [
        0, 0, 5, 5, 3, 3, -2, -2,
        0, 0, 5, 5, 3, 3, -2, -2
    ]
    
    # Track structure - based on Knives Out structure
    sections = {
        "intro": (0.0, 0.10),         # Instrumental intro
        "verse1": (0.10, 0.25),       # First verse
        "chorus1": (0.25, 0.35),      # First chorus
        "interlude1": (0.35, 0.45),   # First instrumental interlude
        "verse2": (0.45, 0.60),       # Second verse
        "chorus2": (0.60, 0.70),      # Second chorus
        "interlude2": (0.70, 0.80),   # Second instrumental interlude
        "bridge": (0.80, 0.90),       # Bridge section
        "outro": (0.90, 1.0)          # Outro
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
        current_chord = chord_progression[chord_index]
        current_ext_chord = ext_chord_progression[chord_index]
        
        # GUITAR ARPEGGIO (ELECTRIC PIANO) - Track 0
        for step in range(16):
            beat_time = time + step * 0.25
            
            # Default to no sound
            arp_vol = 0
            
            # Determine volume and pattern based on section
            if section in ["intro", "verse1", "verse2"]:
                arp_vol = get_vol(position, 75, 90)
                # Main arpeggio pattern
                arp_idx = step % len(arp_pattern)
                arp_offset = arp_pattern[arp_idx]
            elif section in ["chorus1", "chorus2"]:
                arp_vol = get_vol(position, 80, 95)
                # Main arpeggio pattern with slight emphasis
                arp_idx = step % len(arp_pattern)
                arp_offset = arp_pattern[arp_idx]
            elif section in ["interlude1", "interlude2"]:
                arp_vol = get_vol(position, 75, 90)
                # Alternate pattern during interludes
                arp_idx = step % len(alt_arp_pattern)
                arp_offset = alt_arp_pattern[arp_idx]
            elif section == "bridge":
                arp_vol = get_vol(position, 75, 90)
                # Mix of both patterns in bridge
                if bar % 2 == 0:
                    arp_idx = step % len(arp_pattern)
                    arp_offset = arp_pattern[arp_idx]
                else:
                    arp_idx = step % len(alt_arp_pattern)
                    arp_offset = alt_arp_pattern[arp_idx]
            elif section == "outro":
                fade_factor = 1.0 - ((position - 0.90) / 0.10)
                arp_vol = safe_vol(int(get_vol(position, 75, 90) * fade_factor))
                # Main pattern in outro
                arp_idx = step % len(arp_pattern)
                arp_offset = arp_pattern[arp_idx]
            
            if arp_vol > 0:
                # Derive note from current chord and arpeggio pattern
                chord_tone_idx = 0  # Default to root
                
                # Map arpeggio offsets to chord tones
                if arp_offset == 0:
                    chord_tone_idx = 0  # Root
                elif arp_offset == 3:
                    chord_tone_idx = 1  # Third
                elif arp_offset == 7:
                    chord_tone_idx = 2  # Fifth
                elif arp_offset == 10 and len(current_ext_chord) > 3:
                    chord_tone_idx = 3  # Seventh
                
                # Calculate actual note
                if chord_tone_idx < len(current_ext_chord):
                    arp_note = root_note + current_ext_chord[chord_tone_idx]
                    
                    if 0 <= arp_note <= 127:
                        # Add slight timing and velocity variations for realism
                        timing_offset = random.uniform(-0.01, 0.01)
                        vel_offset = random.randint(-5, 5)
                        midi.addNote(0, 0, arp_note, beat_time + timing_offset, 0.22, 
                                   safe_vol(arp_vol + vel_offset))
        
        # VIBRAPHONE/HARMONIC ELEMENTS - Track 2
        for step in range(16):
            if step % 8 == 0:  # Sparse pattern
                beat_time = time + step * 0.25
                
                # Default to no sound
                vib_vol = 0
                
                if section in ["chorus1", "chorus2", "bridge"]:
                    vib_vol = get_vol(position, 65, 80)
                elif section in ["interlude1", "interlude2"]:
                    vib_vol = get_vol(position, 70, 85)
                
                if vib_vol > 0:
                    # Use extended chord for harmonic richness
                    for note_idx, note in enumerate(current_ext_chord):
                        # Only play selected notes for sparseness
                        if note_idx in [0, 2, 3]:  # Root, fifth, seventh
                            vib_note = root_note + note + 12  # Up an octave
                            if 0 <= vib_note <= 127:
                                note_vol = safe_vol(vib_vol - (note_idx * 5))
                                # Long sustain
                                midi.addNote(2, 2, vib_note, beat_time, 1.8, note_vol)
        
        # BASS - Track 1
        for step in range(16):
            beat_time = time + step * 0.25
            
            # Bass present from beginning
            bass_vol = 0  # Default to no sound
            bass_offset = 0  # Default to root note
            
            if section == "intro":
                # Strong bass right from the beginning
                bass_vol = get_vol(position, 85, 100)
                bass_idx = step % len(bass_pattern)
                bass_offset = bass_pattern[bass_idx]
            elif section in ["verse1", "verse2"]:
                bass_vol = get_vol(position, 80, 95)
                bass_idx = step % len(bass_pattern)
                bass_offset = bass_pattern[bass_idx]
            elif section in ["chorus1", "chorus2"]:
                bass_vol = get_vol(position, 85, 100)
                # More movement in chorus
                bass_idx = step % len(alt_bass_pattern)
                bass_offset = alt_bass_pattern[bass_idx]
            elif section in ["interlude1", "interlude2"]:
                bass_vol = get_vol(position, 75, 90)
                if step % 2 == 0:  # 8th notes
                    bass_offset = current_chord[0]  # Root note
                else:
                    continue  # Skip other steps
            elif section == "bridge":
                bass_vol = get_vol(position, 85, 100)
                # More driving in bridge
                bass_idx = step % len(alt_bass_pattern)
                bass_offset = alt_bass_pattern[bass_idx]
            elif section == "outro":
                fade_factor = 1.0 - ((position - 0.90) / 0.10)
                bass_vol = safe_vol(int(get_vol(position, 80, 95) * fade_factor))
                bass_idx = step % len(bass_pattern)
                bass_offset = bass_pattern[bass_idx]
            
            if bass_vol > 0:
                # Calculate actual bass note
                bass_note = root_note + bass_offset - 12  # Down an octave
                
                if 0 <= bass_note <= 127:
                    # Slightly detached notes for clarity
                    note_length = 0.22
                    midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
        
        # DRUMS - Track 3
        for step in range(16):
            beat_time = time + step * 0.25
            
            # Kick drum - subtle pattern
            if step % 8 == 0:  # Beats 1 and 3
                kick_vol = 0  # Default to no sound
                
                if section in ["intro", "verse1", "verse2"]:
                    kick_vol = get_vol(position, 70, 85)
                elif section in ["chorus1", "chorus2"]:
                    kick_vol = get_vol(position, 75, 90)
                elif section in ["interlude1", "interlude2"]:
                    kick_vol = get_vol(position, 65, 80)
                elif section == "bridge":
                    kick_vol = get_vol(position, 80, 95)
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.90) / 0.10)
                    kick_vol = safe_vol(int(get_vol(position, 70, 85) * fade_factor))
                
                if kick_vol > 0:
                    midi.addNote(3, 9, 36, beat_time, 0.1, kick_vol)
            
            # Snare - gentle rim sounds mostly
            if step in [4, 12]:  # Beats 2 and 4
                snare_vol = 0  # Default to no sound
                
                if section in ["intro", "verse1", "verse2"]:
                    snare_vol = get_vol(position, 65, 80)
                elif section in ["chorus1", "chorus2"]:
                    snare_vol = get_vol(position, 70, 85)
                elif section in ["interlude1", "interlude2"]:
                    snare_vol = get_vol(position, 60, 75)
                elif section == "bridge":
                    snare_vol = get_vol(position, 75, 90)
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.90) / 0.10)
                    snare_vol = safe_vol(int(get_vol(position, 65, 80) * fade_factor))
                
                if snare_vol > 0:
                    # Use rim for verses and interludes, snare for chorus and bridge
                    if section in ["intro", "verse1", "verse2", "interlude1", "interlude2"]:
                        midi.addNote(3, 9, 37, beat_time, 0.1, snare_vol)  # Rim
                    else:
                        midi.addNote(3, 9, 40, beat_time, 0.1, snare_vol)  # Snare
            
            # Hi-hats - subtle, jazzy pattern
            if step % 2 == 0:  # 8th notes
                hat_vol = 0  # Default to no sound
                
                if section in ["verse1", "verse2", "chorus1", "chorus2"]:
                    hat_vol = get_vol(position, 60, 75)
                elif section in ["interlude1", "interlude2"]:
                    hat_vol = get_vol(position, 55, 70)
                elif section == "bridge":
                    hat_vol = get_vol(position, 65, 80)
                
                if hat_vol > 0:
                    # Accent beats 2 and 4 slightly
                    if step in [4, 12]:
                        hat_vol += 5
                    
                    midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)  # Closed hat
            
            # Ride cymbal for atmosphere in certain sections
            if (section in ["chorus2", "bridge"]) and step % 4 == 2:  # Offbeat accents
                ride_vol = get_vol(position, 65, 80)
                midi.addNote(3, 9, 51, beat_time, 0.15, ride_vol)  # Ride cymbal
    
    # Create output directory
    os.makedirs("output/recreations", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_knives_out_recreation(bpm=108, length_minutes=4.5):
    """Generate a MIDI recreation of 'Knives Out' by Radiohead at the specified BPM"""
    
    try:
        # Original key approximation
        root_note = 55  # G3
        key_name = 'Gm'
        
        # Validate BPM - ensure it's one of the requested values
        valid_bpms = [108, 118, 122, 128, 138]
        if bpm not in valid_bpms:
            print(f"Invalid BPM {bpm}. Using 108 BPM instead.")
            bpm = 108
        
        now = datetime.now()
        filename = f"output/recreations/KNIVES_OUT_RECREATION_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_knives_out_recreation(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created Knives Out recreation in {key_name} at {bpm} BPM")
            return filename
        else:
            print("Failed to create recreation.")
            return None
    
    except Exception as e:
        print(f"Error in generate_recreation: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting Knives Out recreation generation...")
    
    # Using 108 BPM as default after finding it works well
    selected_bpm = 108
    
    filename = generate_knives_out_recreation(bpm=selected_bpm, length_minutes=4.5)
    if filename:
        print(f"Recreation created successfully: {filename}")
    else:
        print("Failed to create recreation.")