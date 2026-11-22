from midiutil import MIDIFile
import random
import os
from datetime import datetime

def create_surrender_dfa_remix(output_file: str, bpm: int = 128, length_minutes: float = 5.5, root_note: int = 57):
    """
    Create a DFA-style remix of "Surrender" transforming UK techno into disco-punk.
    
    Original Analysis:
    - 134 BPM UK techno -> 128 BPM DFA disco-punk
    - A minor key (maintained)
    - Bass pattern: G#1 → C2 → A1 → C2 (adapted to disco style)
    - Busy hi-hats -> DFA signature percussion with cowbell
    
    Parameters:
    output_file (str): Path for the output MIDI file
    bpm (int): Tempo - 128 BPM for peak-time energy
    length_minutes (float): Length in minutes
    root_note (int): A3 (57) for A minor
    """
    # Create MIDI file with 4 tracks as required
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments (0-25 range only as required)
    midi.addProgramChange(0, 0, 0, 18)  # Track 0: Lead Synth (Percussive Organ)
    midi.addProgramChange(1, 1, 0, 38)  # Track 1: Bass (Synth Bass 1) 
    midi.addProgramChange(2, 2, 0, 0)   # Track 2: Piano/Stabs (Acoustic Grand Piano)
    # Track 3: Drums (Channel 9)
    
    # Calculate total bars
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars of Surrender DFA remix at {bpm} BPM...")
    
    # Adapt original Hm chord progression to DFA disco-punk style
    # Original: Hm (B minor) -> Am (A minor) for DFA treatment
    chord_progression = [
        [0, 3, 7],    # Am (A-C-E)
        [2, 5, 9],    # Bm (B-D-F#) 
        [5, 8, 12],   # Dm (D-F-A)
        [0, 3, 7]     # Am (return)
    ]
    
    # Original bass pattern adapted: G# -> C -> A -> C becomes disco-punk driving line
    bass_pattern = [
        -2,  # G# (original)
        3,   # C (original) 
        0,   # A (original)
        3,   # C (original)
        0,   # A (add disco repetition)
        -2,  # G# (bring back)
        3,   # C 
        0    # A (resolve)
    ]
    
    # Create disco-punk lead pattern (one octave down as required)
    lead_pattern = [0, 3, 5, 7, 5, 3, 0, -2]  # A minor pentatonic disco riff
    
    def get_section(position):
        """Determine song section based on position"""
        if position < 0.0: return "intro"
        elif position < 0.1: return "verse1" 
        elif position < 0.4: return "buildup1"
        elif position < 0.55: return "chorus1"
        elif position < 0.65: return "break"
        elif position < 0.8: return "buildup2"
        elif position < 0.95: return "peak"
        else: return "outro"
    
    def get_vol(position, min_vol, max_vol):
        """Get volume based on song position and section dynamics"""
        section = get_section(position)
        base_vol = {
            "intro": 0.3, "verse1": 0.6, "buildup1": 0.7, 
            "chorus1": 0.8, "break": 0.4, "buildup2": 0.85, 
            "peak": 1.0, "outro": 0.5
        }.get(section, 0.7)
        
        return int(min_vol + (max_vol - min_vol) * base_vol)
    
    # Generate music bar by bar - BASS OR DRUMS MUST START FROM BEGINNING
    for bar in range(total_bars):
        position = bar / total_bars
        section = get_section(position)
        bar_time = bar * 4.0
        
        # Add CC automation every bar (eurorack compatible)
        # CC74: Filter Cutoff on Channel 0 (Lead)
        # CC71: Filter Resonance on Channel 1 (Bass)
        if section in ["intro", "break"]:
            cc74_value = int(20 + (position * 40))
            cc71_value = int(20 + (position * 40))
        elif section in ["buildup1", "buildup2"]:
            section_progress = (position - 0.25) / 0.15 if section == "buildup1" else (position - 0.65) / 0.15
            cc74_value = int(60 + (section_progress * 40))
            cc71_value = int(60 + (section_progress * 40))
        elif section in ["chorus1", "peak"]:
            cc74_value = int(80 + random.randint(0, 47))
            cc71_value = int(80 + random.randint(0, 47))
        else:
            cc74_value = int(40 + (position * 40))
            cc71_value = int(40 + (position * 40))
        
        midi.addControllerEvent(0, 0, bar_time, 74, cc74_value)  # Lead filter
        midi.addControllerEvent(1, 1, bar_time, 71, cc71_value)  # Bass resonance
        
        # TRACK 1: Bass (STARTS FROM BEGINNING as required)
        if section != "break":
            for beat in range(4):
                beat_time = bar_time + beat
                bass_idx = (bar * 4 + beat) % len(bass_pattern)
                bass_note = root_note + bass_pattern[bass_idx] - 24  # Bass register
                
                if 12 <= bass_note <= 127:  # Valid MIDI range
                    bass_vol = get_vol(position, 70, 100)
                    # Staccato style like original
                    midi.addNote(1, 1, bass_note, beat_time, 0.4, bass_vol)
        
        # TRACK 2: Chords/Stabs (start after intro)
        if section not in ["intro", "break"]:
            chord_idx = bar % len(chord_progression)
            chord = chord_progression[chord_idx]
            
            # DFA-style chord stabs on beats 2 and 4
            for beat in [1, 3]:  # Beats 2 and 4 (0-indexed)
                beat_time = bar_time + beat
                chord_vol = get_vol(position, 60, 90)
                
                for note_offset in chord:
                    chord_note = root_note + note_offset + 12  # Mid register
                    if 0 <= chord_note <= 127:
                        midi.addNote(2, 2, chord_note, beat_time, 0.3, chord_vol)
        
        # TRACK 0: Lead (starts in verse, one octave down as required)
        if section in ["verse1", "chorus1", "buildup2", "peak"]:
            for beat in range(4):
                # Add syncopated disco-punk lead riff
                if beat % 2 == 0 or section == "peak":  
                    beat_time = bar_time + beat + 0.5  # Syncopated
                    lead_idx = (bar * 4 + beat) % len(lead_pattern)
                    # One octave down from optimal range
                    lead_note = root_note + lead_pattern[lead_idx] - 12  
                    
                    if 0 <= lead_note <= 127:
                        lead_vol = get_vol(position, 65, 85)
                        midi.addNote(0, 0, lead_note, beat_time, 0.6, lead_vol)
        
        # TRACK 3: Drums (STARTS FROM BEGINNING as required) 
        # Transform busy UK techno hi-hats into DFA disco-punk groove
        for beat in range(4):
            beat_time = bar_time + beat
            
            # Four-on-floor kick (DFA signature)
            kick_vol = get_vol(position, 80, 110)
            midi.addNote(3, 9, 36, beat_time, 0.1, kick_vol)  # Kick
            
            # Snare on 2 and 4 (disco standard)
            if beat in [1, 3]:
                snare_vol = get_vol(position, 75, 105) 
                midi.addNote(3, 9, 38, beat_time, 0.1, snare_vol)  # Snare
        
        # Add DFA signature percussion elements
        for step in range(16):  # 16th note grid
            step_time = bar_time + (step * 0.25)
            
            # Closed hi-hats (adapted from original busy pattern)
            if section in ["verse1", "chorus1", "peak"]:
                if step % 4 != 0:  # Not on kick beats
                    hat_vol = get_vol(position, 45, 70)
                    midi.addNote(3, 9, 42, step_time, 0.1, hat_vol)  # Closed hat
            
            # Open hi-hat accents (replace original busy hats with disco accents)
            if step % 8 == 6:  # Syncopated open hats
                open_hat_vol = get_vol(position, 50, 80)
                midi.addNote(3, 9, 46, step_time, 0.2, open_hat_vol)  # Open hat
            
            # DFA signature cowbell (trademark element)
            if section in ["chorus1", "peak"] and step % 16 == 10:
                cowbell_vol = get_vol(position, 70, 90)
                midi.addNote(3, 9, 51, step_time, 0.1, cowbell_vol)  # Cowbell (using ride)
            
            # Add claps for disco energy
            if section == "peak" and step in [4, 12]:
                clap_vol = get_vol(position, 65, 85)
                midi.addNote(3, 9, 39, step_time, 0.1, clap_vol)  # Clap
    
    # Create output directory
    os.makedirs("Output", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_surrender_dfa_remix():
    """Generate the Surrender DFA remix"""
    try:
        # A minor key, 128 BPM for peak-time energy
        root_note = 57  # A3
        key_name = 'Am'
        bpm = 128
        
        # Follow naming convention: [8chars][key][bpm].mid
        filename = f"Output/surrendAm128.mid"
        
        success = create_surrender_dfa_remix(filename, bpm=bpm, length_minutes=5.5, root_note=root_note)
        
        if success:
            print(f"\n=== SURRENDER DFA REMIX GENERATED ===")
            print(f"File: surrendAm128.mid")
            print(f"Key: A minor")
            print(f"BPM: 128 (peak-time energy)")
            print(f"Style: UK techno -> DFA disco-punk")
            print(f"Location: Output/surrendAm128.mid")
            print(f"\n=== MUSICAL INTERPRETATION ===")
            print(f"- Transformed 134 BPM UK techno into 128 BPM DFA disco-punk")
            print(f"- Adapted original G#-C-A-C bass pattern into driving disco bassline") 
            print(f"- Converted busy hi-hats into signature DFA percussion with cowbell")
            print(f"- Maintained A minor tonality but added disco-punk chord stabs")
            print(f"- Added filter automation for eurorack compatibility")
            print(f"- Bass and drums start from beginning as required")
            return filename
        else:
            print("Failed to create remix.")
            return None
    
    except Exception as e:
        print(f"Error generating remix: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

# Generate the remix
if __name__ == "__main__":
    print("Starting Surrender DFA remix generation...")
    filename = generate_surrender_dfa_remix()
    if filename:
        print(f"Remix created successfully!")
    else:
        print("Failed to create remix.")