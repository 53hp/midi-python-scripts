from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_eyes_without_face_style(output_file: str, length_minutes: float = 8.0, root_note: int = 48):
    """
    Create a DFA-style remix of Eyes Without a Face with VCA ducking control
    Dark, atmospheric electronic disco with haunting synth sequences
    """
    midi = MIDIFile(4)  # 4 tracks with CC ducking control
    tempo = 118  # Moody, mid-tempo groove perfect for this track
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping
    midi.addProgramChange(0, 0, 0, 81)    # Track 0: Dark synth lead (Device ch 1)
    midi.addProgramChange(1, 1, 0, 38)    # Track 1: Deep bass (Device ch 2)
    midi.addProgramChange(2, 2, 0, 89)    # Track 2: Atmospheric pads (Device ch 3)
    # Track 3: Drums (Device ch 10)
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # Haunting main melody pattern inspired by the original
    main_melody = [
        0, 4, 7, 4, 0, -3, 0, 4,
        7, 4, 0, -3, 0, 4, 7, 11
    ]
    
    # Dark, pulsing bassline
    bass_pattern = [
        0, -999, 0, -5, 0, -999, -7, -5,
        0, -999, 0, -3, -5, -999, -7, 0
    ]
    
    # Atmospheric pad progression
    pad_chords = [
        [0, 3, 7, 10],    # Minor 7th - dark and moody
        [-5, -2, 2, 5],   # Suspended minor
        [0, 4, 7, 11],    # Major 7th - brief light
        [-3, 0, 4, 7]     # Minor resolution
    ]
    
    # Minimal hi-hat pattern for atmosphere
    hihat_pattern = [
        0.8, 0.3, 0.6, 0.3, 0.8, 0.3, 0.6, 0.3,
        0.8, 0.3, 0.6, 0.3, 0.8, 0.3, 0.6, 0.3
    ]
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position in the track"""
        return int(start + (pos * (end - start)))
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        
        # Add atmospheric pad chords
        if bar % 4 == 0 and position > 0.2:
            chord_index = (bar // 4) % len(pad_chords)
            chord = pad_chords[chord_index]
            pad_vol = get_vol(position, 45, 70)
            
            for note in chord:
                # Slight timing variations for organic feel
                offset = random.uniform(0, 0.15)
                midi.addNote(2, 2, root_note + note + 24, time + offset, 3.8, pad_vol)
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # VCA DUCKING CONTROL via CC messages
            # CC1 on Track 1 (Channel 1) - Lead synth ducking
            if step % 4 == 0:  # Quarter note ducking pattern
                if position < 0.25:
                    # Intro - gentle ducking
                    duck_val = 127 - int(30 * math.sin(beat_time * 2))  # Invert for ducking
                elif position < 0.5:
                    # Build - more pronounced ducking
                    duck_val = 127 - int(45 * math.sin(beat_time * 2))
                elif 0.6 < position < 0.8:
                    # Breakdown - minimal ducking
                    duck_val = 127 - int(15 * math.sin(beat_time * 2))
                else:
                    # Climax - heavy ducking for drama
                    duck_val = 127 - int(60 * math.sin(beat_time * 2))
                
                duck_val = max(20, min(127, duck_val))  # Keep some minimum level
                midi.addControllerEvent(0, 0, beat_time, 1, duck_val)
            
            # CC2 on Track 2 (Channel 2) - Bass ducking (opposite phase)
            if step % 4 == 2:  # Offset by half beat for rhythmic interest
                if position < 0.25:
                    # Intro - gentle bass ducking
                    bass_duck = 127 - int(25 * math.sin(beat_time * 2 + math.pi))  # Phase shifted
                elif position < 0.5:
                    # Build - rhythmic bass ducking
                    bass_duck = 127 - int(40 * math.sin(beat_time * 2 + math.pi))
                elif 0.6 < position < 0.8:
                    # Breakdown - subtle bass ducking
                    bass_duck = 127 - int(12 * math.sin(beat_time * 2 + math.pi))
                else:
                    # Climax - dramatic bass ducking
                    bass_duck = 127 - int(55 * math.sin(beat_time * 2 + math.pi))
                
                bass_duck = max(30, min(127, bass_duck))  # Keep bass present
                midi.addControllerEvent(1, 1, beat_time, 2, bass_duck)
            
            # ORIGINAL TRACKS - DFA disco style
            
            # Minimal, atmospheric drums
            if step % 4 == 0:  # Four on the floor kick
                kick_vol = get_vol(position, 90, 110)
                midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Atmospheric hi-hats
            if hihat_pattern[step] > 0:
                hat_vol = int(hihat_pattern[step] * get_vol(position, 60, 85))
                midi.addNote(3, 9, 42, beat_time, 0.12, hat_vol)
            
            # Sparse snare for atmosphere
            if step in [4, 12] and position > 0.3:
                snare_vol = get_vol(position, 70, 85)
                midi.addNote(3, 9, 38, beat_time, 0.18, snare_vol)
            
            # Dark, haunting main melody
            if position > 0.1:
                if main_melody[step] != -999:
                    melody_vol = get_vol(position, 75, 95)
                    midi.addNote(0, 0, root_note + main_melody[step] + 12, beat_time, 0.2, melody_vol)
            
            # Deep, pulsing bass
            if position > 0.05:
                if bass_pattern[step] != -999:
                    bass_vol = get_vol(position, 85, 105)
                    midi.addNote(1, 1, root_note + bass_pattern[step] - 12, beat_time, 0.35, bass_vol)
            
            # Add rhythmic stabs during intense sections
            if position > 0.5 and step % 8 == 2:
                stab_vol = get_vol(position, 60, 80)
                midi.addNote(0, 0, root_note + 7, beat_time, 0.1, stab_vol)
            
            # Atmospheric percussion fills
            if position > 0.7:
                # Subtle shaker for texture
                if step % 3 == 1:
                    shaker_vol = 45
                    midi.addNote(3, 9, 70, beat_time, 0.08, shaker_vol)
    
    # Create output directory if it doesn't exist
    os.makedirs("output/dfa", exist_ok=True)
    
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")

def generate_tracks():
    """Generate Eyes Without a Face DFA remix tracks in two complementary keys"""
    # Two keys that work well for dark, atmospheric tracks
    keys = [
        (43, 'G2'),   # G minor - dark and moody
        (50, 'D3')    # D minor - slightly brighter but still atmospheric
    ]
    
    for i, (root_note, key_name) in enumerate(keys):
        now = datetime.now()
        filename = f"output/dfa/EYESNOFACE_{i+1:03d}_BPM118_{key_name}_{now.month:02d}{now.day:02d}.mid"
        create_eyes_without_face_style(filename, length_minutes=8.0, root_note=root_note)
        print(f"Created Eyes Without a Face DFA remix {i+1} in {key_name} with Channel 5 modulation")

if __name__ == "__main__":
    generate_tracks()
    print("\n=== Eyes Without a Face - DFA Remix + VCA Ducking Control ===")
    print("Channel 1: Dark synth lead melody + CC1 (VCA ducking)")
    print("Channel 2: Deep pulsing bassline + CC2 (VCA ducking)")
    print("Channel 3: Atmospheric pad chords") 
    print("Channel 10: Minimal atmospheric drums")
    print("VCA DUCKING CONTROL:")
    print("  - CC1 (Track 1): Lead synth ducking for rhythmic pumping")
    print("  - CC2 (Track 2): Bass ducking (phase-shifted) for groove")
    print("  - Ducking intensity builds with track energy")
    print("  - Perfect for eurorack VCA control!")