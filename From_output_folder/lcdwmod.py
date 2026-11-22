from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_fhr_beaches_style(output_file: str, length_minutes: float = 6.0, root_note: int = 48):
    """
    Create a MIDI file inspired by French Horn Rebellion's disco-funk electronic style
    with Channel 5 modulation for funky, upbeat electronic disco energy
    """
    midi = MIDIFile(5)  # Added Channel 5 modulation track
    tempo = 128  # Updated to 128 BPM
    
    # Initialize all tracks with tempo
    for track in range(5):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 62)    # Track 0: Synth brass/lead (Device ch 1)
    midi.addProgramChange(1, 1, 0, 36)    # Track 1: Funky bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 81)    # Track 2: Synth pad/stabs (Device ch 3)
    # Track 3: Drums (Device ch 10)
    midi.addProgramChange(4, 4, 0, 0)     # Track 4: Channel 5 Modulation
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # Funky horn/synth lead pattern with French Horn Rebellion vibe
    lead_pattern = [
        0, -999, 4, -999, 7, 4, 0, -999,
        -5, -999, 0, -999, 4, 0, -5, -999
    ]
    
    # Second pattern for variation
    lead_pattern2 = [
        4, 7, 4, 0, -999, 0, 4, 7,
        0, 4, 0, -5, -999, -5, 0, 4
    ]
    
    # Disco-funk bassline
    bass_pattern = [
        0, 0, 2, 4, 7, 4, 2, 0,
        -5, -5, -3, -1, 2, -1, -3, -5
    ]
    
    # Channel 5 modulation patterns - funky, upbeat disco sequences
    funky_sequence_a = [0, 4, 7, 4, 2, 7, 4, 0, 2, 4, 7, 9, 7, 4, 2, 0]
    funky_sequence_b = [7, 9, 12, 9, 7, 4, 7, 9, 12, 14, 12, 9, 7, 4, 0, 4]
    
    # Chord stabs for synth track
    chord_pattern = [
        1, 0, 0, 0, 1, 0, 0, 0,
        1, 0, 0, 0, 1, 0, 0, 1
    ]
    
    # Prominent hi-hat pattern with disco feel
    hihat_pattern = [
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7,
        1.0, 0.7, 0.9, 0.7, 1.0, 0.7, 0.9, 0.7
    ]
    
    # Open hi-hat pattern
    open_hihat_pattern = [
        0, 0, 0, 1, 0, 0, 0, 1,
        0, 0, 0, 1, 0, 0, 0, 1
    ]
    
    # Disco-funk chord voicings
    chord_voicings = [
        [0, 4, 7, 11],     # maj7
        [0, 4, 7, 10],     # dom7
        [2, 5, 9, 12],     # min7
        [-2, 2, 5, 9]      # sus4
    ]
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position in the track"""
        return int(start + (pos * (end - start)))
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        
        # Choose modulation sequence based on energy level and funkiness
        if position < 0.25 or (0.6 < position < 0.75):
            current_funky_seq = funky_sequence_a
        else:
            current_funky_seq = funky_sequence_b
        
        # Add funky chord stabs
        if bar % 4 == 0 and position > 0.3:
            chord_index = (bar // 4) % len(chord_voicings)
            chord = chord_voicings[chord_index]
            for note in chord:
                stab_vol = get_vol(position - 0.3, 75, 95)
                midi.addNote(2, 2, root_note + note + 24, time, 0.2, stab_vol)
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # CHANNEL 5 MODULATION TRACK - Funky disco-electronic patterns
            # PITCH OUT - Funky sequences with electronic disco energy
            if position > 0.05:  # Start early for funky energy
                if step % 2 == 0:  # 8th notes for disco-funk groove
                    seq_idx = (step // 2) % len(current_funky_seq)
                    funky_note = 50 + current_funky_seq[seq_idx]  # Mid register
                    
                    # Volume builds with funky energy
                    if position < 0.2:
                        funky_vel = get_vol(position * 5, 55, 75)  # Funky start
                    elif position < 0.4:
                        funky_vel = get_vol(position, 75, 90)  # Building funk
                    elif 0.6 < position < 0.8:
                        funky_vel = get_vol(position, 60, 80)  # Breakdown funk
                    else:
                        funky_vel = get_vol(position, 85, 100)  # Peak funk
                    
                    midi.addNote(4, 4, funky_note, beat_time, 0.18, funky_vel)
                
                # Add syncopated funk hits
                elif position > 0.3 and step % 8 == 3:
                    seq_idx = ((step - 3) // 8) % len(current_funky_seq)
                    synco_note = 50 + current_funky_seq[seq_idx] + 5  # Slight variation
                    synco_vel = get_vol(position, 65, 85)
                    midi.addNote(4, 4, synco_note, beat_time, 0.12, synco_vel)
            
            # MOD OUT - CC1 (Mod Wheel) - Funky filter disco sweeps
            if step % 6 == 0:  # Syncopated timing for funk
                mod_base = 64
                
                if position < 0.2:
                    # Funky intro modulation
                    mod_val = int(mod_base + 18 * math.sin(beat_time * 0.25))
                elif position < 0.4:
                    # Building disco funk sweeps
                    mod_val = int(mod_base + 30 * math.sin(beat_time * 0.35) + 15 * math.cos(beat_time * 0.8))
                elif 0.6 < position < 0.8:
                    # Breakdown with funky modulation
                    mod_val = int(mod_base + 20 * math.sin(beat_time * 0.15))
                else:
                    # Peak funk - complex electronic sweeps
                    mod_val = int(mod_base + 40 * math.sin(beat_time * 0.4) + 20 * math.sin(beat_time * 1.1))
                
                mod_val = max(0, min(127, mod_val))
                midi.addControllerEvent(4, 4, beat_time, 1, mod_val)
            
            # CC OUT - CC2 (Breath Control) - Funky rhythmic disco pumping
            if step % 3 == 0:  # Triplet feel for funk
                cc_base = 64
                
                if position < 0.2:
                    cc_val = cc_base + random.randint(-10, 10)
                elif position < 0.4:
                    # Funky rhythmic patterns
                    funk_pattern = [30, 15, 35, 20, 32, 18, 38, 22]
                    funk = funk_pattern[step % len(funk_pattern)]
                    cc_val = cc_base + funk
                elif 0.6 < position < 0.8:
                    # Breakdown funk
                    cc_val = cc_base + random.randint(-12, 12)
                else:
                    # Peak funky pumping
                    funk_pattern = [45, 25, 50, 30, 48, 28, 52, 32]
                    funk = funk_pattern[step % len(funk_pattern)]
                    cc_val = cc_base + funk
                
                cc_val = max(0, min(127, cc_val))
                midi.addControllerEvent(4, 4, beat_time, 2, cc_val)
            
            # CC7 (Volume) - Disco-funk filter effects and builds
            if step % 8 == 0:
                vol_base = 64
                
                if 0.38 < position < 0.42:
                    # Disco build-up
                    build_progress = (position - 0.38) / 0.04
                    vol_val = int(vol_base - 25 + (build_progress * 50))
                elif 0.58 < position < 0.62:
                    # Another funky build
                    build_progress = (position - 0.58) / 0.04
                    vol_val = int(vol_base - 20 + (build_progress * 45))
                else:
                    # Funky filter movements
                    vol_val = vol_base + int(25 * math.sin(beat_time * 0.3))
                
                vol_val = max(0, min(127, vol_val))
                midi.addControllerEvent(4, 4, beat_time, 7, vol_val)
            
            # CC10 (Pan) - Funky stereo disco movement
            if step % 7 == 0:
                pan_val = 64 + int(25 * math.sin(beat_time * 0.45))
                pan_val = max(0, min(127, pan_val))
                midi.addControllerEvent(4, 4, beat_time, 10, pan_val)
            
            # ORIGINAL TRACKS (updated to 128 BPM)
            
            # Disco hi-hats
            hat_vol = int(hihat_pattern[step] * get_vol(position, 70, 100))
            midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)
            
            # Open hi-hat
            if open_hihat_pattern[step] == 1:
                open_vol = get_vol(position, 60, 80)
                midi.addNote(3, 9, 46, beat_time, 0.2, open_vol)
            
            # Four on the floor kick
            if step % 4 == 0:
                kick_vol = get_vol(position, 95, 115)
                midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Snare on 2 and 4
            if step in [4, 12]:
                snare_vol = get_vol(position, 85, 105)
                midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)
            
            # Funky synth brass/lead
            if position > 0.1:
                current_pattern = lead_pattern if bar % 4 < 2 else lead_pattern2
                
                if current_pattern[step] != -999:
                    lead_vol = get_vol(position, 80, 105)
                    midi.addNote(0, 0, root_note + current_pattern[step] + 12, beat_time, 0.15, lead_vol)
            
            # Disco-funk bassline
            if position > 0.05:
                if step % 2 == 0:  # 8th notes
                    bass_idx = step // 2 % len(bass_pattern)
                    bass_note = root_note + bass_pattern[bass_idx] - 12
                    bass_vol = get_vol(position, 90, 115)
                    
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
            
            # Chord stabs
            if chord_pattern[step] == 1 and position > 0.25:
                chord_index = bar % len(chord_voicings)
                chord = chord_voicings[chord_index]
                
                for note_idx, note in enumerate(chord):
                    stab_note = root_note + note + 12
                    stab_vol = get_vol(position, 75, 95) - (note_idx * 3)
                    
                    if 0 <= stab_note <= 127:
                        midi.addNote(2, 2, stab_note, beat_time, 0.2, stab_vol)
            
            # Add percussion fills as the track builds
            if position > 0.7:
                # Tambourine on offbeats for disco feel
                if step % 2 == 1:
                    tamb_vol = get_vol(position - 0.7, 60, 80)
                    midi.addNote(3, 9, 54, beat_time, 0.1, tamb_vol)
                
                # Occasional cowbell for flavor
                if step % 8 == 3 and random.random() > 0.6:
                    midi.addNote(3, 9, 56, beat_time, 0.1, 75)
    
    # Create output directory if it doesn't exist
    os.makedirs("output/fhr", exist_ok=True)
    
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")

def generate_tracks(num_tracks: int = 3):
    """Generate French Horn Rebellion style tracks with Channel 5 modulation"""
    # Available root notes for different key variations
    root_note_options = [48, 50, 51, 53, 55]  # C3, D3, D#3, F3, G3
    
    note_names = {
        48: 'C3', 50: 'D3', 51: 'Ds3', 53: 'F3', 55: 'G3'
    }
    
    for i in range(num_tracks):
        root = random.choice(root_note_options)
        key_name = note_names[root]
        now = datetime.now()
        filename = f"output/fhr/FHR_FUNK_CH5_{i+1:03d}_BPM128_{key_name}_{now.month:02d}{now.day:02d}.mid"
        create_fhr_beaches_style(filename, length_minutes=6.0, root_note=root)
        print(f"Created French Horn Rebellion style track {i+1} in {key_name} with Channel 5 modulation")

if __name__ == "__main__":
    generate_tracks(3)
    print("\n=== French Horn Rebellion Disco-Funk + Channel 5 Modulation ===")
    print("Channel 1: Funky synth brass/lead")
    print("Channel 2: Disco-funk bassline")
    print("Channel 3: Synth pad/stabs") 
    print("Channel 10: Disco drums with tambourine & cowbell")
    print("Channel 5: FUNKY DISCO MODULATION:")
    print("  - PITCH: Funky 8th note sequences with syncopated hits")
    print("  - MOD (CC1): Disco filter sweeps with funk timing")
    print("  - CC (CC2): Triplet-feel rhythmic funk pumping")
    print("  - CC7: Disco build-ups and funky filter movements")
    print("  - CC10: Funky stereo disco movement")
    print("  - GATE/TRIG: Follow funky sequence")
    print("  - VEL: Builds from funky start to peak disco energy")