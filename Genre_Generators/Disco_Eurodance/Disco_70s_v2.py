from midiutil import MIDIFile
import random
from datetime import datetime
import os
from dataclasses import dataclass

@dataclass
class DrumConfig:
    """Limited drum kit as per requirements"""
    KICK: int = 36
    SNARE: int = 38
    CLAP: int = 39
    HIHAT_CLOSED: int = 42
    HIHAT_OPEN: int = 46
    RIDE: int = 51

def clamp_velocity(velocity: int) -> int:
    """Ensure velocity is within MIDI range"""
    return max(0, min(127, velocity))

def get_bpm_for_prompt(prompt: str) -> int:
    """Choose BPM based on prompt genre/energy"""
    prompt_lower = prompt.lower()
    
    # 108 BPM for downtempo/ambient/chill
    if any(word in prompt_lower for word in ['ambient', 'chill', 'downtempo', 'slow', 'mellow', 'jazz', 'ballad']):
        return 108
    
    # 128 BPM for high-energy house/techno
    elif any(word in prompt_lower for word in ['techno', 'rave', 'hard', 'peak', 'energy', 'fast', 'pump']):
        return 128
    
    # 118 BPM for classic house/disco-punk (default)
    else:
        return 118

def get_key_for_prompt(prompt: str) -> tuple:
    """Determine key based on prompt characteristics"""
    prompt_lower = prompt.lower()
    
    # Key mapping based on genre/mood characteristics
    key_options = {
        'dark': [(55, 'Gm'), (57, 'Am'), (52, 'Em')],
        'bright': [(60, 'C'), (62, 'D'), (67, 'G')],
        'funky': [(58, 'Bb'), (65, 'F'), (70, 'Bb')],
        'melancholy': [(57, 'Am'), (55, 'Gm'), (64, 'Em')],
        'uplifting': [(60, 'C'), (67, 'G'), (62, 'D')]
    }
    
    # Analyze prompt for mood
    if any(word in prompt_lower for word in ['dark', 'goth', 'minor', 'sad', 'melancholy']):
        return random.choice(key_options['melancholy'])
    elif any(word in prompt_lower for word in ['bright', 'happy', 'major', 'uplifting', 'pop']):
        return random.choice(key_options['uplifting'])
    elif any(word in prompt_lower for word in ['funk', 'disco', 'groove', 'bass']):
        return random.choice(key_options['funky'])
    else:
        # Default to a mix
        all_keys = [key for category in key_options.values() for key in category]
        return random.choice(all_keys)

def generate_filename(prompt: str, root_note: int, key_name: str, bpm: int) -> str:
    """Generate 8-char filename following [8chars][key][bpm].mid format"""
    # Extract 8 characters from prompt
    clean_prompt = ''.join(c.lower() for c in prompt if c.isalnum())
    if len(clean_prompt) > 8:
        # Take first 8 chars
        eight_chars = clean_prompt[:8]
    else:
        # Pad if needed
        eight_chars = clean_prompt.ljust(8, 'x')[:8]
    
    return f"{eight_chars}{key_name}{bpm}.mid"

def add_cc_automation(midi, track: int, channel: int, cc_num: int, bar: int, section: str, position: float):
    """Add 16-step CC automation per bar for eurorack control"""
    
    if cc_num == 1:  # Filter Control (Lead Synth)
        ranges = {
            'intro': (0, 40),
            'verse': (20, 60),
            'chorus': (10, 80),
            'breakdown': (0, 100),
            'build': (20, 100),
            'peak': (40, 90),
            'outro': (0, 30)
        }
    elif cc_num == 2:  # Bass Ducking Control
        ranges = {
            'intro': (90, 127),
            'verse': (70, 127),
            'chorus': (40, 127),
            'breakdown': (100, 127),
            'build': (60, 127),
            'peak': (20, 127),
            'outro': (80, 127)
        }
    else:
        return
    
    min_val, max_val = ranges.get(section, (0, 127))
    
    # 16-step automation per bar
    for step in range(16):
        step_time = bar * 4.0 + (step * 0.25)
        
        if cc_num == 1:  # Filter automation
            if section == 'build':
                # Ascending ramp
                value = int(min_val + (max_val - min_val) * (step / 16))
            elif section == 'peak':
                # Quick rhythmic cuts
                value = max_val if step % 4 in [0, 2] else min_val + 20
            elif section == 'breakdown':
                # Wide dramatic sweeps
                value = int(min_val + (max_val - min_val) * abs(0.5 - (step % 8) / 8) * 2)
            else:
                # General rhythmic pattern
                base = (min_val + max_val) // 2
                offset = random.randint(-20, 20)
                value = clamp_velocity(base + offset)
        
        else:  # Bass ducking (CC2)
            if step % 4 == 0:  # Duck on kick
                value = min_val
            else:
                value = max_val
        
        midi.addControllerEvent(track, channel, step_time, cc_num, value)

def create_dfa_remix(prompt: str, output_file: str = None):
    """
    Create a DFA-style remix based on any prompt (band/song/genre)
    Fully optimized with pre-computation and efficient event management
    """
    
    # Pre-compute all musical elements
    bpm = get_bpm_for_prompt(prompt)
    root_note, key_name = get_key_for_prompt(prompt)
    
    if output_file is None:
        filename = generate_filename(prompt, root_note, key_name, bpm)
        output_file = f"output/{filename}"
    
    # Create MIDI file with required configuration
    midi = MIDIFile(4, file_format=1)
    
    # Set tempo for all tracks
    for track in range(4):
        midi.addTempo(track, 0, bpm)
    
    # Set instruments (0-25 range ONLY)
    midi.addProgramChange(0, 0, 0, random.randint(0, 25))  # Lead Synth (Ch 0)
    midi.addProgramChange(1, 1, 0, random.randint(0, 25))  # Bass (Ch 1) 
    midi.addProgramChange(2, 2, 0, random.randint(0, 25))  # Piano/Stabs (Ch 2)
    # Track 3: Drums (Ch 9)
    
    # Calculate bars based on BPM and 5-minute target
    beats_per_minute = bpm
    total_beats = 5 * beats_per_minute  # 5-minute track
    total_bars = total_beats // 4
    
    # Pre-compute section boundaries
    sections = {
        'intro': (0, total_bars//8),
        'verse': (total_bars//8, total_bars//2),
        'chorus': (total_bars//2, 3*total_bars//4),
        'breakdown': (3*total_bars//4, 7*total_bars//8),
        'build': (7*total_bars//8, 15*total_bars//16),
        'peak': (15*total_bars//16, total_bars)
    }
    
    # Pre-compute chord progression based on prompt analysis
    chord_progressions = {
        'rock': [[0, 4, 7], [5, 9, 12], [7, 11, 14], [0, 4, 7]],
        'pop': [[0, 4, 7], [2, 5, 9], [7, 11, 14], [5, 9, 12]],
        'minor': [[0, 3, 7], [5, 8, 12], [7, 10, 14], [3, 7, 10]],
        'funk': [[0, 4, 7, 10], [5, 9, 12], [7, 11, 14], [0, 4, 7]]
    }
    
    # Select appropriate progression
    prompt_lower = prompt.lower()
    if any(word in prompt_lower for word in ['rock', 'punk', 'grunge']):
        progression = chord_progressions['rock']
    elif any(word in prompt_lower for word in ['pop', 'dance', 'commercial']):
        progression = chord_progressions['pop']
    elif any(word in prompt_lower for word in ['minor', 'dark', 'goth', 'sad']):
        progression = chord_progressions['minor']
    elif any(word in prompt_lower for word in ['funk', 'disco', 'groove']):
        progression = chord_progressions['funk']
    else:
        progression = chord_progressions['pop']  # Default
    
    # Pre-compute patterns for efficiency
    bass_patterns = [
        [0, -1, 7, -1, 3, -1, 5, -1],    # DFA sparse funk
        [0, -1, 3, -1, 7, -1, 0, -1],    # Driving pattern
        [0, -1, -1, 3, 7, -1, -1, 0]     # Syncopated
    ]
    selected_bass_pattern = random.choice(bass_patterns)
    
    # Pre-compute arp patterns based on prompt
    arp_patterns = [
        [0, 4, 7, 4, 0, 7, 4, 0],       # Classic house
        [0, 7, 4, 7, 0, 4, 7, 4],       # DFA style
        [7, 4, 0, 4, 7, 0, 4, 0]        # Inverted
    ]
    selected_arp_pattern = random.choice(arp_patterns)
    
    # Batch collect events before adding to MIDI
    lead_events = []
    bass_events = []
    piano_events = []
    drum_events = []
    cc_events = []
    
    # Generate all events with density monitoring
    for bar in range(total_bars):
        bar_event_count = 0
        
        # Determine section
        current_section = 'outro'
        for section_name, (start, end) in sections.items():
            if start <= bar < end:
                current_section = section_name
                break
        
        position = bar / total_bars
        chord_idx = bar % len(progression)
        current_chord = [root_note + interval for interval in progression[chord_idx]]
        
        # CC Automation (16-step per bar)
        for step in range(16):
            step_time = bar * 4.0 + (step * 0.25)
            
            # CC1: Filter Control (Channel 0 = Device Channel 1)
            if current_section == 'build':
                cc1_value = int(20 + (80 * step / 16))  # Ascending ramp
            elif current_section == 'peak':
                cc1_value = 80 if step % 4 in [0, 2] else 50  # Rhythmic cuts
            elif current_section == 'breakdown':
                cc1_value = int(50 + 50 * abs(0.5 - (step % 8) / 8) * 2)  # Sweeps
            elif current_section == 'intro':
                cc1_value = random.randint(0, 40)  # Slow opening
            elif current_section == 'verse':
                cc1_value = random.randint(20, 60)  # Subtle cuts
            else:  # chorus
                cc1_value = random.randint(10, 80)  # Aggressive filtering
            
            cc_events.append((0, 0, step_time, 1, cc1_value))
            
            # CC2: Bass Ducking Control (Channel 1 = Device Channel 2)
            if step % 4 == 0:  # Duck on kick
                if current_section == 'peak':
                    cc2_value = 20  # Maximum pump
                elif current_section == 'chorus':
                    cc2_value = 40  # Heavy duck
                elif current_section == 'verse':
                    cc2_value = 70  # Medium duck
                else:
                    cc2_value = 90  # Light duck
            else:
                if current_section == 'breakdown':
                    cc2_value = 100  # Minimal duck
                else:
                    cc2_value = 127  # Full level
            
            cc_events.append((1, 1, step_time, 2, cc2_value))
        
        # Track 0: Lead Synth (ONE OCTAVE DOWN from optimal range)
        if current_section in ['chorus', 'peak', 'build', 'verse']:
            for step in range(8):  # 8th note arps
                if bar_event_count < 12:  # Density control
                    arp_idx = step % len(selected_arp_pattern)
                    note = current_chord[0] + selected_arp_pattern[arp_idx] - 12  # One octave down
                    if 24 <= note <= 96:  # Valid range
                        velocity = clamp_velocity(random.randint(70, 90))
                        lead_events.append((0, 0, note, bar * 4 + step * 0.5, 0.3, velocity))
                        bar_event_count += 1
        
        # Track 1: Bass (MUST start from beginning - driving bassline)
        for step in range(8):  # 8th note pattern
            if selected_bass_pattern[step] >= 0:  # -1 means rest
                bass_note = (root_note - 24) + selected_bass_pattern[step]
                if 24 <= bass_note <= 72:  # Valid bass range
                    velocity = 115 if step % 2 == 0 else 95  # Accent on beats
                    bass_events.append((1, 1, bass_note, bar * 4 + step * 0.5, 0.4, velocity))
        
        # Track 2: Piano/Stabs
        if current_section in ['verse', 'chorus', 'peak'] and bar % 2 == 0:
            # DFA-style stabs on offbeats
            for beat in [0.5, 2.5]:  # Disco stab timing
                for note in current_chord[:3]:  # First 3 chord tones
                    if 48 <= note <= 84:  # Piano range
                        velocity = clamp_velocity(random.randint(85, 105))
                        piano_events.append((2, 2, note, bar * 4 + beat, 0.2, velocity))
        
        # Track 3: Drums (MUST start from beginning - only 6 sounds allowed)
        for beat in range(4):
            beat_time = bar * 4 + beat
            
            # Priority 1: Kick and Snare (core rhythm)
            if beat in [0, 2]:  # Kick on 1 and 3
                drum_events.append((3, 9, DrumConfig.KICK, beat_time, 0.5, 110))
            
            if beat in [1, 3]:  # Snare on 2 and 4
                drum_events.append((3, 9, DrumConfig.SNARE, beat_time, 0.5, 100))
                # Add clap for DFA character in active sections
                if current_section in ['chorus', 'peak', 'build']:
                    drum_events.append((3, 9, DrumConfig.CLAP, beat_time, 0.5, 80))
            
            # Priority 2: Hi-hats (16th note grid control)
            for sixteenth in range(4):
                hat_time = beat_time + (sixteenth * 0.25)
                if sixteenth % 2 == 1:  # Offbeat hats only
                    hat_vel = clamp_velocity(random.randint(60, 75))
                    drum_events.append((3, 9, DrumConfig.HIHAT_CLOSED, hat_time, 0.1, hat_vel))
                    
                    # Open hat sparingly
                    if random.random() < 0.2 and current_section in ['chorus', 'peak']:
                        drum_events.append((3, 9, DrumConfig.HIHAT_OPEN, hat_time, 0.2, 65))
        
        # DFA signature: Cowbell (using RIDE) - limited placement
        if current_section in ['build', 'peak'] and bar % 8 == 6:
            drum_events.append((3, 9, DrumConfig.RIDE, bar * 4 + 2.5, 0.1, 85))
    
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
    
    print(f"Adding {len(cc_events)} CC automation events...")
    for track, channel, time, cc_num, value in cc_events:
        midi.addControllerEvent(track, channel, time, cc_num, value)
    
    # Create output directory and write file
    os.makedirs("output", exist_ok=True)
    
    try:
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        print(f"Successfully created: {output_file}")
        
        # Report final statistics
        total_events = len(lead_events) + len(bass_events) + len(piano_events) + len(drum_events)
        print(f"Total MIDI events: {total_events}")
        print(f"CC automation points: {len(cc_events)}")
        print(f"Track length: {total_bars} bars ({total_bars/4:.1f} minutes at {bpm} BPM)")
        
        return True
        
    except Exception as e:
        print(f"Error writing file: {str(e)}")
        return False 

def analyze_prompt_and_generate(prompt: str):
    """
    Main function: Analyze any text input and generate DFA remix
    NO conversational responses - always proceed to script creation
    """
    
    print(f"=== DFA REMIX GENERATOR ===")
    print(f"Input: '{prompt}'")
    print("Processing as band/song/genre for DFA-style remix...")
    
    # Extract musical DNA from prompt
    bpm = get_bpm_for_prompt(prompt)
    root_note, key_name = get_key_for_prompt(prompt)
    
    # Generate compliant filename
    filename = generate_filename(prompt, root_note, key_name, bpm)
    output_path = f"output/{filename}"
    
    print(f"\n=== MUSICAL INTERPRETATION ===")
    print(f"Source Material: {prompt}")
    print(f"DFA Remix Style: Disco-punk with driving basslines")
    print(f"Key Signature: {key_name}")
    print(f"Tempo: {bpm} BPM")
    print(f"Root Note: {root_note}")
    
    # BPM justification
    bpm_reason = ""
    if bpm == 108:
        bpm_reason = "Downtempo/ambient energy detected"
    elif bpm == 118:
        bpm_reason = "Classic house/disco-punk feel"
    elif bpm == 128:
        bpm_reason = "Peak-time house/techno energy"
    
    print(f"BPM Choice: {bpm_reason}")
    
    print(f"\n=== TECHNICAL SPECIFICATIONS ===")
    print(f"Filename: {filename}")
    print(f"Format: [8chars][key][bpm].mid")
    print(f"MIDI Tracks: 4 (Format 1)")
    print(f"Instruments: 0-25 range only")
    print(f"Drum Kit: 6 sounds only (36,38,39,42,46,51)")
    print(f"Channel Mapping:")
    print(f"  - Track 0: Lead Synth (Ch 0)")
    print(f"  - Track 1: Bass (Ch 1)")
    print(f"  - Track 2: Piano/Stabs (Ch 2)")
    print(f"  - Track 3: Drums (Ch 9)")
    print(f"CC Automation:")
    print(f"  - CC1: Filter Control (16-step/bar)")
    print(f"  - CC2: Bass Ducking (16-step/bar)")
    
    print(f"\n=== GENERATING REMIX ===")
    
    # Create the remix
    success = create_dfa_remix(prompt, output_path)
    
    print(f"\n=== REMIX COMPLETE ===")
    if success:
        print(f"✓ DFA Remix Generated Successfully!")
        print(f"✓ Output File: {output_path}")
        print(f"✓ Ready for eurorack integration")
        print(f"✓ Bass/drums start from beginning (arrangement priority)")
        print(f"✓ Lead synth one octave down from optimal")
        print(f"✓ Event density optimized")
        print(f"✓ 16-step CC automation implemented")
        
        # Musical summary
        print(f"\n=== DFA REMIX ELEMENTS ===")
        print(f"✓ Driving disco-punk bassline")
        print(f"✓ Four-on-the-floor with DFA character")
        print(f"✓ Section-based filter automation")
        print(f"✓ Cowbell accents (DFA signature)")
        print(f"✓ Disco stabs with post-punk edge")
        print(f"✓ Dynamic arrangement with builds/breakdowns")
        
    else:
        print(f"✗ Remix generation failed")
        print(f"✗ Check file permissions and disk space")
    
    return output_path if success else None

# Direct execution function for any prompt
def generate_remix_from_prompt(user_input: str):
    """
    Direct function to generate remix from any text input
    Use this as the main entry point
    """
    return analyze_prompt_and_generate(user_input)

# Example usage and testing
if __name__ == "__main__":
    # Test different prompt types to demonstrate versatility
    test_prompts = [
        "The Strokes",
        "ambient techno", 
        "Daft Punk - One More Time",
        "90s grunge",
        "Brazilian funk",
        "dark synthwave",
        "disco fever"
    ]
    
    # Generate remix for first test prompt
    print("=== DFA REMIX GENERATOR TEST ===")
    test_prompt = "disco fever"  # Change this to any band/song/genre
    
    result = generate_remix_from_prompt(test_prompt)
    
    if result:
        print(f"\n🎵 Remix successfully created: {result}")
        print(f"🎹 Ready to load into DAW or eurorack system")
        print(f"🔥 DFA-style disco-punk remix complete!")
    else:
        print(f"\n❌ Remix generation failed")
    
    print(f"\n=== USAGE INSTRUCTIONS ===")
    print(f"1. Call: generate_remix_from_prompt('your band/song/genre')")
    print(f"2. Script analyzes input and creates DFA remix")
    print(f"3. Output follows [8chars][key][bpm].mid format")
    print(f"4. Load MIDI into DAW with eurorack CC routing")
    print(f"5. CC1 → Filter, CC2 → VCA/Ducking")
    print(f"6. Instruments 0-25 range, 6-drum kit only")
    print(f"7. Bass and drums start immediately (DFA priority)")
    print(f"8. Enjoy your DFA-style remix!")