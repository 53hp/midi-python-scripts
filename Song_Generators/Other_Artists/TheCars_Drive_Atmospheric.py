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
    midi = MIDIFile(4)  # 4 tracks with CC automation
    tempo = 118  # Slower, more hypnotic than typical DFA but still danceable
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 81)    # Track 0: Dreamy lead synth (Device ch 1)
    midi.addProgramChange(1, 1, 0, 38)    # Track 1: Deep bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 89)    # Track 2: Atmospheric pads (Device ch 3)
    # Track 3: Drums (Device ch 10)
    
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
        
        # Add atmospheric pad chords
        if bar % 8 == 0 and position > 0.2:
            chord_index = (bar // 8) % len(pad_progressions)
            chord = pad_progressions[chord_index]
            pad_vol = get_vol(position - 0.2, 40, 65)
            for note in chord:
                midi.addNote(2, 2, root_note + note + 24, time, 8.0, pad_vol)
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # CC1 Filter Sweeps on Track 1 (Lead Synth) - Perfect for eurorack filter control
            if step % 4 == 0:  # Quarter note timing for smooth sweeps
                filter_base = 64
                
                if position < 0.25:
                    # Gentle intro filter movement
                    filter_val = int(filter_base + 20 * math.sin(beat_time * 0.2))
                elif 0.4 < position < 0.5:
                    # Build section - dramatic sweep up
                    build_progress = (position - 0.4) / 0.1
                    filter_val = int(30 + (build_progress * 70))  # Sweep from closed to open
                elif 0.49 < position < 0.51:
                    # Drop moment - snap filter closed
                    filter_val = 25
                elif position < 0.75:
                    # Main section - rhythmic filter pumping
                    filter_val = 60 + int(35 * math.sin(beat_time * 0.4))
                else:
                    # Outro - slow sweep down
                    filter_val = int(90 - ((position - 0.75) * 4 * 50))
                
                filter_val = max(0, min(127, filter_val))
                midi.addControllerEvent(0, 0, beat_time, 1, filter_val)
            
            # CC2 Ducking on Track 2 (Bass) - Perfect for VCA ducking in eurorack
            if step % 2 == 0:  # 8th note timing for tight ducking
                duck_base = 90  # Higher base for less ducking when open
                
                if position < 0.15:
                    # Gentle intro - minimal ducking
                    duck_val = duck_base + random.randint(-5, 5)
                elif position < 0.5:
                    # Building section - rhythmic ducking pattern
                    duck_pattern = [50, 85, 65, 90, 45, 80, 60, 95]  # Creates pumping effect
                    duck_val = duck_pattern[step % len(duck_pattern)]
                elif 0.6 < position < 0.8:
                    # Breakdown - less aggressive ducking
                    duck_val = duck_base - 15 + random.randint(-10, 10)
                else:
                    # Peak section - maximum pumping effect
                    duck_pattern = [35, 95, 45, 85, 30, 100, 40, 90]  # More extreme ducking
                    duck_val = duck_pattern[step % len(duck_pattern)]
                
                duck_val = max(0, min(127, duck_val))
                midi.addControllerEvent(1, 1, beat_time, 2, duck_val)
            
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
    print("\n=== The Cars - Drive (DFA Remix Style) + Eurorack CC Automation ===")
    print("Channel 1: Dreamy lead synth + CC1 (Filter Sweeps)")
    print("Channel 2: Hypnotic reimagined bassline + CC2 (VCA Ducking)")
    print("Channel 3: Atmospheric pads") 
    print("Channel 10: Minimalist drums with space")
    print("CC AUTOMATION:")
    print("  - CC1 (Track 1): Filter cutoff sweeps - perfect for eurorack filter control")
    print("  - CC2 (Track 2): VCA ducking patterns - creates pumping bass effect")
    print("118 BPM - Slower, more hypnotic than typical DFA but still danceable")