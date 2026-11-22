from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_fhr_beaches_dfa_style(output_file: str, bpm: int = 118, length_minutes: float = 6.0, root_note: int = 48):
    """
    Create a MIDI file inspired by French Horn Rebellion's disco-funk electronic style
    - converted to full DFA specifications.
    
    DFA Compliance:
    - Instruments 0-25 only
    - 6-drum limitation (36, 38, 39, 42, 46, 51)
    - CC1/CC2 eurorack automation
    - Filename format: [8chars][key][bpm].mid
    - Lead channel one octave down
    - Either bass OR drums must start from beginning
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments (0-25 range only as per DFA requirements)
    midi.addProgramChange(0, 0, 0, 12)    # Track 0: Synth brass/lead (Channel 0 = Device ch 1)
    midi.addProgramChange(1, 1, 0, 3)     # Track 1: Funky bass (Channel 1 = Device ch 2)
    midi.addProgramChange(2, 2, 0, 21)    # Track 2: Synth pad/stabs (Channel 2 = Device ch 3)
    # Track 3: Drums (Channel 9 = Device ch 10)
    
    # Calculate total bars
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
        if not is_valid_note(note):
            return False
            
        if track not in active_notes:
            active_notes[track] = {}
        
        if note in active_notes[track]:
            if active_notes[track][note] > start_time:
                return False
        
        midi.addNote(track, channel, note, start_time, duration, safe_vol(velocity))
        active_notes[track][note] = start_time + duration
        return True
    
    # Funky horn/synth lead pattern with French Horn Rebellion vibe (preserved)
    lead_pattern = [
        0, -999, 4, -999, 7, 4, 0, -999,
        -5, -999, 0, -999, 4, 0, -5, -999
    ]
    
    # Second pattern for variation (preserved)
    lead_pattern2 = [
        4, 7, 4, 0, -999, 0, 4, 7,
        0, 4, 0, -5, -999, -5, 0, 4
    ]
    
    # Disco-funk bassline (preserved)
    bass_pattern = [
        0, 0, 2, 4, 7, 4, 2, 0,
        -5, -5, -3, -1, 2, -1, -3, -5
    ]
    
    # Chord stabs for synth track (preserved)
    chord_pattern = [
        1, 0, 0, 0, 1, 0, 0, 0,
        1, 0, 0, 0, 1, 0, 0, 1
    ]
    
    # Prominent hi-hat pattern with disco feel (preserved)
    hihat_pattern = [
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7,
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7
    ]
    
    # Open hi-hat pattern (preserved)
    open_hihat_pattern = [
        0, 0, 0, 1, 0, 0, 0, 1,
        0, 0, 0, 1, 0, 0, 0, 1
    ]
    
    # Disco-funk chord voicings (preserved)
    chord_voicings = [
        [0, 4, 7, 11],     # maj7
        [0, 4, 7, 10],     # dom7
        [-5, -1, 2, 7],    # extensions
        [0, 3, 7, 10]      # min7
    ]
    
    # CC Automation - 16-step patterns per bar for eurorack
    def add_cc1_filter_automation(bar, position):
        """CC1 - Creative Filter Control for Lead Synth (Channel 0)"""
        cc1_values = []
        
        if position < 0.25:
            # Intro: Slow opening sweeps (0-40 range)
            cc1_values = [0, 5, 10, 15, 20, 25, 30, 35, 40, 35, 30, 25, 20, 15, 10, 5]
        elif position < 0.6:
            # Mid section: Subtle rhythmic cuts (20-60 range)
            cc1_values = [20, 35, 25, 45, 30, 50, 35, 55, 40, 45, 35, 40, 30, 45, 35, 30]
        elif position < 0.85:
            # Peak section: Aggressive filtering (10-80 range)
            cc1_values = [10, 40, 20, 60, 30, 70, 40, 80, 50, 60, 40, 50, 30, 60, 40, 30]
        else:
            # Outro: Wide dramatic sweeps (0-100 range)
            fade = 1.0 - ((position - 0.85) / 0.15)
            base_vals = [30, 50, 40, 70, 60, 80, 70, 90, 80, 70, 60, 70, 50, 80, 60, 50]
            cc1_values = [int(v * fade) for v in base_vals]
        
        # Add CC1 events for each 16th note
        for step in range(16):
            cc_time = bar * 4 + step * 0.25
            midi.addControllerEvent(0, 0, cc_time, 1, cc1_values[step])
    
    def add_cc2_bass_ducking(bar, position):
        """CC2 - Bass Ducking Control with gradual recovery (Channel 1)"""
        # Determine ducking intensity based on position
        if position < 0.25:
            min_duck, max_val = 90, 127  # Light duck
        elif position < 0.6:
            min_duck, max_val = 70, 127  # Medium duck
        elif position < 0.85:
            min_duck, max_val = 50, 127  # Heavy duck for disco-funk pump
        else:
            # Outro fade
            fade = 1.0 - ((position - 0.85) / 0.15)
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
        position = bar / total_bars  # Track progress
        
        # Add CC automation for this bar
        add_cc1_filter_automation(bar, position)
        add_cc2_bass_ducking(bar, position)
        
        # Log progress
        if bar % 20 == 0:
            print(f"Processing bar {bar}/{total_bars}")
        
        # Add synth stabs/pads in sections (preserved logic)
        if position > 0.2 and bar % 4 == 0:
            chord_index = (bar // 4) % len(chord_voicings)
            chord = chord_voicings[chord_index]
            
            # Build chord voicing
            chord_vol = get_vol(position, 70, 90)
            for note in chord:
                pad_note = root_note + note + 12
                if is_valid_note(pad_note):
                    add_note_safe(2, 2, pad_note, time, 1.0, chord_vol)
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS - converted to 6-drum limitation, drums start from beginning per DFA
            
            # PERSISTENT HI-HAT THROUGHOUT (42 = closed hat) - starts from beginning per DFA
            hat_vol = int(hihat_pattern[step] * get_vol(position, 80, 110))
            add_note_safe(3, 9, 42, beat_time, 0.2, hat_vol)
            
            # Open hi-hat for disco groove (46)
            if open_hihat_pattern[step] == 1:
                open_hat_vol = get_vol(position, 70, 95)
                add_note_safe(3, 9, 46, beat_time, 0.3, open_hat_vol)
            
            # Kick drum - four-on-the-floor disco pattern (36) - starts from beginning per DFA
            if step % 4 == 0:
                kick_vol = get_vol(position, 100, 120)
                add_note_safe(3, 9, 36, beat_time, 0.25, kick_vol)
            
            # Snare on 2 and 4 (38)
            if step in [4, 12] and position > 0.05:
                snare_vol = get_vol(position, 90, 110)
                add_note_safe(3, 9, 38, beat_time, 0.2, snare_vol)
            
            # DFA disco percussion elements - converted to 6-drum kit
            if position > 0.7:
                # Ride cymbal on offbeats for disco feel (replacing tambourine - 51)
                if step % 2 == 1:
                    ride_vol = get_vol(position - 0.7, 60, 80)
                    add_note_safe(3, 9, 51, beat_time, 0.1, ride_vol)
                
                # Clap for flavor (39) - occasional accents
                if step % 8 == 3 and random.random() > 0.6:
                    add_note_safe(3, 9, 39, beat_time, 0.1, 75)
            
            # FUNKY BASS - starts earlier to establish groove (DFA requirement: bass OR drums from beginning)
            if position > 0.05:
                bass_vol = get_vol(position, 90, 115)
                note_length = 0.2 if step % 2 == 0 else 0.15  # Varied length for funk feel
                bass_note = root_note + bass_pattern[step] - 12
                if is_valid_note(bass_note):
                    add_note_safe(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # BRASS/LEAD SYNTH - builds in gradually (one octave down per DFA requirement)
            if position > 0.25:
                # First pattern in middle section
                if position < 0.6:
                    if lead_pattern[step] != -999:
                        lead_vol = get_vol(position - 0.25, 80, 105)
                        lead_note = root_note + lead_pattern[step]  # One octave down from original (+12)
                        if is_valid_note(lead_note):
                            add_note_safe(0, 0, lead_note, beat_time, 0.2, lead_vol)
                # Second pattern in later section
                else:
                    if lead_pattern2[step] != -999:
                        lead_vol = get_vol(position - 0.6, 90, 115)
                        lead_note = root_note + lead_pattern2[step]  # One octave down from original (+12)
                        if is_valid_note(lead_note):
                            add_note_safe(0, 0, lead_note, beat_time, 0.2, lead_vol)
            
            # SYNTH STABS for rhythm and texture (preserved logic)
            if position > 0.3 and chord_pattern[step] == 1:
                for note in [0, 4, 7]:
                    stab_vol = get_vol(position - 0.3, 75, 95)
                    stab_note = root_note + note + 24  # Keep high for texture contrast
                    if is_valid_note(stab_note):
                        add_note_safe(2, 2, stab_note, beat_time, 0.2, stab_vol)
    
    # Create output directory
    os.makedirs("output", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_fhr_beaches_dfa_track():
    """Generate a French Horn Rebellion style track converted to DFA specifications"""
    
    try:
        # C major - preserved from original
        root_note = 48  # C3
        key_name = 'C'
        bpm = 118  # Must be 108, 118, or 128 per DFA requirements
        
        # DFA filename format: [8chars][key][bpm].mid
        filename = f"beaches{key_name}{bpm}.mid"
        
        success = create_fhr_beaches_dfa_style(f"output/{filename}", bpm=bpm, length_minutes=6.0, root_note=root_note)
        if success:
            print(f"Created FHR Beaches DFA track: {filename}")
            print(f"Key: C major, BPM: {bpm}")
            print("DFA Features:")
            print("- Instruments 0-25 only")
            print("- 6-drum kit (36,38,39,42,46,51)")
            print("- CC1 filter automation on brass/lead")
            print("- CC2 bass ducking with gradual recovery")
            print("- Lead channel one octave down")
            print("- Drums start from beginning")
            print("- Original FHR disco-funk DNA preserved")
            print("- Funky horn/synth patterns intact")
            print("- Disco-funk bassline maintained")
            print("- Chord voicings and stab patterns kept")
            print("- 6-minute extended length preserved")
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
    print("Starting French Horn Rebellion 'Beaches' DFA track generation...")
    filename = generate_fhr_beaches_dfa_track()
    if filename:
        print(f"DFA disco-funk track created successfully: {filename}")
    else:
        print("Failed to create track.")