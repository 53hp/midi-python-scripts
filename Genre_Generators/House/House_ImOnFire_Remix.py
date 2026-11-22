from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_90s_house_fire_remix(output_file, bpm=128, length_minutes=4.5, root_note=54):
    """
    Create a 90s house remix inspired by "I'm On Fire" with the bass 
    starting immediately with the drums.
    
    Parameters:
    output_file (str): Path for the output MIDI file
    bpm (int): Tempo in beats per minute
    length_minutes (float): Length of the track in minutes
    root_note (int): Root note for the song (54 = F#3)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments
    midi.addProgramChange(0, 0, 0, 81)    # Track 0: Lead Synth
    midi.addProgramChange(1, 1, 0, 38)    # Track 1: Bass
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Piano/Chord Stabs
    # Track 3: Drums (Device ch 10)
    
    # Calculate total bars
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # Chord progression inspired by the original song
    # Using E major - common for house adaptations of this song
    chord_progression = [
        [0, 4, 7],        # E major (E, G#, B)
        [-4, 0, 3],       # C# minor (C#, E, G#)
        [-2, 2, 5],       # D major (D, F#, A)
        [-5, -1, 2]       # B major (B, D#, F#)
    ]
    
    # Extended chords for pads and atmosphere
    extended_chord_progression = [
        [0, 4, 7, 11],    # Emaj7 (E, G#, B, D#)
        [-4, 0, 3, 7],    # C#m7 (C#, E, G#, B)
        [-2, 2, 5, 9],    # D7 (D, F#, A, C)
        [-5, -1, 2, 7]    # B7 (B, D#, F#, A)
    ]
    
    # Atmospheric lead pattern inspired by the hook
    lead_pattern = [
        0, 2, 4, 0, 2, 4, 7, 4,
        2, 0, -1, 0, 2, 4, 2, 0
    ]
    
    # Alternative lead pattern for chorus sections
    alt_lead_pattern = [
        4, 7, 9, 7, 4, 0, 2, 4,
        7, 4, 2, 0, -1, 0, 2, 4
    ]
    
    # House bass pattern - starts immediately with drums
    bass_pattern = [
        0, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, -5, -7
    ]
    
    # More driving bass pattern for choruses
    alt_bass_pattern = [
        0, 0, 0, 0, -7, -7, -5, -5,
        0, 0, 0, 0, -7, -5, -2, 0
    ]
    
    # Piano/chord stab pattern - classic house
    stab_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 0, 0
    ]
    
    # Song structure - verse/chorus format
    sections = {
        "intro": (0.0, 0.15),
        "verse1": (0.15, 0.30),
        "chorus1": (0.30, 0.45),
        "verse2": (0.45, 0.60),
        "chorus2": (0.60, 0.75),
        "breakdown": (0.75, 0.85),
        "chorus3": (0.85, 0.95),
        "outro": (0.95, 1.0)
    }
    
    def get_section(pos):
        """Determine which section the current position is in"""
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "outro"
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_section(position)
        
        # Log progress
        if bar % 10 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Get current chord
        chord_index = bar % len(chord_progression)
        current_chord = chord_progression[chord_index]
        current_extended = extended_chord_progression[chord_index]
        
        # BASS - Track 1 - starting immediately with drums
        for step in range(16):
            beat_time = time + step * 0.25
            
            # Different bass handling per section
            if section == "intro":
                # Bass starts immediately but with simple pattern
                if step % 4 == 0:  # Quarter notes
                    bass_vol = 85  # Present from start
                    bass_note = root_note + current_chord[0] - 12  # Root note
                    
                    if 0 <= bass_note <= 127:
                        note_length = 0.4
                        midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            elif section in ["verse1", "verse2"]:
                # Main bass pattern
                if step % 2 == 0:  # 8th notes
                    bass_vol = 90
                    bass_idx = step // 2 % len(bass_pattern)
                    
                    if bass_pattern[bass_idx] == 0:
                        bass_note = root_note + current_chord[0] - 12
                    else:
                        bass_note = root_note + bass_pattern[bass_idx] - 12
                    
                    if 0 <= bass_note <= 127:
                        note_length = 0.25
                        midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            elif section in ["chorus1", "chorus2", "chorus3"]:
                # More active bass pattern
                if step % 2 == 0:  # 8th notes
                    bass_vol = 95
                    bass_idx = step // 2 % len(alt_bass_pattern)
                    bass_offset = alt_bass_pattern[bass_idx]
                    
                    if bass_offset == 0:
                        bass_note = root_note + current_chord[0] - 12
                    else:
                        bass_note = root_note + bass_offset - 12
                    
                    if 0 <= bass_note <= 127:
                        # Quick, punchy notes
                        note_length = 0.2
                        midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            elif section == "breakdown":
                # Minimal bass with occasional movement
                if step % 8 == 0:  # Half notes
                    bass_vol = 80
                    bass_note = root_note + current_chord[0] - 12
                    
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 1.0, bass_vol)
            
            elif section == "outro":
                # Fading bass
                if step % 2 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    bass_vol = int(85 * fade_factor)
                    
                    if step % 4 == 0 or fade_factor > 0.5:  # Simplify as we fade
                        bass_note = root_note + current_chord[0] - 12
                        
                        if 0 <= bass_note <= 127:
                            note_length = 0.3
                            midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)
        
        # LEAD SYNTH - Track 0
        for step in range(16):
            beat_time = time + step * 0.25
            
            # Different lead handling per section
            if section == "intro":
                # Sparse hints of lead
                if bar > 4 and step % 8 == 0:  # Comes in later in intro
                    lead_vol = 70
                    lead_idx = step // 8
                    lead_note = root_note + lead_pattern[lead_idx * 8] + 12
                    
                    if 0 <= lead_note <= 127:
                        note_length = 0.5
                        midi.addNote(0, 0, lead_note, beat_time, note_length, lead_vol)
            
            elif section in ["verse1", "verse2"]:
                # Main lead pattern
                if step % 4 == 0:  # Quarter notes - slower in verse
                    lead_vol = 75
                    lead_idx = step // 4 % (len(lead_pattern) // 2)
                    lead_note = root_note + lead_pattern[lead_idx * 2] + 12
                    
                    if 0 <= lead_note <= 127:
                        note_length = 0.6
                        midi.addNote(0, 0, lead_note, beat_time, note_length, lead_vol)
            
            elif section in ["chorus1", "chorus2", "chorus3"]:
                # More active lead in chorus
                if step % 2 == 0:  # 8th notes
                    lead_vol = 85
                    lead_idx = step // 2 % len(alt_lead_pattern)
                    lead_note = root_note + alt_lead_pattern[lead_idx] + 12
                    
                    if 0 <= lead_note <= 127:
                        note_length = 0.3
                        midi.addNote(0, 0, lead_note, beat_time, note_length, lead_vol)
            
            elif section == "breakdown":
                # Atmospheric, sparse pattern
                if step % 8 == 0:  # Half notes
                    lead_vol = 70
                    
                    # Use chord tones
                    chord_idx = step // 8 % len(current_extended)
                    lead_note = root_note + current_extended[chord_idx] + 12
                    
                    if 0 <= lead_note <= 127:
                        note_length = 1.8
                        midi.addNote(0, 0, lead_note, beat_time, note_length, lead_vol)
            
            elif section == "outro":
                # Fading lead elements
                if step % 4 == 0:
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    lead_vol = int(70 * fade_factor)
                    
                    lead_idx = step // 4 % 4
                    lead_note = root_note + lead_pattern[lead_idx * 4] + 12
                    
                    if 0 <= lead_note <= 127:
                        note_length = 0.7
                        midi.addNote(0, 0, lead_note, beat_time, note_length, lead_vol)
        
        # PIANO/CHORD STABS - Track 2
        for step in range(16):
            if stab_pattern[step] == 1:
                beat_time = time + step * 0.25
                
                # Different chord stab handling per section
                stab_vol = 80
                
                if section == "intro":
                    if bar < 6:  # No stabs in early intro - bass & drums only
                        continue
                    stab_vol = min(70, int(position * 300))
                
                elif section in ["verse1", "verse2"]:
                    stab_vol = 75
                
                elif section in ["chorus1", "chorus2", "chorus3"]:
                    stab_vol = 85
                
                elif section == "breakdown":
                    if step != 0:  # Just on the 1
                        continue
                    stab_vol = 70
                
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    stab_vol = int(75 * fade_factor)
                
                # Add chord notes
                for note_idx, note in enumerate(current_chord):
                    # Use inversions for variety
                    if section in ["chorus1", "chorus2", "chorus3"]:
                        octave_shift = 12 if note_idx > 0 else 0  # First inversion
                    else:
                        octave_shift = 0 if note_idx == 0 else 12  # Root position
                    
                    stab_note = root_note + note + octave_shift
                    if 0 <= stab_note <= 127:
                        note_vol = max(0, min(127, stab_vol - (note_idx * 5)))
                        note_length = 0.2  # Short stabs
                        midi.addNote(2, 2, stab_note, beat_time, note_length, note_vol)
        
        # DRUMS - Track 3
        for step in range(16):
            beat_time = time + step * 0.25
            
            # Kick drum - 4-on-the-floor from the beginning
            if step % 4 == 0:  # Quarter notes
                kick_vol = 100
                
                if section == "intro":
                    # Full kicks from the start
                    kick_vol = 95  # Slightly gentler
                
                elif section in ["verse1", "verse2"]:
                    kick_vol = 95
                
                elif section in ["chorus1", "chorus2", "chorus3"]:
                    kick_vol = 100
                
                elif section == "breakdown":
                    if step > 0:  # Just on the 1
                        continue
                    kick_vol = 90
                
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    kick_vol = int(95 * fade_factor)
                
                midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Snare/clap - on beats 2 and 4
            if step in [4, 12]:  # Beats 2 and 4
                snare_vol = 90
                
                if section == "intro" and bar < 4:
                    continue  # No snare in early intro
                
                elif section in ["verse1", "verse2"]:
                    snare_vol = 85
                
                elif section in ["chorus1", "chorus2", "chorus3"]:
                    snare_vol = 95
                
                elif section == "breakdown":
                    snare_vol = 80
                
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    snare_vol = int(85 * fade_factor)
                
                # Layer snare and clap for full house sound
                if section in ["chorus1", "chorus2", "chorus3"]:
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol - 10)  # Snare
                midi.addNote(3, 9, 39, beat_time, 0.2, snare_vol)  # Clap
            
            # Hi-hats - classic house pattern
            if step % 2 == 0:  # 8th notes
                hat_vol = 70
                
                if section == "intro" and bar < 2:
                    continue  # Just kick and bass at first
                
                elif section in ["verse1", "verse2"]:
                    hat_vol = 65
                
                elif section in ["chorus1", "chorus2", "chorus3"]:
                    hat_vol = 75
                
                elif section == "breakdown":
                    hat_vol = 60
                
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    hat_vol = int(65 * fade_factor)
                
                midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)
            
            # Open hi-hat accents
            if section in ["chorus1", "chorus2", "chorus3"] and step % 8 == 6:
                open_hat_vol = 75
                midi.addNote(3, 9, 46, beat_time, 0.2, open_hat_vol)
            
            # Add shaker elements for classic 90s house feel
            if section in ["chorus1", "chorus2", "chorus3"] and step % 2 == 1:
                shaker_vol = 55
                midi.addNote(3, 9, 70, beat_time, 0.1, shaker_vol)
            
            # Transition fills
            next_pos = position + (1/total_bars)
            next_section = get_section(next_pos)
            
            # Add a fill when transitioning to chorus
            if next_section != section and next_section in ["chorus1", "chorus2", "chorus3"]:
                if bar % 4 == 3 and step >= 8:  # Last bar, last half
                    fill_vol = 85
                    
                    # 16th note snare roll with increasing velocity
                    roll_vol = fill_vol - 20 + ((step - 8) * 3)
                    if step >= 12:  # Tighter roll at end
                        fill_note = 38  # Snare
                        midi.addNote(3, 9, fill_note, beat_time, 0.1, roll_vol)
                    elif step % 2 == 0:  # 8th notes in first half
                        fill_note = 38  # Snare
                        midi.addNote(3, 9, fill_note, beat_time, 0.1, roll_vol - 5)
                    
                    # Add crash on the downbeat of chorus
                    if step == 15:
                        midi.addNote(3, 9, 49, beat_time + 0.25, 0.3, fill_vol + 5)
            
            # Add a different fill when transitioning to breakdown
            if next_section != section and next_section == "breakdown":
                if bar % 4 == 3 and step >= 12:  # Last bar, last quarter
                    # Descending tom fill
                    tom_vol = 85
                    if step == 12:
                        midi.addNote(3, 9, 50, beat_time, 0.2, tom_vol)  # High tom
                    elif step == 13:
                        midi.addNote(3, 9, 48, beat_time, 0.2, tom_vol)  # Mid-high tom
                    elif step == 14:
                        midi.addNote(3, 9, 45, beat_time, 0.2, tom_vol)  # Mid tom
                    elif step == 15:
                        midi.addNote(3, 9, 41, beat_time, 0.2, tom_vol)  # Floor tom
    
    # Create output directory
    os.makedirs("output/house_remixes", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_house_remix():
    """Generate a 90s house remix inspired by 'I'm On Fire'"""
    
    try:
        # E major
        root_note = 52  # E3
        key_name = 'E'
        bpm = 128  # House tempo
        
        now = datetime.now()
        filename = f"output/house_remixes/ON_FIRE_HOUSE_REMIX_BPM{bpm}_{key_name}_{now.month:02d}{now.day:02d}.mid"
        
        success = create_90s_house_fire_remix(filename, bpm=bpm, length_minutes=4.5, root_note=root_note)
        if success:
            print(f"Created house remix in {key_name} at {bpm} BPM")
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
    print("Starting 90s house remix generation...")
    filename = generate_house_remix()
    if filename:
        print(f"Remix created successfully: {filename}")
    else:
        print("Failed to create remix.")