from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_unknown_zone_dfa_style(output_file: str, bpm: int = 118, length_minutes: float = 8.0, root_note: int = 36):
    """
    Create a MIDI file inspired by "Unknown Zone" industrial/minimal style
    - converted to full DFA specifications.
    
    DFA Compliance:
    - Instruments 0-25 only
    - 6-drum limitation (36, 38, 39, 42, 46, 51)
    - CC1/CC2 eurorack automation
    - Filename format: [8chars][key][bpm].mid
    - Lead channel one octave down
    - Either bass OR drums must start from beginning
    
    Root note 36 = C2 (low industrial feel)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments (0-25 range only as per DFA requirements)
    midi.addProgramChange(0, 0, 0, 21)    # Track 0: Main arp/chords (Channel 0 = Device ch 1)
    midi.addProgramChange(1, 1, 0, 3)     # Track 1: Bass (Channel 1 = Device ch 2)
    midi.addProgramChange(2, 2, 0, 18)    # Track 2: Second arp (Channel 2 = Device ch 3)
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
    
    # Main repeating pattern - more hypnotic and minimal (preserved)
    main_pattern = [
        0, -999, 3, -999, 0, -999, 3, -999,
        0, -999, 3, -999, 0, -999, 3, -999
    ]
    
    # Dark industrial bassline (preserved)
    bass_pattern = [
        0, -999, 0, -999, -2, -999, -2, -999,
        0, -999, 0, -2, -4, -2, 0, -999
    ]
    
    # Second arp pattern - complementary to main pattern (preserved)
    second_arp = [
        7, -999, 10, -999, 7, -999, 3, -999,
        7, -999, 10, -999, 7, -999, 3, -999
    ]
    
    # CC Automation - 16-step patterns per bar for eurorack
    def add_cc1_filter_automation(bar, position):
        """CC1 - Creative Filter Control for Lead Synth (Channel 0)"""
        cc1_values = []
        
        if position < 0.2:
            # Intro: Slow opening sweeps (0-40 range)
            cc1_values = [0, 3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33, 36, 39, 40, 37]
        elif position < 0.5:
            # Build: Subtle rhythmic cuts (20-60 range)
            cc1_values = [20, 30, 25, 40, 30, 45, 35, 50, 40, 45, 35, 40, 30, 45, 35, 30]
        elif 0.6 < position < 0.7:
            # Breakdown: Wide dramatic sweeps (0-100 range)
            cc1_values = [0, 12, 25, 37, 50, 62, 75, 87, 100, 87, 75, 62, 50, 37, 25, 12]
        elif position < 0.8:
            # Peak: Aggressive filtering (10-80 range)
            cc1_values = [10, 35, 20, 55, 30, 65, 40, 80, 50, 65, 40, 55, 30, 65, 45, 35]
        else:
            # Outro: Industrial fade
            fade = 1.0 - ((position - 0.8) / 0.2)
            base_vals = [25, 40, 30, 50, 40, 60, 50, 70, 60, 50, 40, 50, 35, 60, 45, 35]
            cc1_values = [int(v * fade) for v in base_vals]
        
        # Add CC1 events for each 16th note
        for step in range(16):
            cc_time = bar * 4 + step * 0.25
            midi.addControllerEvent(0, 0, cc_time, 1, cc1_values[step])
    
    def add_cc2_bass_ducking(bar, position):
        """CC2 - Bass Ducking Control with gradual recovery (Channel 1)"""
        # Industrial-style ducking
        if position < 0.2:
            min_duck, max_val = 85, 127  # Light duck
        elif position < 0.5:
            min_duck, max_val = 65, 127  # Medium duck
        elif 0.6 < position < 0.7:
            min_duck, max_val = 95, 127  # Minimal duck in breakdown
        elif position < 0.8:
            min_duck, max_val = 45, 127  # Heavy duck for industrial pump
        else:
            # Outro fade
            fade = 1.0 - ((position - 0.8) / 0.2)
            min_duck, max_val = int(75 * fade), int(127 * fade)
        
        # Create gradual recovery ducking pattern
        recovery_75 = int(min_duck + (max_val - min_duck) * 0.75)
        recovery_90 = int(min_duck + (max_val - min_duck) * 0.90)
        
        # Pattern: kick on beats 1, 9 (steps 0, 8) for industrial feel
        cc2_values = [max_val] * 16
        
        # Apply ducking with gradual recovery for kick pattern
        for kick_step in [0, 8]:  # Industrial kick positions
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
        add_cc1_filter_automation(bar, position)
        add_cc2_bass_ducking(bar, position)
        
        # Log progress
        if bar % 20 == 0:
            print(f"Processing bar {bar}/{total_bars}")
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS - converted to 6-drum limitation, drums start from beginning per DFA
            
            # Industrial kick pattern (36) - steady but minimal, starts from beginning
            if step % 8 == 0 or (step + 4) % 8 == 0:  # Steady but minimal (preserved pattern)
                kick_vol = get_vol(position, 100, 115)
                add_note_safe(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Hi-hats with slight swing (42 = closed hat)
            if step % 2 == 0:
                hat_vol = 85 if step % 4 == 0 else 70
                add_note_safe(3, 9, 42, beat_time + 0.02, 0.2, hat_vol)
            
            # Sparse, impactful snare (38)
            if step in [4, 12] and position > 0.2:
                add_note_safe(3, 9, 38, beat_time, 0.2, 95)
            
            # Industrial percussion in later sections - converted to 6-drum kit
            if position > 0.5 and step % 6 == 0:
                if random.random() > 0.6:
                    # Use open hi-hat for industrial texture (46)
                    add_note_safe(3, 9, 46, beat_time, 0.2, 80)
            
            # Add ride cymbal for extra industrial flavor in peak sections (51)
            if position > 0.7 and position < 0.8 and step % 12 == 0:
                add_note_safe(3, 9, 51, beat_time, 0.1, 75)
            
            # DARK PULSING BASS from the start (preserved logic)
            if position > 0.05:
                if bass_pattern[step] != -999:
                    bass_vol = get_vol(position, 95, 110)
                    bass_note = root_note + bass_pattern[step]
                    if is_valid_note(bass_note):
                        add_note_safe(1, 1, bass_note, beat_time, 0.4, bass_vol)
            
            # MAIN PATTERN (one octave down per DFA requirement)
            if position > 0.1:
                if main_pattern[step] != -999:
                    main_vol = get_vol(position, 80, 100)
                    main_note = root_note + main_pattern[step]  # One octave down from original (+12)
                    if is_valid_note(main_note):
                        add_note_safe(0, 0, main_note, beat_time, 0.2, main_vol)
            
            # SECOND ARP comes in later (preserved logic with one octave down)
            if position > 0.2 and not (0.6 < position < 0.7):  # Drops out during breakdown
                if second_arp[step] != -999:
                    arp_vol = get_vol(position, 70, 90)
                    arp_note = root_note + second_arp[step]  # One octave down from original (+12)
                    if is_valid_note(arp_note):
                        add_note_safe(2, 2, arp_note, beat_time, 0.2, arp_vol)
    
    # Create output directory
    os.makedirs("output", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_unknown_zone_dfa_track():
    """Generate an Unknown Zone style track converted to DFA specifications"""
    
    try:
        # C2 - preserved low industrial feel from original
        root_note = 36  # C2
        key_name = 'C'
        bpm = 118  # Must be 108, 118, or 128 per DFA requirements (closest to original 126)
        
        # DFA filename format: [8chars][key][bpm].mid
        filename = f"unknzone{key_name}{bpm}.mid"
        
        success = create_unknown_zone_dfa_style(f"output/{filename}", bpm=bpm, length_minutes=8.0, root_note=root_note)
        if success:
            print(f"Created Unknown Zone DFA track: {filename}")
            print(f"Key: C2 (low industrial), BPM: {bpm}")
            print("DFA Features:")
            print("- Instruments 0-25 only")
            print("- 6-drum kit (36,38,39,42,46,51)")
            print("- CC1 filter automation on main arp")
            print("- CC2 bass ducking with gradual recovery")
            print("- Lead channels one octave down")
            print("- Drums start from beginning")
            print("- Original Unknown Zone DNA preserved")
            print("- Hypnotic minimal main pattern intact")
            print("- Dark industrial bassline maintained")
            print("- Complementary second arp preserved")
            print("- 8-minute extended length kept")
            print("- Industrial kick pattern and breakdown structure")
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
    print("Starting Unknown Zone DFA track generation...")
    filename = generate_unknown_zone_dfa_track()
    if filename:
        print(f"DFA industrial track created successfully: {filename}")
    else:
        print("Failed to create track.")