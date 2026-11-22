from midiutil import MIDIFile
import random
from datetime import datetime
import os
import math

def create_swimmers_dfa_style(output_file: str, length_minutes: float = 8.0, root_note: int = 48):
    """
    Create a DFA-style remix of Broken Social Scene - Swimmers
    Dreamy, atmospheric electronic with building energy and euphoric breakdown
    """
    midi = MIDIFile(4)  # 4 tracks total
    tempo = 124  # DFA-style mid-tempo groove
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments with specific channel mapping (0-25 range)
    midi.addProgramChange(0, 0, 0, 12)    # Track 0: Dreamy lead synth (Channel 1) - Vibraphone
    midi.addProgramChange(1, 1, 0, 6)     # Track 1: Deep bass (Channel 2) - Electric Piano
    midi.addProgramChange(2, 2, 0, 21)    # Track 2: Chord stabs (Channel 3) - Accordion
    # Track 3: Drums (Channel 10)
    
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # Dreamy lead pattern inspired by Swimmers' floating melodies (one octave lower as requested)
    swimmers_lead = [
        0, 3, 5, 3, 7, 5, 3, 0,
        -2, 0, 3, 5, 7, 10, 7, 5
    ]
    
    # Alternative lead pattern for variation
    swimmers_lead_alt = [
        7, 5, 3, 5, 7, 10, 7, 5,
        3, 0, -2, 0, 3, 5, 3, 0
    ]
    
    # Pulsing bassline pattern
    bass_pattern = [
        0, -999, 0, -999, -5, -999, -5, -999,
        -7, -999, -7, -999, -2, -999, -2, -999
    ]
    
    # Chord stabs progression (building like BSS arrangements)
    chord_progressions = [
        [0, 3, 7],        # Minor triad
        [-5, -2, 2],      # iv chord
        [-7, -3, 0],      # bVI chord  
        [-2, 2, 5]        # V chord
    ]
    
    # Drum patterns - 6 sounds max: kick, snare, closed hi-hat, open hi-hat, crash, rim
    drum_sounds = {
        'kick': 36,
        'snare': 38, 
        'closed_hat': 42,
        'open_hat': 46,
        'crash': 49,
        'rim': 37
    }
    
    def get_vol(pos, start=0, end=127):
        """Helper function to calculate volume based on position in the track"""
        return int(start + (pos * (end - start)))
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        
        # Add chord stabs at strategic points
        if bar % 4 == 0 and position > 0.25:
            chord_index = (bar // 4) % len(chord_progressions)
            chord = chord_progressions[chord_index]
            stab_vol = get_vol(position - 0.25, 50, 85)
            
            for note in chord:
                midi.addNote(2, 2, root_note + note + 12, time, 0.5, stab_vol)
        
        for step in range(16):
            beat_time = time + step * 0.25
            
            # CC1 Filter sweep on Track 1 (Lead) - 1/4 beat timing for eurorack filter control
            if step % 4 == 0:
                filter_base = 70
                
                if position < 0.2:
                    # Gentle intro filter
                    filter_val = int(filter_base + 15 * math.sin(beat_time * 0.3))
                elif 0.3 < position < 0.4:
                    # Build up - dramatic sweep
                    build_progress = (position - 0.3) / 0.1
                    filter_val = int(40 + (build_progress * 60))
                elif 0.5 < position < 0.7:
                    # Euphoric section - wide sweeps
                    filter_val = 50 + int(40 * math.sin(beat_time * 0.2))
                else:
                    # Outro - settling down
                    filter_val = int(80 - ((position - 0.7) * 3 * 30))
                
                filter_val = max(20, min(127, filter_val))
                midi.addControllerEvent(0, 0, beat_time, 1, filter_val)
            
            # CC2 VCA ducking on Track 2 (Bass) - half beat timing for pumping effect
            if step % 2 == 0:
                duck_base = 85
                
                if position < 0.15:
                    # Subtle intro ducking
                    duck_val = duck_base + random.randint(-8, 8)
                elif position < 0.5:
                    # Building section - rhythmic pumping
                    duck_pattern = [45, 90, 55, 85, 40, 95, 50, 90]
                    duck_val = duck_pattern[step // 2 % len(duck_pattern)]
                elif 0.6 < position < 0.8:
                    # Breakdown - less aggressive
                    duck_val = duck_base - 10 + random.randint(-5, 5)
                else:
                    # Peak - maximum pump
                    duck_pattern = [30, 100, 35, 95, 25, 105, 40, 90]
                    duck_val = duck_pattern[step // 2 % len(duck_pattern)]
                
                duck_val = max(15, min(127, duck_val))
                midi.addControllerEvent(1, 1, beat_time, 2, duck_val)
            
            # DRUM TRACK (Channel 10)
            
            # Four on the floor kick
            if step % 4 == 0:
                kick_vol = get_vol(position, 90, 115)
                midi.addNote(3, 9, drum_sounds['kick'], beat_time, 0.2, kick_vol)
            
            # Snare on 2 and 4
            if step in [4, 12] and position > 0.1:
                snare_vol = get_vol(position, 75, 95)
                midi.addNote(3, 9, drum_sounds['snare'], beat_time, 0.15, snare_vol)
            
            # Closed hi-hats (8th notes)
            if step % 2 == 0:
                hat_vol = get_vol(position, 55, 75)
                midi.addNote(3, 9, drum_sounds['closed_hat'], beat_time, 0.1, hat_vol)
            
            # Open hi-hats (occasional)
            if step % 8 == 6 and position > 0.3:
                open_hat_vol = get_vol(position, 60, 80)
                midi.addNote(3, 9, drum_sounds['open_hat'], beat_time, 0.2, open_hat_vol)
            
            # Crash at key moments
            if step == 0 and bar % 16 == 0 and position > 0.4:
                crash_vol = get_vol(position, 80, 100)
                midi.addNote(3, 9, drum_sounds['crash'], beat_time, 0.3, crash_vol)
            
            # Rim shots for texture
            if step % 16 == 10 and position > 0.6 and random.random() > 0.6:
                rim_vol = 60
                midi.addNote(3, 9, drum_sounds['rim'], beat_time, 0.1, rim_vol)
            
            # LEAD SYNTH TRACK (Channel 1) - One octave lower as requested
            if position > 0.1:
                current_lead = swimmers_lead if bar % 8 < 4 else swimmers_lead_alt
                
                if current_lead[step] != -999:
                    # One octave lower: using root_note directly instead of +12
                    lead_vol = get_vol(position, 60, 85)
                    midi.addNote(0, 0, root_note + current_lead[step], beat_time, 0.25, lead_vol)
            
            # BASS TRACK (Channel 2)
            if position > 0.05:
                if bass_pattern[step] != -999:
                    bass_vol = get_vol(position, 85, 110)
                    midi.addNote(1, 1, root_note + bass_pattern[step] - 12, beat_time, 0.4, bass_vol)
            
            # Additional melodic elements in later sections
            if position > 0.7 and step % 4 == 2:
                harmony_note = root_note + 7  # Perfect fifth harmony
                harmony_vol = get_vol(position - 0.7, 45, 65)
                midi.addNote(0, 0, harmony_note, beat_time, 0.15, harmony_vol)
    
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")

def generate_swimmers_track():
    """Generate Swimmers DFA remix track"""
    # C minor for that dreamy, melancholic BSS feel
    root_note = 48  # C3
    key_name = 'Cm'
    tempo = 124
    
    filename = f"swimmers{key_name}{tempo}.mid"
    
    create_swimmers_dfa_style(filename, length_minutes=8.0, root_note=root_note)
    
    # Get the full path where file was created
    current_dir = os.getcwd()
    full_path = os.path.join(current_dir, filename)
    
    print(f"File created at: {full_path}")
    print(f"Created Swimmers DFA remix in {key_name} at {tempo} BPM")

if __name__ == "__main__":
    generate_swimmers_track()
    print("\n=== Broken Social Scene - Swimmers (DFA Remix) ===")
    print("Channel 1: Dreamy lead synth (one octave lower) + CC1 (Filter Sweeps)")
    print("Channel 2: Pulsing bassline + CC2 (VCA Ducking)")
    print("Channel 3: Chord stabs")
    print("Channel 10: Drums (6 sounds: kick, snare, closed hat, open hat, crash, rim)")
    print("CC AUTOMATION:")
    print("  - CC1 (Track 1): 1/4 beat filter cutoff sweeps for eurorack")
    print("  - CC2 (Track 2): 1/2 beat VCA ducking for bass pumping effect")
    print("124 BPM - Perfect DFA-style tempo for dancing")