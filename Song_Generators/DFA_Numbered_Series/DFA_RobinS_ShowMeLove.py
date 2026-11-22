from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_show_me_love_dfa_style(output_file: str, bpm: int = 118, length_minutes: float = 4.0, root_note: int = 57):
    """
    Create a MIDI file inspired by Robin S "Show Me Love" style - converted to full DFA specifications.
    
    DFA Compliance:
    - Instruments 0-25 only
    - 6-drum limitation (36, 38, 39, 42, 46, 51)
    - CC1/CC2 eurorack automation
    - Filename format: [8chars][key][bpm].mid
    - Lead channel one octave down
    - Either bass OR drums must start from beginning
    
    Root note 57 = A3 (Show Me Love key)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments (0-25 range only as per DFA requirements)
    midi.addProgramChange(0, 0, 0, 19)    # Track 0: Organ/Lead Synth (Channel 0 = Device ch 1)
    midi.addProgramChange(1, 1, 0, 3)     # Track 1: Bass (Channel 1 = Device ch 2)
    midi.addProgramChange(2, 2, 0, 20)    # Track 2: Pad (Channel 2 = Device ch 3)
    # Track 3: Drums (Channel 9 = Device ch 10)
    
    # Calculate total bars for track length
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of music at {bpm} BPM...")
    
    # Helper functions for DFA compliance
    def safe_vol(vol):
        return max(0, min(127, int(vol)))
    
    def is_valid_note(note):
        return 0 <= note <= 127
    
    def get_vol(pos, start=0, end=127):
        return safe_vol(start + (pos * (end - start)))
    
    # Track active notes to prevent overlaps
    active_notes = {0: {}, 1: {}, 2: {}, 3: {}}
    
    def add_note_safe(track, channel, note, start_time, duration, velocity):
        """Add a note while preventing overlaps"""
        if track not in active_notes:
            active_notes[track] = {}
        
        if note in active_notes[track]:
            if active_notes[track][note] > start_time:
                return False
        
        midi.addNote(track, channel, note, start_time, duration, velocity)
        active_notes[track][note] = start_time + duration
        return True
    
    # Iconic organ riff from Show Me Love (preserved)
    organ_pattern = [
        0, 0, 0, 0, 3, 3, 0, 0,
        0, 0, 0, 0, 5, 5, 3, 3
    ]
    
    # Bass pattern with quarter notes (preserved)
    bass_pattern = [
        0, -999, -999, -999, 3, -999, -999, -999,
        0, -999, -999, -999, 5, -999, 3, -999
    ]
    
    # Alternative bass pattern (preserved)
    bass_pattern2 = [
        0, -999, 0, -999, 3, -999, 3, -999,
        5, -999, 3, -999, 0, -999, 0, -999
    ]
    
    # Hi-hat pattern (preserved)
    hihat_pattern = [
        1.0, 0.7, 1.0, 0.7, 1.0, 0.7, 1.0, 0.7,
        1.0, 0.7, 1.0, 0.7, 1.0, 0.7, 1.0, 0.7
    ]
    
    # AM chord sequence (preserved)
    pad_progressions = [
        [0, 3, 7],       # A minor
        [3, 7, 10],      # C major
        [5, 8, 12],      # D minor
        [7, 10, 14]      # E minor
    ]
    
    # CC Automation - 16-step patterns per bar for eurorack
    def add_cc1_filter_automation(bar, position, section):
        """CC1 - Creative Filter Control for Lead Synth (Channel 0)"""
        cc1_values = []
        
        # Show Me Love style filter automation
        if position < 0.1:
            # Intro: Slow opening sweeps (0-40 range)
            cc1_values = [0, 5, 10, 15, 20, 25, 30, 35, 40, 35, 30, 25, 20, 15, 10, 5]
        elif position < 0.5:
            # Build: Subtle rhythmic cuts (20-60 range)
            cc1_values = [20, 40, 30, 50, 35, 55, 40, 60, 45, 50, 40, 45, 35, 50, 40, 35]
        elif position < 0.8:
            # Peak: Aggressive filtering (10-80 range) for classic house energy
            cc1_values = [10, 50, 30, 70, 40, 80, 50, 75, 60, 65, 50, 60, 40, 70, 50, 40]
        else:
            # Outro: Wide dramatic sweeps (0-100 range)
            fade = 1.0 - ((position - 0.8) / 0.2)
            base_vals = [30, 50, 40, 70, 60, 80, 70, 90, 80, 70, 60, 70, 50, 80, 60, 50]
            cc1_values = [int(v * fade) for v in base_vals]
        
        # Add CC1 events for each 16th note
        for step in range(16):
            cc_time = bar * 4 + step * 0.25
            midi.addControllerEvent(0, 0, cc_time, 1, cc1_values[step])
    
    def add_cc2_bass_ducking(bar, position, section):
        """CC2 - Bass Ducking Control with gradual recovery (Channel 1)"""
        # Show Me Love style ducking - classic house pumping
        if position < 0.1:
            min_duck, max_val = 90, 127  # Light duck in intro
        elif position < 0.5:
            min_duck, max_val = 70, 127  # Medium duck in build
        elif position < 0.8:
            min_duck, max_val = 50, 127  # Heavy duck for classic house pump
        else:
            # Outro fade
            fade = 1.0 - ((position - 0.8) / 0.2)
            min_duck, max_val = int(85 * fade), int(127 * fade)
        
        # Create gradual recovery ducking pattern
        recovery_75 = int(min_duck + (max_val - min_duck) * 0.75)
        recovery_90 = int(min_duck + (max_val - min_duck) * 0.90)
        
        # Pattern: kick on beats 1, 5, 9, 13 (steps 0, 4, 8, 12)
        cc2_values = [max_val] * 16
        
        # Apply ducking with gradual recovery
        for kick_step in [0, 4, 8, 12]:  # Kick positions
            if kick_step < 15:
                cc2_values[kick_step] = min_duck
                if kick_step + 1 < 16:
                    cc2_values[kick_step + 1] = recovery_75
                if kick_step + 2 < 16:
                    cc2_values[kick_step + 2] = recovery_90
                if kick_step + 3 < 16:
                    cc2_values[kick_step + 3] = max_val
        
        # Add CC2 events for each 16th note
        for step in range(16):
            cc_time = bar * 4 + step * 0.25
            midi.addControllerEvent(1, 1, cc_time, 2, cc2_values[step])
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        
        # Add CC automation for this bar
        add_cc1_filter_automation(bar, position, "main")
        add_cc2_bass_ducking(bar, position, "main")
        
        # Log progress
        if bar % 10 == 0:
            print(f"Processing bar {bar}/{total_bars}")
        
        # Add pad swells in strategic sections (preserved logic)
        if bar % 8 == 0 and position > 0.2:
            chord_index = (bar // 8) % len(pad_progressions)
            chord = pad_progressions[chord_index]
            
            # Build chord voicing
            pad_vol = get_vol(position, 60, 80)
            for note in chord:
                # Slight timing offsets for more organic feel
                offset = random.uniform(0, 0.1)
                pad_note = root_note + note + 12
                if is_valid_note(pad_note):
                    add_note_safe(2, 2, pad_note, time + offset, 4.0, pad_vol)
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS - converted to 6-drum limitation, drums start from beginning per DFA
            
            # PERSISTENT HI-HAT THROUGHOUT (42 = closed hat)
            hat_vol = int(hihat_pattern[step] * get_vol(position, 70, 100))
            add_note_safe(3, 9, 42, beat_time, 0.2, safe_vol(hat_vol))
            
            # Add open hi-hat for groove (46)
            if step % 2 == 1 and position > 0.1:
                open_hat_vol = get_vol(position, 60, 80)
                add_note_safe(3, 9, 46, beat_time, 0.2, safe_vol(open_hat_vol))
            
            # Kick drum - four on the floor (36) - starts from beginning per DFA requirement
            if step % 4 == 0:
                kick_vol = get_vol(position, 90, 110)
                add_note_safe(3, 9, 36, beat_time, 0.25, safe_vol(kick_vol))
            
            # Snare/clap on 2 and 4 (39 = clap)
            if step in [4, 12] and position > 0.1:
                snare_vol = get_vol(position, 80, 100)
                add_note_safe(3, 9, 39, beat_time, 0.2, safe_vol(snare_vol))
            
            # Ride cymbal for flavor in later sections (51) - replacing tambourine
            if position > 0.5 and step % 2 == 1:
                ride_vol = get_vol(position, 60, 80)
                add_note_safe(3, 9, 51, beat_time, 0.1, safe_vol(ride_vol))
            
            # ORGAN/SYNTH RIFF - the signature element (one octave down per DFA requirement)
            if position > 0.1:
                if step % 2 == 0 or position > 0.5:  # More notes as track progresses
                    organ_vol = get_vol(position, 80, 110)
                    note_index = step % len(organ_pattern)
                    organ_note = root_note + organ_pattern[note_index] - 12  # One octave down from original
                    if is_valid_note(organ_note):
                        add_note_safe(0, 0, organ_note, beat_time, 0.2, safe_vol(organ_vol))
            
            # BASS PATTERNS (preserved logic)
            if position > 0.05:
                if bass_pattern[step] != -999:
                    bass_vol = get_vol(position, 90, 110)
                    
                    # Switch between patterns based on position and bar
                    if position < 0.4 or (position > 0.6 and bar % 4 < 2):
                        bass_note = root_note + bass_pattern[step] - 12
                        if is_valid_note(bass_note):
                            add_note_safe(1, 1, bass_note, beat_time, 0.3, safe_vol(bass_vol))
                    elif bass_pattern2[step] != -999:
                        bass_note = root_note + bass_pattern2[step] - 12
                        if is_valid_note(bass_note):
                            add_note_safe(1, 1, bass_note, beat_time, 0.3, safe_vol(bass_vol))
    
    # Create output directory
    os.makedirs("output", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_show_me_love_dfa_track():
    """Generate a Show Me Love style track converted to DFA specifications"""
    
    try:
        # A minor - preserved from original (Show Me Love key)
        root_note = 57  # A3
        key_name = 'Am'
        bpm = 118  # Must be 108, 118, or 128 per DFA requirements
        
        # DFA filename format: [8chars][key][bpm].mid
        filename = f"showlove{key_name}{bpm}.mid"
        
        success = create_show_me_love_dfa_style(f"output/{filename}", bpm=bpm, length_minutes=4.0, root_note=root_note)
        if success:
            print(f"Created Show Me Love DFA track: {filename}")
            print(f"Key: A minor, BPM: {bpm}")
            print("DFA Features:")
            print("- Instruments 0-25 only")
            print("- 6-drum kit (36,38,39,42,46,51)")
            print("- CC1 filter automation on organ/lead")
            print("- CC2 bass ducking with gradual recovery")
            print("- Lead channel one octave down")
            print("- Drums start from beginning")
            print("- Classic Show Me Love DNA preserved")
            print("- Iconic organ riff pattern intact")
            print("- Original bass patterns maintained")
            print("- AM chord progression preserved")
            return filename
        else:
            print("Failed to create track.")
            return None
    
    except Exception as e:
        print(f"Error in generate_track: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting Show Me Love DFA track generation...")
    filename = generate_show_me_love_dfa_track()
    if filename:
        print(f"DFA house track created successfully: {filename}")
    else:
        print("Failed to create track.")