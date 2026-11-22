from midiutil import MIDIFile
import random
import os
from datetime import datetime

def create_sister_saviour_dfa_remix(output_file: str, bpm: int = 118, length_minutes: float = 4.4, root_note: int = 50):
    """
    Create a DFA-style remix of The Rapture's "Sister Saviour" based on musical analysis.
    
    Original Analysis:
    - Key: D minor
    - BPM: 117.3 (rounded to 118)
    - Bass: F1, F2, D2 staccato pattern
    - Chords: Km progression (simple)
    - Drums: Rock/Pop backbeat with high complexity
    
    DFA Remix Features:
    - Driving disco-punk bassline starting immediately
    - Signature DFA percussion fills and cowbell
    - Filter automation (CC74/CC71) for eurorack compatibility
    - Extended arrangement with builds and breakdowns
    """
    # Create MIDI file with 4 tracks (format 1 as required)
    midi = MIDIFile(4, file_format=1)
    tempo = bpm
    
    # Initialize all tracks with tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Set instruments (0-25 range only as required)
    midi.addProgramChange(0, 0, 0, 4)     # Track 0: Lead Synth (Electric Piano)
    midi.addProgramChange(1, 1, 0, 8)     # Track 1: Bass (Clav)  
    midi.addProgramChange(2, 2, 0, 0)     # Track 2: Piano/Stabs (Acoustic Grand)
    # Track 3: Drums (Channel 9)
    
    # Calculate total bars
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    print(f"Generating {total_bars} bars at {bpm} BPM in D minor...")
    
    # D minor chord progression based on original analysis
    chord_progression = [
        [0, 3, 7],      # Dm (D, F, A)
        [0, 3, 7],      # Dm 
        [0, 3, 7],      # Dm
        [-2, 1, 5]      # Cm (simple variation)
    ]
    
    # Bass pattern based on original F1, F2, D2 staccato notes
    # Transformed to D minor disco-punk style
    bass_pattern = [
        3, 3, 0, 0, 3, 3, 0, 0,    # F-F-D-D pattern (transposed)
        3, 3, 0, 0, -2, -2, 0, 0   # Add C for variation
    ]
    
    # Lead synth pattern - DFA style adaptation of original energy
    lead_pattern = [
        0, 3, 7, 10, 7, 3, 0, -5,
        0, 3, 7, 10, 12, 10, 7, 3
    ]
    
    # Piano stab pattern - disco-punk rhythmic emphasis
    piano_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 1, 0
    ]
    
    # DFA remix structure
    sections = {
        "intro": (0.0, 0.10),       # Minimal intro
        "build1": (0.10, 0.22),     # First build with bass
        "groove1": (0.22, 0.40),    # Main groove
        "breakdown": (0.40, 0.52),  # Atmospheric breakdown
        "build2": (0.52, 0.65),     # Second build
        "peak": (0.65, 0.85),       # Peak section
        "outro": (0.85, 1.0)        # Fade outro
    }
    
    # Drum kit - only use allowed 6 sounds
    drum_sounds = {
        "kick": 36,
        "snare": 38, 
        "clap": 39,
        "closed_hat": 42,
        "open_hat": 46,
        "ride": 51
    }
    
    def get_section(position):
        for section, (start, end) in sections.items():
            if start <= position < end:
                return section
        return "outro"
    
    def get_vol(position, min_vol, max_vol):
        section = get_section(position)
        if section in ["intro", "breakdown"]:
            return int(min_vol + (position * 20))
        elif section in ["build1", "build2"]:
            return int(min_vol + 30)
        elif section in ["groove1", "peak"]:
            return int(max_vol - 10)
        return min_vol
    
    def safe_vol(vol):
        return max(1, min(127, int(vol)))
    
    # Generate music
    for bar in range(total_bars):
        position = bar / total_bars
        section = get_section(position)
        
        # CC Automation every bar (eurorack compatible)
        bar_time = bar * 4
        
        # CC74: Filter Cutoff on Channel 0 (Lead Synth)
        if section in ["intro", "breakdown"]:
            cc74_value = int(20 + (position * 40))
        elif section in ["build1", "build2"]:
            cc74_value = int(60 + (position * 40))
        elif section in ["groove1", "peak"]:
            cc74_value = int(80 + (position * 47))
        else:
            cc74_value = 60
        
        # CC71: Filter Resonance on Channel 1 (Bass)
        if section in ["intro", "breakdown"]:
            cc71_value = int(20 + (position * 40))
        elif section in ["build1", "build2"]:
            cc71_value = int(60 + (position * 40))
        elif section in ["groove1", "peak"]:
            cc71_value = int(80 + (position * 47))
        else:
            cc71_value = 60
        
        midi.addControllerEvent(0, 0, bar_time, 74, safe_vol(cc74_value))
        midi.addControllerEvent(1, 1, bar_time, 71, safe_vol(cc71_value))
        
        # Generate 16th note patterns
        for step in range(16):
            beat_time = bar * 4 + step / 4.0
            
            # BASS - starts from beginning as required
            if section != "intro" or bar >= 1:  # Bass enters immediately after minimal intro
                bass_idx = step % len(bass_pattern)
                if bass_pattern[bass_idx] != -999:
                    bass_note = root_note + bass_pattern[bass_idx] - 12  # One octave down
                    bass_vol = get_vol(position, 80, 110)
                    if section == "outro":
                        fade_factor = 1.0 - ((position - 0.85) / 0.15)
                        bass_vol = safe_vol(bass_vol * fade_factor)
                    midi.addNote(1, 1, bass_note, beat_time, 0.2, safe_vol(bass_vol))  # Staccato
            
            # DRUMS - starts from beginning as required
            if True:  # Drums always present
                # Kick drum - four-on-the-floor with variations
                if step % 4 == 0:
                    kick_vol = get_vol(position, 100, 120)
                    if section == "outro":
                        fade_factor = 1.0 - ((position - 0.85) / 0.15)
                        kick_vol = safe_vol(kick_vol * fade_factor)
                    midi.addNote(3, 9, drum_sounds["kick"], beat_time, 0.1, safe_vol(kick_vol))
                
                # Snare - backbeat (2 & 4) as per original rock/pop analysis
                if step % 8 == 4:
                    snare_vol = get_vol(position, 90, 110)
                    if section == "outro":
                        fade_factor = 1.0 - ((position - 0.85) / 0.15)
                        snare_vol = safe_vol(snare_vol * fade_factor)
                    midi.addNote(3, 9, drum_sounds["snare"], beat_time, 0.1, safe_vol(snare_vol))
                
                # Hi-hats - busy pattern as per original analysis
                if step % 2 == 0:
                    hat_vol = get_vol(position, 70, 90)
                    if section == "outro":
                        fade_factor = 1.0 - ((position - 0.85) / 0.15)
                        hat_vol = safe_vol(hat_vol * fade_factor)
                    midi.addNote(3, 9, drum_sounds["closed_hat"], beat_time, 0.05, safe_vol(hat_vol))
                
                # Open hat accents
                if section in ["groove1", "peak"] and step % 8 == 6:
                    open_hat_vol = get_vol(position, 80, 100)
                    midi.addNote(3, 9, drum_sounds["open_hat"], beat_time, 0.15, safe_vol(open_hat_vol))
                
                # DFA signature cowbell
                if section in ["groove1", "peak"] and step % 16 == 14:
                    # Use ride as cowbell substitute (within allowed sounds)
                    cowbell_vol = get_vol(position, 85, 105)
                    midi.addNote(3, 9, drum_sounds["ride"], beat_time, 0.1, safe_vol(cowbell_vol))
            
            # LEAD SYNTH - enters after intro
            if section not in ["intro"]:
                if step % 8 < 6:  # Not too busy
                    lead_idx = (step // 2) % len(lead_pattern)
                    lead_note = root_note + lead_pattern[lead_idx] + 12  # One octave up from bass
                    lead_vol = get_vol(position, 60, 85)
                    if section == "outro":
                        fade_factor = 1.0 - ((position - 0.85) / 0.15)
                        lead_vol = safe_vol(lead_vol * fade_factor)
                    midi.addNote(0, 0, lead_note, beat_time, 0.3, safe_vol(lead_vol))
            
            # PIANO STABS - rhythmic emphasis
            if section in ["groove1", "peak"]:
                piano_idx = step % len(piano_pattern)
                if piano_pattern[piano_idx] == 1:
                    chord_idx = bar % len(chord_progression)
                    for note_offset in chord_progression[chord_idx]:
                        piano_note = root_note + note_offset + 24  # Higher octave
                        piano_vol = get_vol(position, 70, 95)
                        midi.addNote(2, 2, piano_note, beat_time, 0.15, safe_vol(piano_vol))
            
            # DFA Percussion fills at section transitions
            if ((section == "build1" and position > 0.20) or 
                (section == "build2" and position > 0.63)) and step >= 12:
                if random.random() < 0.3:  # 30% chance
                    fill_vol = get_vol(position, 80, 100)
                    midi.addNote(3, 9, drum_sounds["clap"], beat_time, 0.1, safe_vol(fill_vol))
    
    # Create output directory
    os.makedirs("Output", exist_ok=True)
    
    print(f"Writing MIDI file to {output_file}...")
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Successfully created: {output_file}")
    return True

def generate_sister_saviour_remix():
    """Generate DFA remix with proper filename format: [8chars][key][bpm].mid"""
    
    try:
        # Original analysis: D minor, 117.3 BPM -> 118 BPM (allowed)
        bpm = 118  # Closest allowed BPM to original 117.3
        root_note = 50  # D3 for D minor
        key_name = 'Dm'
        length_minutes = 4.4  # Match original duration
        
        # Filename format: [8chars][key][bpm].mid
        filename = f"Output/sistersav{key_name}{bpm}.mid"
        
        print("=== THE RAPTURE - SISTER SAVIOUR DFA REMIX ===")
        print(f"Original: D minor, 117.3 BPM, 266 seconds")
        print(f"DFA Remix: D minor, {bpm} BPM")
        print(f"Bass pattern: F-F-D-D (staccato, starts immediately)")
        print(f"Drums: Rock/Pop backbeat (starts immediately)")
        print(f"CC Automation: CC74 (filter) + CC71 (resonance)")
        print(f"Instruments: 0-25 range only")
        print(f"Duration: {length_minutes} minutes")
        
        success = create_sister_saviour_dfa_remix(
            filename, 
            bpm=bpm, 
            length_minutes=length_minutes, 
            root_note=root_note
        )
        
        if success:
            print(f"\n✓ DFA remix created: {filename}")
            print(f"✓ Musical DNA preserved: D minor staccato bass, rock backbeat")
            print(f"✓ DFA elements added: disco-punk drive, filter automation, cowbell")
            print(f"✓ BPM adaptation: 117.3 → 118 (maintains original feel)")
            print(f"✓ Structure: Bass & drums start immediately as required")
            print(f"✓ Eurorack ready: CC74/CC71 automation every bar")
            return filename
        else:
            print("Failed to create remix.")
            return None
    
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

# Generate the remix
if __name__ == "__main__":
    print("Starting Sister Saviour DFA Remix Generator...")
    filename = generate_sister_saviour_remix()
    if filename:
        print(f"Remix generation complete!")
        print(f"File saved to: {filename}")
    else:
        print("Remix generation failed.")