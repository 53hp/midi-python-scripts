from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_cars_drive_style(output_file: str, length_minutes: float = 8.0, root_note: int = 50):  # D3 for that melancholic feel
    """
    Create a DFA-style remix of The Cars - Drive
    Atmospheric, hypnotic, with dreamy synth textures and the iconic bassline reimagined
    """
    midi = MIDIFile(5)  # 5 tracks including Channel 5 modulation
    tempo = 118  # Slower, more hypnotic than typical DFA but still danceable
    
    # Initialize all tracks with tempo
    for track in range(5):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 81)    # Track 0: Dreamy lead synth (Device ch 1)
    midi.addProgramChange(1, 1, 0, 38)    # Track 1: Deep bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 89)    # Track 2: Atmospheric pads (Device ch 3)
    # Track 3: Drums (Device ch 10)
    midi.addProgramChange(4, 4, 0, 0)     # Track 4: Channel 5 Modulation
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # Dreamy lead pattern inspired by "Drive"'s haunting melody
    lead_pattern = [
        0, -999, 2, -999, 5, 2, 0, -999,
        7, -999, 5, -999, 2, 0, -2, -999
    ]
    
    # Alternate lead pattern for variation
    lead_pattern2 = [
        5, 7, 5, 2, -999, 2, 5, 7,
        0, 2, 0, -2, -999, -2, 0, 2
    ]
    
    # Hypnotic bassline (reimagined Cars drive bassline)
    bass_pattern = [
        0, 0, -2, 0, -5, 0, -2, 0,
        -7, -7, -5, -7, -2, -7, -5, -7
    ]
    
    # Channel 5 modulation patterns - atmospheric and dreamy
    dreamy_sequence_a = [0, 2, 5, 7, 5, 2, 0, -2, 0, 2, 5, 7, 9, 7, 5, 2]
    dreamy_sequence_b = [5, 7, 9, 12, 9, 7, 5, 2, 7, 9, 12, 14, 12, 9, 7, 5]
    
    # Atmospheric pad chord progression
    pad_progressions = [
        [0, 2, 5, 9],      # Dreamy minor add9
        [-2, 2, 5, 7],     # Suspended atmosphere
        [0, 2, 5, 12],     # Open voicing
        [-5, -2, 2, 5]     # Modal shift
    ]
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position in the track"""
        return int(start + (pos * (end - start)))
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        
        # Choose modulation sequence based on mood and energy
        if position < 0.3 or (0.6 < position < 0.75):
            current_dreamy_seq = dreamy_sequence_a
        else:
            current_dreamy_seq = dreamy_sequence_b
        
        # Add atmospheric pad chords
        if bar % 8 == 0 and position > 0.2:
            chord_index = (bar // 8) % len(pad_progressions)
            chord = pad_progressions[chord_index]
            pad_vol = get_vol(position - 0.2, 40, 65)
            for note in chord:
                midi.addNote(2, 2, root_note + note + 24, time, 8.0, pad_vol)
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # CHANNEL 5 MODULATION TRACK - Atmospheric, dreamy Drive-inspired patterns
            # PITCH OUT - Dreamy sequences with Cars-like melancholy
            if position > 0.1:  # Start after brief intro
                if step % 2 == 0:  # 8th notes for dreamy float
                    seq_idx = (step // 2) % len(current_dreamy_seq)
                    dreamy_note = 48 + current_dreamy_seq[seq_idx]  # Mid register
                    
                    # Volume builds with atmospheric energy
                    if position < 0.25:
                        dreamy_vel = get_vol(position * 4, 50, 70)  # Gentle start
                    elif position < 0.5:
                        dreamy_vel = get_vol(position, 70, 85)  # Building atmosphere
                    elif 0.6 < position < 0.8:
                        dreamy_vel = get_vol(position, 55, 75)  # Breakdown dreaminess
                    else:
                        dreamy_vel = get_vol(position, 80, 95)  # Peak atmosphere
                    
                    midi.addNote(4, 4, dreamy_note, beat_time, 0.22, dreamy_vel)
                
                # Add subtle harmonic hits
                elif position > 0.4 and step % 8 == 4:
                    seq_idx = ((step - 4) // 8) % len(current_dreamy_seq)
                    harmony_note = 48 + current_dreamy_seq[seq_idx] + 7  # Fifth above
                    harmony_vel = get_vol(position, 45, 65)
                    midi.addNote(4, 4, harmony_note, beat_time, 0.15, harmony_vel)
            
            # MOD OUT - CC1 (Mod Wheel) - Dreamy atmospheric sweeps
            if step % 8 == 0:  # Slow, atmospheric timing
                mod_base = 64
                
                if position < 0.25:
                    # Gentle intro modulation
                    mod_val = int(mod_base + 15 * math.sin(beat_time * 0.15))
                elif position < 0.5:
                    # Building dreamy sweeps
                    mod_val = int(mod_base + 25 * math.sin(beat_time * 0.2) + 10 * math.cos(beat_time * 0.5))
                elif 0.6 < position < 0.8:
                    # Breakdown with ethereal modulation
                    mod_val = int(mod_base + 30 * math.sin(beat_time * 0.1))
                else:
                    # Peak dreamy - complex atmospheric sweeps
                    mod_val = int(mod_base + 35 * math.sin(beat_time * 0.25) + 15 * math.sin(beat_time * 0.8))
                
                mod_val = max(0, min(127, mod_val))
                midi.addControllerEvent(4, 4, beat_time, 1, mod_val)
            
            # CC OUT - CC2 (Breath Control) - Dreamy atmospheric breathing
            if step % 6 == 0:  # Slightly off-beat for organic feel
                cc_base = 64
                
                if position < 0.25:
                    cc_val = cc_base + random.randint(-8, 8)
                elif position < 0.5:
                    # Dreamy rhythmic patterns
                    dream_pattern = [20, 12, 25, 15, 22, 14, 28, 18]
                    dream = dream_pattern[step % len(dream_pattern)]
                    cc_val = cc_base + dream
                elif 0.6 < position < 0.8:
                    # Breakdown atmosphere
                    cc_val = cc_base + random.randint(-15, 15)
                else:
                    # Peak dreamy breathing
                    dream_pattern = [30, 18, 35, 22, 32, 20, 38, 25]
                    dream = dream_pattern[step % len(dream_pattern)]
                    cc_val = cc_base + dream
                
                cc_val = max(0, min(127, cc_val))
                midi.addControllerEvent(4, 4, beat_time, 2, cc_val)
            
            # CC7 (Volume) - Atmospheric builds and ethereal effects
            if step % 12 == 0:
                vol_base = 64
                
                if 0.45 < position < 0.5:
                    # Dreamy build-up
                    build_progress = (position - 0.45) / 0.05
                    vol_val = int(vol_base - 20 + (build_progress * 40))
                elif 0.75 < position < 0.8:
                    # Another atmospheric build
                    build_progress = (position - 0.75) / 0.05
                    vol_val = int(vol_base - 15 + (build_progress * 35))
                else:
                    # Gentle atmospheric movements
                    vol_val = vol_base + int(20 * math.sin(beat_time * 0.2))
                
                vol_val = max(0, min(127, vol_val))
                midi.addControllerEvent(4, 4, beat_time, 7, vol_val)
            
            # CC10 (Pan) - Dreamy stereo movement
            if step % 10 == 0:
                pan_val = 64 + int(20 * math.sin(beat_time * 0.3))
                pan_val = max(0, min(127, pan_val))
                midi.addControllerEvent(4, 4, beat_time, 10, pan_val)
            
            # ORIGINAL TRACKS (updated to 118 BPM)
            
            # Minimalist drums - more space, like Drive
            if step % 4 == 0:  # Four on the floor but softer
                kick_vol = get_vol(position, 85, 105)
                midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Gentle hi-hats
            if step % 2 == 0:
                hat_vol = get_vol(position, 60, 80)
                midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)
            
            # Subtle snare on 2 and 4
            if step in [4, 12] and position > 0.15:
                snare_vol = get_vol(position, 70, 85)
                midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)
            
            # Dreamy lead synth
            if position > 0.1:
                current_pattern = lead_pattern if bar % 4 < 2 else lead_pattern2
                
                if current_pattern[step] != -999:
                    lead_vol = get_vol(position, 65, 90)
                    midi.addNote(0, 0, root_note + current_pattern[step] + 12, beat_time, 0.2, lead_vol)
            
            # Hypnotic bassline (Cars Drive reimagined)
            if position > 0.05:
                if step % 2 == 0:  # 8th notes
                    bass_idx = step // 2 % len(bass_pattern)
                    bass_note = root_note + bass_pattern[bass_idx] - 12
                    bass_vol = get_vol(position, 80, 110)
                    
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
            
            # Add atmospheric percussion in later sections
            if position > 0.6:
                # Soft tambourine for texture
                if step % 8 == 6:
                    tamb_vol = get_vol(position - 0.6, 45, 65)
                    midi.addNote(3, 9, 54, beat_time, 0.1, tamb_vol)
                
                # Occasional rim shot for accent
                if step % 16 == 14 and random.random() > 0.7:
                    midi.addNote(3, 9, 37, beat_time, 0.1, 55)
    
    # Create output directory if it doesn't exist
    os.makedirs("output/cars", exist_ok=True)
    
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")

def generate_tracks(num_tracks: int = 3):
    """Generate Cars Drive DFA style tracks with Channel 5 modulation"""
    # Root note options for different moods
    root_note_options = [50, 52, 53, 55]  # D3, E3, F3, G3
    
    note_names = {
        50: 'D3', 52: 'E3', 53: 'F3', 55: 'G3'
    }
    
    for i in range(num_tracks):
        root = random.choice(root_note_options)
        key_name = note_names[root]
        now = datetime.now()
        filename = f"output/cars/CARS_DRIVE_{i+1:03d}_BPM118_{key_name}_{now.month:02d}{now.day:02d}.mid"
        create_cars_drive_style(filename, length_minutes=8.0, root_note=root)
        print(f"Created Cars Drive DFA style track {i+1} in {key_name} with Channel 5 modulation")

if __name__ == "__main__":
    generate_tracks(3)
    print("\n=== The Cars - Drive (DFA Remix Style) + Channel 5 Modulation ===")
    print("Channel 1: Dreamy lead synth")
    print("Channel 2: Hypnotic reimagined bassline")
    print("Channel 3: Atmospheric pads") 
    print("Channel 10: Minimalist drums with space")
    print("Channel 5: DREAMY ATMOSPHERIC MODULATION:")
    print("  - PITCH: Dreamy 8th note sequences with harmonic touches")
    print("  - MOD (CC1): Atmospheric sweeps with ethereal timing")
    print("  - CC (CC2): Dreamy breathing patterns for organic feel")
    print("  - CC7: Atmospheric builds and ethereal effects")
    print("  - CC10: Gentle dreamy stereo movement")
    print("  - GATE/TRIG: Follow dreamy sequence")
    print("  - VEL: Builds from gentle start to peak atmospheric energy")
    print("118 BPM - Slower, more hypnotic than typical DFA but still danceable")