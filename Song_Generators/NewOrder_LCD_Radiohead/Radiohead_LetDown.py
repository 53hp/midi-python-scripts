from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_let_down_recreation(output_file: str, bpm: int = 108, length_minutes: float = 5.0, root_note: int = 64):
    """
    Create a MIDI recreation of "Let Down" by Radiohead.
    
    Features:
    - Interlocking arpeggiated guitar patterns
    - Atmospheric pad sounds
    - Driving bass line
    - Subtle drum patterns
    - Building intensity throughout
    
    Root note 64 = E4 (approximation of original key)
    BPM set to 108 (adjusted for a more relaxed feel)
    Original song is around 95 BPM
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 4)     # Track 0: Electric Piano for guitar arpeggios (Device ch 1)
    midi.addProgramChange(1, 1, 0, 8)     # Track 1: Bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 18)    # Track 2: Organ for pad sounds (Device ch 3)
    # Track 3: Drums (Device ch 10)
    
    # Calculate total bars for track length
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # Let Down chord progression (approximated)
    # Original is in E major with some modal interchange
    chord_progression = [
        [0, 4, 7],      # E major (E, G#, B)
        [-3, 0, 4],     # C# minor (C#, E, G#)
        [-5, -1, 2],    # B major (B, D#, F#)
        [-8, -5, -1]    # A major (A, C#, E)
    ]
    
    # Extended chord progression with added notes
    ext_chord_progression = [
        [0, 4, 7, 11],      # Emaj7 (E, G#, B, D#)
        [-3, 0, 4, 7],      # C#m7 (C#, E, G#, B)
        [-5, -1, 2, 6],     # Bmaj7 (B, D#, F#, A#)
        [-8, -5, -1, 2]     # A6 (A, C#, E, F#)
    ]
    
    # First arpeggio pattern - inspired by the interlocking guitar parts
    arp_pattern1 = [
        0, 4, 7, 11, 7, 4, 0, 4,
        7, 11, 7, 4, 0, 4, 7, 11
    ]
    
    # Second arpeggio pattern - offset from the first
    arp_pattern2 = [
        7, 11, 7, 4, 0, 4, 7, 11,
        7, 4, 0, 4, 7, 11, 7, 4
    ]
    
    # Bass pattern - driving eighth notes
    bass_pattern = [
        0, 0, 7, 0, 4, 0, 7, 0,
        0, 0, 7, 0, 4, 0, 7, 0
    ]
    
    # Alternative bass pattern for variation
    alt_bass_pattern = [
        0, 0, 0, 0, -3, -3, -3, -3,
        -5, -5, -5, -5, -8, -8, -8, -8
    ]
    
    # Pad/organ pattern - when to play chord
    pad_pattern = [
        1, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, 0, 0
    ]
    
    # Track structure - based on Let Down's structure
    sections = {
        "intro": (0.0, 0.10),         # Instrumental intro
        "verse1": (0.10, 0.25),       # First verse
        "chorus1": (0.25, 0.35),      # First chorus
        "bridge1": (0.35, 0.45),      # First instrumental bridge
        "verse2": (0.45, 0.60),       # Second verse
        "chorus2": (0.60, 0.70),      # Second chorus
        "bridge2": (0.70, 0.80),      # Second instrumental bridge
        "climax": (0.80, 0.95),       # Climactic final section
        "outro": (0.95, 1.0)          # Brief fade out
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
        
        # ARPEGGIATED GUITAR PARTS (ELECTRIC PIANO) - Track 0
        for step in range(16):
            beat_time = time + step * 0.25
            
            # First arpeggio pattern
            if section != "intro" or position > 0.05:  # Start after a moment in intro
                arp_vol = 0  # Default to no sound
                
                if section in ["intro", "verse1", "verse2"]:
                    arp_vol = get_vol(position, 75, 90)
                elif section in ["chorus1", "chorus2"]:
                    arp_vol = get_vol(position, 80, 95)
                elif section in ["bridge1", "bridge2"]:
                    arp_vol = get_vol(position, 70, 85)
                elif section == "climax":
                    arp_vol = get_vol(position, 85, 100)
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    arp_vol = safe_vol(int(get_vol(position, 75, 90) * fade_factor))
                
                if arp_vol > 0:
                    # First pattern
                    arp_idx = step % len(arp_pattern1)
                    arp_offset = arp_pattern1[arp_idx]
                    
                    # Derive note from current chord and arpeggio pattern
                    arp_note = root_note + arp_offset
                    
                    if 0 <= arp_note <= 127:
                        # Add slight timing and velocity variations for realism
                        timing_offset = random.uniform(-0.01, 0.01)
                        vel_offset = random.randint(-5, 5)
                        midi.addNote(0, 0, arp_note, beat_time + timing_offset, 0.22, 
                                    safe_vol(arp_vol + vel_offset))
                    
                    # Second arpeggio pattern - offset from first for interlocking sound
                    if section in ["chorus1", "chorus2", "bridge1", "bridge2", "climax"]:
                        arp_idx = step % len(arp_pattern2)
                        arp_offset = arp_pattern2[arp_idx]
                        
                        # Derive note from current chord and second arpeggio pattern
                        arp_note = root_note + arp_offset + 12  # Up an octave
                        
                        if 0 <= arp_note <= 127:
                            # Add slight timing and velocity variations
                            timing_offset = random.uniform(-0.01, 0.01)
                            vel_offset = random.randint(-5, 5)
                            midi.addNote(0, 0, arp_note, beat_time + timing_offset, 0.22, 
                                        safe_vol(arp_vol - 10 + vel_offset))  # Slightly quieter
        
        # PAD/ORGAN SOUNDS - Track 2
        for step in range(16):
            if pad_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                # Determine pad volume based on section
                pad_vol = 0  # Default to no sound
                
                if section in ["verse1", "verse2"]:
                    pad_vol = get_vol(position, 60, 75)
                elif section in ["chorus1", "chorus2"]:
                    pad_vol = get_vol(position, 65, 80)
                elif section in ["bridge1", "bridge2"]:
                    pad_vol = get_vol(position, 70, 85)
                elif section == "climax":
                    pad_vol = get_vol(position, 75, 90)
                
                if pad_vol > 0:
                    # Add extended chord for atmospheric pad sound
                    for note_idx, note in enumerate(current_ext_chord):
                        pad_note = root_note + note
                        if 0 <= pad_note <= 127:
                            note_vol = safe_vol(pad_vol - (note_idx * 3))  # Gradual volume reduction
                            # Longer notes for pads - whole bar
                            midi.addNote(2, 2, pad_note, beat_time, 3.95, note_vol)
        
        # BASS - Track 1
        for step in range(16):
            beat_time = time + step * 0.25
            
            # Bass comes in right from the beginning
            # Determine bass pattern and volume based on section
            
            bass_vol = 0  # Default to no sound
            
            bass_offset = 0  # Default to root note
            
            if section == "intro":
                # Strong bass right from the beginning
                bass_vol = get_vol(position, 85, 100)
                # Use main driving bass pattern
                bass_idx = step % len(bass_pattern)
                bass_offset = bass_pattern[bass_idx]
            elif section in ["verse1", "verse2"]:
                bass_vol = get_vol(position, 80, 95)
                # Use main driving bass pattern
                bass_idx = step % len(bass_pattern)
                bass_offset = bass_pattern[bass_idx]
                # Use main driving bass pattern
                bass_idx = step % len(bass_pattern)
                bass_offset = bass_pattern[bass_idx]
            elif section in ["chorus1", "chorus2"]:
                bass_vol = get_vol(position, 85, 100)
                # Use alternative pattern in chorus
                bass_idx = step % len(alt_bass_pattern)
                bass_offset = alt_bass_pattern[bass_idx]
            elif section in ["bridge1", "bridge2"]:
                bass_vol = get_vol(position, 75, 90)
                # Use simpler pattern in bridge
                if step % 2 == 0:  # 8th notes
                    bass_offset = current_chord[0]  # Root note
                else:
                    continue  # Skip other steps
            elif section == "climax":
                bass_vol = get_vol(position, 90, 105)
                # More driving in climax
                bass_idx = step % len(bass_pattern)
                bass_offset = bass_pattern[bass_idx]
            elif section == "outro":
                fade_factor = 1.0 - ((position - 0.95) / 0.05)
                bass_vol = safe_vol(int(get_vol(position, 80, 95) * fade_factor))
                if step % 4 == 0:  # Quarter notes only in outro
                    bass_offset = current_chord[0]  # Root note
                else:
                    continue  # Skip other steps
            
            if bass_vol > 0:
                # Calculate actual bass note
                if bass_offset == 0:
                    bass_note = root_note + current_chord[0] - 24  # Root note, two octaves down
                else:
                    bass_note = root_note + bass_offset - 24  # Two octaves down
                
                if 0 <= bass_note <= 127:
                    # Slightly detached notes for bass
                    note_length = 0.22 if step % 2 == 0 else 0.18  # Slight variation
                    midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
        
        # DRUMS - Track 3
        for step in range(16):
            beat_time = time + step * 0.25
            
            # Kick drum
            if step % 8 == 0:  # On 1 and 3
                kick_vol = 0  # Default to no sound
                
                if section in ["intro", "verse1", "verse2"]:
                    if position > 0.05 or section != "intro":  # Not at very start of intro
                        kick_vol = get_vol(position, 70, 85)
                elif section in ["chorus1", "chorus2"]:
                    kick_vol = get_vol(position, 75, 90)
                elif section in ["bridge1", "bridge2"]:
                    kick_vol = get_vol(position, 65, 80)
                elif section == "climax":
                    kick_vol = get_vol(position, 80, 95)
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    kick_vol = safe_vol(int(get_vol(position, 70, 85) * fade_factor))
                
                if kick_vol > 0:
                    midi.addNote(3, 9, 36, beat_time, 0.1, kick_vol)
            
            # Snare
            if step in [4, 12]:  # On 2 and 4
                snare_vol = 0  # Default to no sound
                
                if section in ["verse1", "verse2"]:
                    snare_vol = get_vol(position, 65, 80)
                elif section in ["chorus1", "chorus2"]:
                    snare_vol = get_vol(position, 70, 85)
                elif section in ["bridge1", "bridge2"]:
                    snare_vol = get_vol(position, 60, 75)
                elif section == "climax":
                    snare_vol = get_vol(position, 75, 90)
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    snare_vol = safe_vol(int(get_vol(position, 65, 80) * fade_factor))
                
                if snare_vol > 0:
                    midi.addNote(3, 9, 40, beat_time, 0.1, snare_vol)
            
            # Hi-hats
            if step % 2 == 0:  # 8th notes
                hat_vol = 0  # Default to no sound
                
                if section in ["verse1", "verse2", "chorus1", "chorus2"]:
                    hat_vol = get_vol(position, 60, 75)
                elif section in ["bridge1", "bridge2"]:
                    hat_vol = get_vol(position, 55, 70)
                elif section == "climax":
                    hat_vol = get_vol(position, 65, 80)
                
                if hat_vol > 0:
                    midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)  # Closed hi-hat
            
            # Ride cymbal in climax for extra shimmer
            if section == "climax" and step % 4 == 2:  # Offbeat accents
                ride_vol = get_vol(position, 70, 85)
                midi.addNote(3, 9, 51, beat_time, 0.15, ride_vol)  # Ride cymbal
    
    # Create output directory
    os.makedirs("output/recreations", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_let_down_recreation(bpm=108, length_minutes=5.0):
    """Generate a MIDI recreation of 'Let Down' by Radiohead at the specified BPM"""
    
    try:
        # Original key approximation
        root_note = 64  # E4
        key_name = 'E'
        
        # Validate BPM - ensure it's one of the requested values
        valid_bpms = [108, 118, 122, 128, 138]
        if bpm not in valid_bpms:
            print(f"Invalid BPM {bpm}. Using 122 BPM instead.")
            bpm = 122
        
        now = datetime.now()
        filename = f"output/recreations/LET_DOWN_RECREATION_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_let_down_recreation(filename, bpm=bpm, length_minutes=length_minutes, root_note=root_note)
        if success:
            print(f"Created Let Down recreation in {key_name} at {bpm} BPM")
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
    print("Starting Let Down recreation generation...")
    
    # You can choose any of these BPMs: 108, 118, 122, 128, 138
    # 108 BPM has a great feel as confirmed by testing
    selected_bpm = 108
    
    filename = generate_let_down_recreation(bpm=selected_bpm, length_minutes=5.0)
    if filename:
        print(f"Recreation created successfully: {filename}")
    else:
        print("Failed to create recreation.")