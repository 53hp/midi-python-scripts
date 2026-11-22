from midiutil import MIDIFile
import random
import os
import math

def create_your_love_dfa_remix(output_file: str, bpm: int = 118, length_minutes: float = 6.0, root_note: int = 49):
    """
    Create a DFA-style remix of "Your Love" based on the Jody Wisternoff & James Grant remix analysis.
    
    Transforms UK Garage/Breakbeat elements into DFA disco-punk style:
    - Ab major key preserved
    - Staccato bass pattern adapted to disco-funk
    - Simple melody expanded with DFA characteristics
    - Complex breakbeat simplified to four-on-the-floor with DFA fills
    
    Parameters:
    output_file (str): Path for output MIDI file
    bpm (int): Tempo - 118 BPM for classic DFA house feel
    length_minutes (float): Track length in minutes
    root_note (int): Root note (49 = C#3, extracted from bass analysis)
    """
    
    # Create MIDI file with 4 tracks as specified
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments (0-25 range as required)
    midi.addProgramChange(0, 0, 0, 4)     # Track 0: Electric Piano (Lead Synth) - Channel 0
    midi.addProgramChange(1, 1, 0, 34)    # Track 1: Electric Bass (Channel 1) 
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Acoustic Piano (Piano/Stabs) - Channel 2
    # Track 3: Drums on Channel 9
    
    # Calculate total bars
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars at {bpm} BPM...")
    
    # Chord progression adapted from Ab major analysis
    # Using C# as bass root, building Ab major chords
    chord_progression = [
        [56, 60, 63],  # Ab major (Ab3, C4, Eb4)
        [54, 58, 61],  # F minor (F3, Ab3, C4)
        [51, 56, 60],  # Db major (Db3, Ab3, C4)
        [56, 61, 63],  # Ab major/Eb (Ab3, C4, Eb4)
    ]
    
    # Bass pattern based on analysis - staccato C#2 pattern
    bass_pattern = [49, 49, 49, 56]  # C#3 pattern (transposed up from C#2)
    
    # Lead melody based on analysis: C4 → A#3 → G#3
    lead_melody = [60, 58, 56]  # C4, Bb3, Ab3 (adapted to Ab major)
    
    # Helper function for dynamic volume based on song position
    def get_vol(position, min_vol, max_vol):
        return int(min_vol + (max_vol - min_vol) * position)
    
    # Helper function to determine section
    def get_section(position):
        if position < 0.15:
            return "intro"
        elif position < 0.35:
            return "buildup1"
        elif position < 0.55:
            return "groove1"
        elif position < 0.65:
            return "breakdown"
        elif position < 0.85:
            return "groove2"
        else:
            return "peak"
    
    # Process each bar
    for bar in range(total_bars):
        position = bar / total_bars
        section = get_section(position)
        
        # CC Automation (Eurorack compatible) - every 4 beats as required
        time = bar * 4
        if section in ["intro", "breakdown"]:
            cc74_value = int(20 + (position * 40))
            cc71_value = int(20 + (position * 40))
        elif section == "buildup1":
            cc74_value = int(60 + (position * 40))
            cc71_value = int(60 + (position * 40))
        else:  # groove1, groove2, peak
            cc74_value = int(80 + (position * 47))
            cc71_value = int(80 + (position * 47))
        
        midi.addControllerEvent(0, 0, time, 74, cc74_value)  # Filter Cutoff on Lead
        midi.addControllerEvent(1, 1, time, 71, cc71_value)  # Filter Resonance on Bass
        
        # Generate DFA-style random fills for drums
        fills = []
        if section in ["groove1", "groove2", "peak"] and random.random() > 0.7:
            fill_time = bar * 4 + random.choice([2.5, 3.5])
            fill_note = random.choice([38, 39, 42])  # snare, clap, closed hat
            fill_vol = get_vol(position, 60, 95)
            fills.append((fill_time, fill_note, 0.1, fill_vol))
        
        # 16th note grid processing (16 steps per bar)
        for step in range(16):
            beat_time = bar * 4 + step * 0.25
            sixteenth_pos = step % 16
            
            # DRUMS (Track 3, Channel 9) - Start from beginning as required
            # Four-on-the-floor kick (adapted from complex breakbeat)
            if step % 4 == 0:
                kick_vol = get_vol(position, 85, 110)
                midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
            
            # Snare on 2 and 4 (DFA style)
            if step == 4 or step == 12:
                snare_vol = get_vol(position, 75, 100)
                midi.addNote(3, 9, 38, beat_time, 0.1, snare_vol)
            
            # Hi-hats adapted from "busy" UK Garage pattern to DFA style
            if section in ["buildup1", "groove1", "groove2", "peak"]:
                if step % 2 == 1:  # Offbeat hats
                    hat_vol = get_vol(position, 55, 75)
                    midi.addNote(3, 9, 42, beat_time, 0.05, hat_vol)
                
                # Open hat for accent
                if step == 6 or step == 14:
                    open_hat_vol = get_vol(position, 60, 80)
                    midi.addNote(3, 9, 46, beat_time, 0.1, open_hat_vol)
            
            # BASS (Track 1, Channel 1) - Staccato pattern from analysis
            if section != "intro":  # Start bass after intro
                if step % 4 == 0 or step % 4 == 2:  # On 1 and 3
                    bass_idx = (step // 4) % len(bass_pattern)
                    bass_note = bass_pattern[bass_idx]
                    bass_vol = get_vol(position, 80, 105)
                    # Staccato style as analyzed (short duration)
                    midi.addNote(1, 1, bass_note, beat_time, 0.3, bass_vol)
                
                # Add DFA-style bass stabs
                if section in ["groove2", "peak"] and step % 8 == 6:
                    stab_note = bass_note + 12  # Octave up
                    stab_vol = get_vol(position, 70, 90)
                    midi.addNote(1, 1, stab_note, beat_time, 0.1, stab_vol)
            
            # CHORDS (Track 2, Channel 2) - Piano stabs
            if section in ["groove1", "groove2", "peak"]:
                if step == 4 or step == 12:  # On snare hits
                    chord_idx = (bar // 4) % len(chord_progression)
                    chord = chord_progression[chord_idx]
                    chord_vol = get_vol(position, 65, 85)
                    
                    for note in chord:
                        midi.addNote(2, 2, note, beat_time, 0.2, chord_vol)
            
            # LEAD SYNTH (Track 0, Channel 0) - One octave down as required
            # Based on analyzed melody: C4 → A#3 → G#3
            if section in ["buildup1", "groove1", "groove2", "peak"]:
                if step % 8 == 0:  # Every half bar
                    melody_idx = (step // 8 + bar // 2) % len(lead_melody)
                    # One octave down from optimal range (subtract 12)
                    lead_note = lead_melody[melody_idx] - 12
                    
                    if 0 <= lead_note <= 127:
                        lead_vol = get_vol(position, 70, 90)
                        midi.addNote(0, 0, lead_note, beat_time, 1.5, lead_vol)
            
            # DFA signature elements
            if section in ["groove1", "groove2", "peak"]:
                # Cowbell accent (DFA trademark)
                if section == "groove2" and step % 16 == 14:
                    cowbell_vol = get_vol(position, 75, 95)
                    midi.addNote(3, 9, 51, beat_time, 0.1, cowbell_vol)  # Using ride as cowbell
                
                # Clap accent for disco funk feel
                if step % 8 == 6:
                    clap_vol = get_vol(position, 60, 80)
                    midi.addNote(3, 9, 39, beat_time, 0.1, clap_vol)
        
        # Add random fills
        for fill_time, note, length, vol in fills:
            midi.addNote(3, 9, note, fill_time, length, vol)
    
    # Create output directory
    os.makedirs("Output", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    # Write the MIDI file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_your_love_dfa_remix():
    """Generate Your Love DFA remix with proper naming convention"""
    
    try:
        # Analysis shows Ab major key, 123 BPM original
        # Converting to DFA style: 118 BPM for classic house feel
        bpm = 118
        key_name = 'Ab'
        
        # 8-char name + key + BPM format as required
        filename = f"Output/yourlovAb118.mid"
        
        # Use C# as root note (from bass analysis)
        root_note = 49  # C#3
        
        success = create_your_love_dfa_remix(
            filename, 
            bpm=bpm, 
            length_minutes=5.5, 
            root_note=root_note
        )
        
        if success:
            print(f"\n=== YOUR LOVE DFA REMIX CREATED ===")
            print(f"File: {filename}")
            print(f"Key: {key_name} major")
            print(f"BPM: {bpm}")
            print(f"Style: DFA remix of UK Garage original")
            print(f"Length: 5.5 minutes")
            print(f"\nMusical Interpretation:")
            print("- Preserved Ab major harmonic content from original")
            print("- Transformed staccato C#2 bass into disco-funk bassline")
            print("- Simplified breakbeat to four-on-the-floor with DFA fills")
            print("- Added signature cowbell and clap accents")
            print("- Applied DFA-style filter automation")
            print("- Lead melody one octave down as specified")
            return filename
        else:
            print("Failed to create remix.")
            return None
    
    except Exception as e:
        print(f"Error in generate_remix: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

# Generate the remix
if __name__ == "__main__":
    print("Starting Your Love DFA-style remix generation...")
    filename = generate_your_love_dfa_remix()
    if filename:
        print(f"\nRemix successfully created: {filename}")
    else:
        print("Failed to create remix.")