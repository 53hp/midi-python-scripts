from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_uk_garage_dfa_style(output_file: str, bpm: int = 128, length_minutes: float = 6.0, root_note: int = 48):
    """
    Create a modern UK garage track - converted to full DFA specifications.
    
    DFA Compliance:
    - Instruments 0-25 only
    - 6-drum limitation (36, 38, 39, 42, 46, 51)
    - CC1/CC2 eurorack automation
    - Filename format: [8chars][key][bpm].mid
    - Lead channel one octave down
    - Either bass OR drums must start from beginning
    
    Root note 48 = C3 (modern UK garage feel)
    """
    # Create a MIDI file with 4 tracks
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments (0-25 range only as per DFA requirements)
    midi.addProgramChange(0, 0, 0, 19)    # Track 0: Lead/Arp Synth (Channel 0 = Device ch 1)
    midi.addProgramChange(1, 1, 0, 3)     # Track 1: Reese Bass (Channel 1 = Device ch 2)
    midi.addProgramChange(2, 2, 0, 22)    # Track 2: Stab Synth (Channel 2 = Device ch 3)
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
    
    # UK Garage chord progression
    chord_progression = [
        [0, 4, 7, 11],    # Cmaj7
        [5, 9, 12, 16],   # Fmaj7
        [7, 11, 14, 17],  # Gdom7
        [0, 4, 7, 11]     # Cmaj7
    ]
    
    # Modern garage arp pattern - syncopated and skippy
    garage_arp = [
        0, -999, 4, -999, 7, -999, 11, 4,
        0, -999, -999, 7, 4, -999, 0, -999
    ]
    
    # UK garage bass pattern - more active and syncopated
    garage_bass = [
        0, -999, 0, 7, -999, 0, -999, 5,
        3, -999, 0, -999, 7, 0, -999, 0
    ]
    
    # Stab pattern - classic UK garage timing
    stab_pattern = [
        1, 0, 0, 1, 0, 1, 0, 0,
        0, 1, 0, 0, 1, 0, 1, 0
    ]
    
    # UK garage hi-hat pattern - much more complex
    garage_hats = [
        1.0, 0.0, 0.8, 0.0, 1.0, 0.6, 0.9, 0.0,
        1.0, 0.0, 0.7, 0.5, 1.0, 0.0, 0.8, 0.6
    ]
    
    # Song structure
    sections = {
        "intro": (0.0, 0.15),
        "buildup1": (0.15, 0.25),
        "drop1": (0.25, 0.45),
        "breakdown": (0.45, 0.55),
        "buildup2": (0.55, 0.65),
        "drop2": (0.65, 0.85),
        "outro": (0.85, 1.0)
    }
    
    def get_section(pos):
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "outro"
    
    # CC Automation - 16-step patterns per bar for eurorack
    def add_cc1_filter_automation(bar, position, section):
        """CC1 - Creative Filter Control for Lead Synth (Channel 0)"""
        cc1_values = []
        
        if section == "intro":
            # Slow opening sweeps (0-40 range)
            cc1_values = [0, 5, 10, 15, 20, 25, 30, 35, 40, 35, 30, 25, 20, 15, 10, 5]
        elif section in ["buildup1", "buildup2"]:
            # Fast ascending values (20-100 ramping)
            build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
            base = 20 + int(build_progress * 60)
            cc1_values = [base + i * 5 for i in range(16)]
            cc1_values = [min(100, v) for v in cc1_values]
        elif section in ["drop1", "drop2"]:
            # Quick rhythmic cuts (40-90 range) for garage energy
            cc1_values = [40, 70, 50, 80, 60, 90, 70, 85, 75, 60, 55, 75, 65, 85, 70, 60]
        elif section == "breakdown":
            # Wide dramatic sweeps (0-100 range)
            cc1_values = [0, 20, 40, 60, 80, 100, 85, 70, 55, 40, 25, 10, 15, 30, 45, 20]
        else:  # outro
            # Fade out filter
            fade = 1.0 - ((position - 0.85) / 0.15)
            base_vals = [50, 60, 55, 70, 65, 80, 75, 90, 85, 70, 65, 70, 55, 80, 65, 55]
            cc1_values = [int(v * fade) for v in base_vals]
        
        # Add CC1 events for each 16th note
        for step in range(16):
            cc_time = bar * 4 + step * 0.25
            midi.addControllerEvent(0, 0, cc_time, 1, cc1_values[step])
    
    def add_cc2_bass_ducking(bar, position, section):
        """CC2 - Bass Ducking Control with gradual recovery (Channel 1)"""
        # UK garage style ducking
        if section == "intro":
            min_duck, max_val = 90, 127  # Light duck
        elif section in ["buildup1", "buildup2"]:
            min_duck, max_val = 60, 127  # Building duck
        elif section in ["drop1", "drop2"]:
            min_duck, max_val = 30, 127  # Heavy duck for garage pump
        elif section == "breakdown":
            min_duck, max_val = 100, 127  # Minimal duck
        else:  # outro
            fade = 1.0 - ((position - 0.85) / 0.15)
            min_duck, max_val = int(85 * fade), int(127 * fade)
        
        # Create gradual recovery ducking pattern
        recovery_75 = int(min_duck + (max_val - min_duck) * 0.75)
        recovery_90 = int(min_duck + (max_val - min_duck) * 0.90)
        
        # UK garage kick pattern ducking - more complex
        cc2_values = [max_val] * 16
        
        # Apply ducking for garage kick pattern
        kick_positions = [0, 6, 8, 14]  # Syncopated garage kicks
        for kick_step in kick_positions:
            if kick_step < 15:
                cc2_values[kick_step] = min_duck
                if kick_step + 1 < 16:
                    cc2_values[kick_step + 1] = recovery_75
                if kick_step + 2 < 16:
                    cc2_values[kick_step + 2] = recovery_90
        
        # Add CC2 events for each 16th note
        for step in range(16):
            cc_time = bar * 4 + step * 0.25
            midi.addControllerEvent(1, 1, cc_time, 2, cc2_values[step])
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_section(position)
        
        # Add CC automation for this bar
        add_cc1_filter_automation(bar, position, section)
        add_cc2_bass_ducking(bar, position, section)
        
        # Log progress
        if bar % 20 == 0:
            print(f"Processing bar {bar}/{total_bars} - Section: {section}")
        
        # Get current chord
        chord_index = bar % len(chord_progression)
        current_chord = chord_progression[chord_index]
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # DRUMS - UK garage style with 6-drum limitation, drums start from beginning
            
            # UK garage kick pattern - syncopated (36)
            kick_on = False
            if section == "intro":
                # Simple four-on-the-floor in intro
                if step % 4 == 0:
                    kick_on = True
            elif section in ["buildup1", "buildup2"]:
                # Building complexity
                if step % 4 == 0 or (step == 6 and bar % 2 == 1):
                    kick_on = True
            elif section in ["drop1", "drop2"]:
                # Full UK garage kick pattern
                if step in [0, 6, 8, 14] or (step == 10 and bar % 4 == 3):
                    kick_on = True
            elif section == "breakdown":
                # Minimal kicks
                if step % 8 == 0:
                    kick_on = True
            else:  # outro
                if step % 4 == 0:
                    kick_on = True
            
            if kick_on:
                kick_vol = get_vol(position, 105, 125)
                add_note_safe(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # UK garage hi-hats - complex pattern (42 = closed hat)
            if garage_hats[step] > 0:
                hat_vol = int(garage_hats[step] * get_vol(position, 70, 95))
                add_note_safe(3, 9, 42, beat_time, 0.1, hat_vol)
            
            # Open hi-hats for garage shuffle (46)
            if section in ["drop1", "drop2"] and step % 4 == 2:
                open_hat_vol = get_vol(position, 80, 100)
                add_note_safe(3, 9, 46, beat_time, 0.15, open_hat_vol)
            
            # UK garage snare - on 2 and 4 but with variations (38)
            if step in [4, 12]:
                snare_vol = get_vol(position, 95, 115)
                add_note_safe(3, 9, 38, beat_time, 0.2, snare_vol)
                
                # Add clap layer in drops (39)
                if section in ["drop1", "drop2"]:
                    add_note_safe(3, 9, 39, beat_time + 0.01, 0.15, snare_vol - 20)
            
            # Garage percussion fills (51 = ride)
            if section in ["drop1", "drop2"] and step % 6 == 3:
                if random.random() > 0.7:
                    add_note_safe(3, 9, 51, beat_time, 0.1, 85)
            
            # UK GARAGE BASS - starts from beginning per DFA, more active pattern
            if garage_bass[step] != -999:
                bass_vol = get_vol(position, 100, 120)
                bass_note = root_note + garage_bass[step] - 12
                
                # Different bass behavior per section
                if section == "intro":
                    bass_vol = get_vol(position, 80, 100)
                elif section == "breakdown":
                    bass_vol = get_vol(position, 70, 90)
                elif section in ["drop1", "drop2"]:
                    bass_vol = get_vol(position, 110, 125)
                
                if is_valid_note(bass_note):
                    note_length = 0.15 if step % 2 == 0 else 0.1  # Skippy garage feel
                    add_note_safe(1, 1, bass_note, beat_time, note_length, bass_vol)
            
            # UK GARAGE ARP - skippy syncopated pattern (one octave down per DFA)
            if section in ["drop1", "drop2", "buildup1", "buildup2"]:
                if garage_arp[step] != -999:
                    arp_vol = get_vol(position, 85, 105)
                    arp_note = root_note + garage_arp[step]  # One octave down from original
                    if is_valid_note(arp_note):
                        add_note_safe(0, 0, arp_note, beat_time, 0.15, arp_vol)
            elif section == "intro" and position > 0.08:
                # Simpler pattern in intro
                if step % 4 == 0 and garage_arp[step] != -999:
                    arp_vol = get_vol(position, 70, 85)
                    arp_note = root_note + garage_arp[step]
                    if is_valid_note(arp_note):
                        add_note_safe(0, 0, arp_note, beat_time, 0.2, arp_vol)
            
            # UK GARAGE STABS - classic garage chord stabs
            if section in ["drop1", "drop2", "buildup2"] and stab_pattern[step] == 1:
                stab_vol = get_vol(position, 90, 110)
                
                # Add chord stab
                for note_idx, note in enumerate(current_chord[:3]):  # Use first 3 notes
                    stab_note = root_note + note + 12  # Up an octave for stabs
                    if is_valid_note(stab_note):
                        note_vol = safe_vol(stab_vol - (note_idx * 8))
                        add_note_safe(2, 2, stab_note, beat_time, 0.1, note_vol)
            
            # Atmospheric breakdown elements
            if section == "breakdown":
                # Sparse melodic elements
                if step % 8 == 0:
                    melody_vol = get_vol(position, 75, 90)
                    melody_note = root_note + current_chord[0] + 24  # High melody
                    if is_valid_note(melody_note):
                        add_note_safe(0, 0, melody_note, beat_time, 1.0, melody_vol)
    
    # Create output directory
    os.makedirs("output", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_uk_garage_dfa_track():
    """Generate a UK garage track converted to DFA specifications"""
    
    try:
        # C major - good for modern garage
        root_note = 48  # C3
        key_name = 'C'
        bpm = 128  # Must be 108, 118, or 128 per DFA requirements
        
        # DFA filename format: [8chars][key][bpm].mid
        filename = f"ukgarage{key_name}{bpm}.mid"
        
        success = create_uk_garage_dfa_style(f"output/{filename}", bpm=bpm, length_minutes=6.0, root_note=root_note)
        if success:
            print(f"Created UK garage DFA track: {filename}")
            print(f"Key: C major, BPM: {bpm}")
            print("DFA Features:")
            print("- Instruments 0-25 only")
            print("- 6-drum kit (36,38,39,42,46,51)")
            print("- CC1 filter automation on lead synth")
            print("- CC2 bass ducking with gradual recovery")
            print("- Lead channel one octave down")
            print("- Drums start from beginning")
            print("UK Garage Features:")
            print("- Syncopated kick patterns")
            print("- Complex hi-hat programming")
            print("- Skippy bass and arp patterns")
            print("- Classic garage chord stabs")
            print("- Modern drop/buildup structure")
            print("- Atmospheric breakdown section")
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
    print("Starting UK garage DFA track generation...")
    filename = generate_uk_garage_dfa_track()
    if filename:
        print(f"DFA UK garage track created successfully: {filename}")
    else:
        print("Failed to create track.")