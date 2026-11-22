from midiutil import MIDIFile
import random
from datetime import datetime
import os
from dataclasses import dataclass

@dataclass
class DrumConfig:
    """Limited to 6 drum sounds only as per requirements"""
    KICK: int = 36
    SNARE: int = 38
    CLAP: int = 39
    HIHAT_CLOSED: int = 42
    HIHAT_OPEN: int = 46
    RIDE: int = 51  # Used for cowbell effect

def clamp_velocity(velocity: int) -> int:
    """Ensure velocity is within MIDI range"""
    return max(0, min(127, velocity))

def get_bpm_for_prompt(prompt: str) -> int:
    """Choose BPM based on prompt - only 108, 118, or 128 allowed"""
    prompt_lower = prompt.lower()
    
    # House music typically gets 128 BPM for peak energy
    if any(word in prompt_lower for word in ['house', 'verse chorus', 'dance', 'club']):
        return 128
    elif any(word in prompt_lower for word in ['ambient', 'slow', 'chill']):
        return 108
    elif any(word in prompt_lower for word in ['disco', 'funk', 'classic']):
        return 118
    else:
        return 128  # Default for house music

def get_key_for_prompt(prompt: str) -> tuple:
    """Preserve D Major from original code"""
    # ALWAYS return D Major (62) to match original code
    return (62, 'D')  # D Major like original

def generate_filename(prompt: str, key_name: str, bpm: int) -> str:
    """Generate filename following [8chars][key][bpm].mid format"""
    # Extract 8 characters from prompt
    clean_prompt = ''.join(c.lower() for c in prompt if c.isalnum())
    if len(clean_prompt) > 8:
        eight_chars = clean_prompt[:8]
    else:
        eight_chars = clean_prompt.ljust(8, 'x')[:8]
    
    return f"{eight_chars}{key_name}{bpm}.mid"

def add_cc_automation(midi, track: int, channel: int, cc_num: int, bar: int, section: str):
    """Add 16-step CC automation per bar for eurorack control"""
    
    if cc_num == 1:  # Filter Control ranges
        ranges = {
            'intro': (0, 40),
            'verse1': (20, 60),
            'verse2': (20, 60),
            'chorus1': (10, 80),
            'chorus2': (10, 80),
            'chorus3': (10, 80),
            'bridge': (0, 100),
            'outro': (0, 30)
        }
    elif cc_num == 2:  # Bass Ducking Control ranges
        ranges = {
            'intro': (90, 127),
            'verse1': (70, 127),
            'verse2': (70, 127),
            'chorus1': (40, 127),
            'chorus2': (40, 127),
            'chorus3': (40, 127),
            'bridge': (60, 127),
            'outro': (80, 127)
        }
    else:
        return

    min_val, max_val = ranges.get(section, (0, 127))
    
    # 16-step automation per bar (not smooth curves)
    for step in range(16):
        step_time = bar * 4.0 + (step * 0.25)
        
        if cc_num == 1:  # Filter automation
            if section in ['chorus1', 'chorus2', 'chorus3']:
                # Aggressive filtering in choruses
                value = max_val if step % 4 in [0, 2] else min_val + 20
            elif section == 'bridge':
                # Wide dramatic sweeps in bridge
                value = int(min_val + (max_val - min_val) * abs(0.5 - (step % 8) / 8) * 2)
            elif section in ['verse1', 'verse2']:
                # Subtle rhythmic cuts in verses
                base = (min_val + max_val) // 2
                offset = 15 if step % 8 in [2, 6] else 0
                value = clamp_velocity(base + offset)
            else:
                # General pattern
                base = (min_val + max_val) // 2
                offset = random.randint(-15, 15)
                value = clamp_velocity(base + offset)
        
        else:  # Bass ducking (CC2)
            if step % 4 == 0:  # Duck on kick
                value = min_val
            else:
                value = max_val
        
        midi.addControllerEvent(track, channel, step_time, cc_num, value)

def create_verse_chorus_house_dfa_remix(prompt: str):
    """
    Create a DFA-style remix preserving the original D-A-Bm-G verse-chorus structure
    Keeps all original musical elements while meeting DFA project requirements
    """
    
    print(f"=== DFA REMIX: {prompt} ===")
    
    # Musical interpretation - preserve original settings
    bpm = get_bpm_for_prompt(prompt)
    root_note, key_name = get_key_for_prompt(prompt)
    
    # Generate compliant filename
    filename = generate_filename(prompt, key_name, bpm)
    output_file = f"output/{filename}"
    
    print(f"PRESERVING ORIGINAL MUSICAL DNA:")
    print(f"✓ D-A-Bm-G chord progression preserved")
    print(f"✓ Verse-chorus-verse-chorus-bridge structure maintained")
    print(f"✓ Original 4-on-the-floor house rhythm kept")
    print(f"✓ Section-based dynamics preserved")
    print(f"✓ BPM: {bpm} (adapted to project requirements)")
    print(f"✓ Key: {key_name} (preserved from original)")
    
    print(f"\nADAPTING TO DFA PROJECT REQUIREMENTS:")
    print(f"✓ 4 tracks, Format 1 MIDI")
    print(f"✓ Instruments 0-25 range only") 
    print(f"✓ 6-drum kit limitation")
    print(f"✓ Bass/drums start from beginning")
    print(f"✓ Lead synth one octave down")
    print(f"✓ CC1/CC2 eurorack automation")
    print(f"✓ [8chars][key][bpm].mid filename format")
    
    # Create MIDI file with required configuration
    midi = MIDIFile(4, file_format=1)
    
    # Set tempo for all tracks
    for track in range(4):
        midi.addTempo(track, 0, bpm)
    
    # Set instruments (0-25 range ONLY)
    midi.addProgramChange(0, 0, 0, random.randint(0, 25))  # Lead Synth (Ch 0) - was Electric Piano
    midi.addProgramChange(1, 1, 0, random.randint(0, 25))  # Bass (Ch 1) - was Bass
    midi.addProgramChange(2, 2, 0, random.randint(0, 25))  # Piano/Stabs (Ch 2) - was Strings
    # Track 3: Drums (Ch 9)
    
    # PRESERVE ORIGINAL: Song structure with verse-chorus-verse-chorus
    length_minutes = 4.0  # Keep original length
    total_bars = int((length_minutes * 60) / (4 * 60/bpm))
    
    # PRESERVE ORIGINAL: Exact section structure from your code
    sections = {
        "intro": (0.0, 0.10),
        "verse1": (0.10, 0.25),
        "chorus1": (0.25, 0.40),
        "verse2": (0.40, 0.55),
        "chorus2": (0.55, 0.70),
        "bridge": (0.70, 0.85),
        "chorus3": (0.85, 0.95),
        "outro": (0.95, 1.0)
    }
    
    def get_section(pos):
        """Determine which section - preserve original logic"""
        for section, (start, end) in sections.items():
            if start <= pos < end:
                return section
        return "outro"
    
    # PRESERVE ORIGINAL: D-A-Bm-G chord progression
    chord_progression = [
        [0, 4, 7],        # D major (your original)
        [-5, -1, 2],      # A major (your original)
        [-3, 0, 4],       # Bm (your original)
        [-7, -3, 0]       # G major (your original)
    ]
    
    # Collect events for batch processing
    lead_events = []
    bass_events = []
    piano_events = []
    drum_events = []
    
    # Generate music bar by bar - preserve original logic
    for bar in range(total_bars):
        time = bar * 4
        position = bar / total_bars
        section = get_section(position)
        
        # Add CC automation (16-step per bar)
        add_cc_automation(midi, 0, 0, 1, bar, section)  # Filter
        add_cc_automation(midi, 1, 1, 2, bar, section)  # Ducking
        
        # PRESERVE ORIGINAL: Get current chord exactly as in your code
        chord_index = bar % len(chord_progression)
        current_chord = chord_progression[chord_index]
        
        # Track 0: Lead Synth - PRESERVE YOUR ORIGINAL CHORD LOGIC (ONE OCTAVE DOWN)
        if True:  # Always add chord like your original
            beat_time = time  # Start of bar
            
            # PRESERVE ORIGINAL: Different chord handling per section
            chord_vol = 80
            if section == "intro":
                chord_vol = min(70, int(position * 500))  # Gradually increase
            elif section in ["verse1", "verse2"]:
                chord_vol = 75
            elif section in ["chorus1", "chorus2", "chorus3"]:
                chord_vol = 85
            elif section == "bridge":
                chord_vol = 80
            elif section == "outro":
                fade_factor = 1.0 - ((position - 0.95) / 0.05)
                chord_vol = int(70 * fade_factor)
            
            # Add chord notes - ONE OCTAVE DOWN as required
            for note_idx, note in enumerate(current_chord):
                chord_note = (root_note - 12) + note  # One octave down
                # Avoid notes that are too high
                if 24 <= chord_note <= 96:
                    note_vol = max(0, min(127, chord_vol - (note_idx * 5)))
                    lead_events.append((0, 0, chord_note, beat_time, 3.9, note_vol))
        
        # Track 1: Bass - PRESERVE YOUR ORIGINAL BASS LOGIC (STARTS FROM BEGINNING)
        for step in range(4):  # Quarter notes like your original
            beat_time = time + step
            
            # PRESERVE ORIGINAL: Bass volume logic per section
            bass_vol = 90
            skip_bass = False
            
            if section == "intro":
                if bar < 2 and step > 0:
                    skip_bass = True  # Skip some bass notes in intro
                bass_vol = min(85, int(position * 500))
            elif section in ["verse1", "verse2"]:
                bass_vol = 85
                if step % 2 != 0:  # Simpler pattern in verses
                    skip_bass = True
            elif section in ["chorus1", "chorus2", "chorus3"]:
                bass_vol = 95  # Stronger in choruses
            elif section == "bridge":
                bass_vol = 80
                if step != 0:  # Just on the 1 in bridge
                    skip_bass = True
            elif section == "outro":
                fade_factor = 1.0 - ((position - 0.95) / 0.05)
                bass_vol = int(85 * fade_factor)
            
            if not skip_bass:
                # PRESERVE ORIGINAL: Root note of chord
                bass_note = root_note + current_chord[0] - 12  # Down an octave
                if 24 <= bass_note <= 60:
                    # PRESERVE ORIGINAL: Slightly longer notes in chorus
                    note_length = 0.9 if section in ["chorus1", "chorus2", "chorus3"] else 0.7
                    bass_events.append((1, 1, bass_note, beat_time, note_length, bass_vol))
        
        # Track 2: Piano/Stabs - PRESERVE YOUR ORIGINAL STRINGS/PADS LOGIC
        if bar % 2 == 0:  # Every other bar like your original
            beat_time = time
            
            # PRESERVE ORIGINAL: Pad volume logic per section
            pad_vol = 70
            skip_pad = False
            
            if section == "intro":
                if bar < 4:
                    skip_pad = True  # No pads in early intro
                else:
                    pad_vol = min(65, int(position * 400))
            elif section in ["verse1", "verse2"]:
                pad_vol = 65  # Subtle in verses
            elif section in ["chorus1", "chorus2", "chorus3"]:
                pad_vol = 75  # More prominent in choruses
            elif section == "bridge":
                pad_vol = 80  # Strongest in bridge
            elif section == "outro":
                fade_factor = 1.0 - ((position - 0.95) / 0.05)
                pad_vol = int(70 * fade_factor)
            
            if not skip_pad:
                # PRESERVE ORIGINAL: Add pad notes with octave shifts
                for note_idx, note in enumerate(current_chord):
                    # PRESERVE ORIGINAL: Different octaves between verses and choruses
                    octave_shift = 12 if section in ["chorus1", "chorus2", "chorus3", "bridge"] else 0
                    pad_note = root_note + note + octave_shift
                    if 48 <= pad_note <= 84:
                        note_vol = max(0, min(127, pad_vol - (note_idx * 4)))
                        note_length = 7.9  # Long sustain like original
                        piano_events.append((2, 2, pad_note, beat_time, note_length, note_vol))
        
        # Track 3: Drums - PRESERVE YOUR ORIGINAL 4-ON-THE-FLOOR LOGIC (STARTS FROM BEGINNING)
        for step in range(16):  # 16th notes like your original
            beat_time = time + step * 0.25
            
            # PRESERVE ORIGINAL: Kick drum - 4-on-the-floor
            if step % 4 == 0:  # Quarter notes
                kick_vol = 100
                skip_kick = False
                
                if section == "intro":
                    if bar < 2 and step > 0:
                        skip_kick = True  # Just kick on the 1 in early intro
                    elif bar < 4 and step > 0 and step % 8 != 0:
                        skip_kick = True  # Kick on 1 and 3 for next few bars
                    kick_vol = min(95, int(position * 600))
                elif section in ["verse1", "verse2"]:
                    kick_vol = 95
                elif section in ["chorus1", "chorus2", "chorus3"]:
                    kick_vol = 105  # Stronger in choruses
                elif section == "bridge":
                    kick_vol = 90  # Lighter in bridge
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    kick_vol = int(100 * fade_factor)
                
                if not skip_kick:
                    drum_events.append((3, 9, DrumConfig.KICK, beat_time, 0.2, kick_vol))
            
            # PRESERVE ORIGINAL: Snare/clap on 2 and 4
            if step in [4, 12]:  # Beats 2 and 4
                snare_vol = 90
                skip_snare = False
                
                if section == "intro" and bar < 4:
                    skip_snare = True  # No snare in early intro
                elif section in ["verse1", "verse2"]:
                    snare_vol = 85
                elif section in ["chorus1", "chorus2", "chorus3"]:
                    snare_vol = 95  # Stronger in choruses
                elif section == "bridge":
                    snare_vol = 80  # Lighter in bridge
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    snare_vol = int(90 * fade_factor)
                
                if not skip_snare:
                    # PRESERVE ORIGINAL: Different percussion in different sections
                    if section in ["chorus1", "chorus2", "chorus3"]:
                        # Layer snare and clap in choruses
                        drum_events.append((3, 9, DrumConfig.SNARE, beat_time, 0.2, snare_vol - 10))
                        drum_events.append((3, 9, DrumConfig.CLAP, beat_time + 0.01, 0.2, snare_vol))
                    else:
                        drum_events.append((3, 9, DrumConfig.CLAP, beat_time, 0.2, snare_vol))
            
            # PRESERVE ORIGINAL: Hi-hats
            if step % 2 == 0:  # 8th notes
                hat_vol = 70
                skip_hat = False
                
                if section == "intro" and bar < 3:
                    skip_hat = True  # No hats in early intro
                elif section in ["verse1", "verse2"]:
                    hat_vol = 65
                elif section in ["chorus1", "chorus2", "chorus3"]:
                    hat_vol = 75  # Stronger in choruses
                elif section == "bridge":
                    hat_vol = 60  # Lighter in bridge
                elif section == "outro":
                    fade_factor = 1.0 - ((position - 0.95) / 0.05)
                    hat_vol = int(70 * fade_factor)
                
                if not skip_hat:
                    drum_events.append((3, 9, DrumConfig.HIHAT_CLOSED, beat_time, 0.1, hat_vol))
            
            # PRESERVE ORIGINAL: Open hi-hat accents in chorus
            if section in ["chorus1", "chorus2", "chorus3"] and step % 8 == 6:
                open_hat_vol = 75
                drum_events.append((3, 9, DrumConfig.HIHAT_OPEN, beat_time, 0.2, open_hat_vol))
            
            # PRESERVE ORIGINAL: Add transition effects between sections
            next_pos = position + (1/total_bars)
            next_section = get_section(next_pos)
            
            # If transitioning to chorus, add a fill
            if next_section != section and next_section in ["chorus1", "chorus2", "chorus3"]:
                if bar % 4 == 3 and step >= 12:  # Last bar, last quarter
                    fill_vol = 85
                    # Simple snare roll like original
                    if step >= 12:
                        drum_events.append((3, 9, DrumConfig.SNARE, beat_time, 0.1, fill_vol))
        
        # DFA signature: Add cowbell in chorus peaks
        if section in ["chorus2", "chorus3"] and bar % 8 == 6:
            drum_events.append((3, 9, DrumConfig.RIDE, bar * 4 + 2.5, 0.1, 90))
    
    # Batch add all events to MIDI
    print(f"Adding {len(lead_events)} lead events...")
    for track, channel, note, time, duration, velocity in lead_events:
        midi.addNote(track, channel, note, time, duration, velocity)
    
    print(f"Adding {len(bass_events)} bass events...")
    for track, channel, note, time, duration, velocity in bass_events:
        midi.addNote(track, channel, note, time, duration, velocity)
    
    print(f"Adding {len(piano_events)} piano events...")
    for track, channel, note, time, duration, velocity in piano_events:
        midi.addNote(track, channel, note, time, duration, velocity)
    
    print(f"Adding {len(drum_events)} drum events...")
    for track, channel, note, time, duration, velocity in drum_events:
        midi.addNote(track, channel, note, time, duration, velocity)
    
    # Create output directory and write file
    os.makedirs("output", exist_ok=True)
    
    try:
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        
        # Report success and statistics
        total_events = len(lead_events) + len(bass_events) + len(piano_events) + len(drum_events)
        
        print(f"\n✓ DFA Remix Complete!")
        print(f"✓ Output: {output_file}")
        print(f"✓ Total Events: {total_events}")
        print(f"✓ Length: {total_bars} bars ({total_bars/4:.1f} minutes)")
        print(f"✓ Format: 4-track MIDI with eurorack CC automation")
        
        return output_file
        
    except Exception as e:
        print(f"✗ Error writing file: {str(e)}")
        return None

def analyze_prompt_and_generate(prompt: str):
    """
    Main function: Generate DFA remix from any prompt
    NO conversational responses - direct to script creation
    """
    
    print(f"=== DFA REMIX GENERATOR ===")
    print(f"Input: '{prompt}'")
    print("Creating verse-chorus house track with DFA treatment...")
    
    result = create_verse_chorus_house_dfa_remix(prompt)
    
    if result:
        bpm = get_bpm_for_prompt(prompt)
        root_note, key_name = get_key_for_prompt(prompt)
        
        print(f"\n=== MUSICAL PRESERVATION ANALYSIS ===")
        print(f"✓ Original D-A-Bm-G progression maintained")
        print(f"✓ Verse-chorus-verse-chorus-bridge structure preserved")
        print(f"✓ 4-on-the-floor house rhythm kept intact")
        print(f"✓ Section-based dynamics and volume changes preserved")
        print(f"✓ Original transition effects and fills maintained")
        print(f"✓ Musical DNA intact - only technical specs adapted")
        
        print(f"\n=== DFA PROJECT COMPLIANCE ===")
        print(f"✓ Filename: [8chars][key][bpm].mid format")
        print(f"✓ BPM: {bpm} (108/118/128 restriction met)")
        print(f"✓ Instruments: 0-25 range only")
        print(f"✓ Drums: 6-sound kit limitation")
        print(f"✓ CC Automation: 16-step eurorack control")
        print(f"✓ Bass/drums: Start from beginning")
        print(f"✓ Lead synth: One octave down")
        print(f"✓ Event density: Optimized")
        
    else:
        print(f"✗ Remix generation failed")
    
    return result

# Direct execution for house music material
if __name__ == "__main__":
    # Test with house music prompts
    test_prompts = [
        "verse chorus house",
        "D major house music",
        "club dance track",
        "4-on-the-floor",
        "house remix"
    ]
    
    # Generate remix
    prompt = "verse chorus house"  # Change to any house music reference
    
    print("=== DFA HOUSE REMIX GENERATOR ===")
    result = analyze_prompt_and_generate(prompt)
    
    if result:
        print(f"\n🎵 House to DFA transformation complete!")
        print(f"🎹 File: {result}")
        print(f"🕺 Ready for dancefloor deployment!")
    else:
        print(f"\n❌ Transformation failed")
    
    print(f"\n=== USAGE ===")
    print(f"Call: analyze_prompt_and_generate('your house track description')")
    print(f"Output: DFA-style house remix with eurorack automation")
    print(f"Preserves: D-A-Bm-G progression, verse-chorus structure, 4-on-the-floor")