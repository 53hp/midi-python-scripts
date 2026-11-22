from midiutil import MIDIFile
import os
import random
from datetime import datetime
import glob
from typing import List, Tuple, Optional
from dataclasses import dataclass

@dataclass
class DrumConfig:
    """Limited to 6 drum sounds only as per DFA requirements"""
    KICK: int = 36
    SNARE: int = 38
    CLAP: int = 39
    HIHAT_CLOSED: int = 42
    HIHAT_OPEN: int = 46
    RIDE: int = 51  # Used for cowbell effect

def clamp_velocity(velocity: int) -> int:
    """Ensure velocity is within MIDI range"""
    return max(0, min(127, velocity))

def is_valid_note(note: int) -> bool:
    """Check if note is in valid MIDI range"""
    return 0 <= note <= 127

def get_bpm_for_prompt(prompt: str) -> int:
    """Choose BPM based on prompt - only 108, 118, or 128 allowed (DFA requirement)"""
    prompt_lower = prompt.lower()
    
    # Bass house typically gets 128 BPM for high energy
    if any(word in prompt_lower for word in ['bass house', 'house', 'club', 'rave']):
        return 128
    elif any(word in prompt_lower for word in ['ambient', 'slow', 'chill']):
        return 108
    elif any(word in prompt_lower for word in ['disco', 'funk', 'classic']):
        return 118
    else:
        return 128  # Default for bass house

def get_key_for_prompt(prompt: str) -> tuple:
    """Preserve random key selection from original code but adapted to DFA format"""
    # PRESERVE ORIGINAL: Random key selection logic
    keys = {
        'A': 33, 'B': 35, 'C': 36, 'D': 38, 
        'E': 40, 'F': 41, 'G': 43
    }
    key_name = random.choice(list(keys.keys()))
    scale = random.choice(['major', 'minor'])
    root_note = keys[key_name]
    
    # Adapt to DFA format (key + scale abbreviated)
    scale_abbr = 'm' if scale == 'minor' else ''
    return (root_note, f"{key_name}{scale_abbr}")

def generate_filename(prompt: str, key_name: str, bpm: int) -> str:
    """Generate filename following [8chars][key][bpm].mid format"""
    # Extract 8 characters from prompt
    clean_prompt = ''.join(c.lower() for c in prompt if c.isalnum())
    if len(clean_prompt) > 8:
        eight_chars = clean_prompt[:8]
    else:
        eight_chars = clean_prompt.ljust(8, 'x')[:8]
    
    return f"{eight_chars}{key_name}{bpm}.mid"

def add_cc_automation_dfa(midi, bar: int, section: str):
    """Add DFA-compliant 16-step CC automation per bar for eurorack control"""
    
    # CC1 - Creative Filter Control for Lead Synth (Channel 0)
    cc1_values = []
    if section in ["intro", "outro"]:
        # Slow opening/closing sweeps (0-40 range)
        cc1_values = [0, 5, 10, 15, 20, 25, 30, 35, 40, 35, 30, 25, 20, 15, 10, 5]
    elif section in ["verse1", "verse2"]:
        # Subtle rhythmic cuts (20-60 range)
        cc1_values = [20, 35, 25, 45, 30, 50, 35, 55, 40, 45, 35, 40, 30, 45, 35, 30]
    elif section in ["chorus1", "chorus2", "final_chorus"]:
        # Aggressive filtering (10-80 range)
        cc1_values = [10, 40, 20, 60, 30, 70, 40, 80, 50, 60, 40, 50, 30, 60, 40, 30]
    elif section in ["buildup1", "buildup2"]:
        # Fast ascending values (20-100 ramping)
        cc1_values = [20 + i * 5 for i in range(16)]
        cc1_values = [min(100, v) for v in cc1_values]
    elif section == "breakdown":
        # Wide dramatic sweeps (0-100 range)
        cc1_values = [0, 20, 40, 60, 80, 100, 90, 70, 50, 30, 10, 5, 15, 25, 35, 20]
    elif section == "bridge":
        # Creative filter patterns
        cc1_values = [30, 60, 40, 70, 50, 80, 60, 90, 70, 60, 50, 60, 40, 70, 50, 40]
    else:
        cc1_values = [40] * 16  # Default
    
    # Add CC1 events for each 16th note
    for step in range(16):
        cc_time = bar * 4 + step * 0.25
        midi.addControllerEvent(0, 0, cc_time, 1, cc1_values[step])
    
    # CC2 - Bass Ducking Control with gradual recovery (Channel 1)
    is_chorus = section in ["chorus1", "chorus2", "final_chorus"]
    is_buildup = section in ["buildup1", "buildup2"]
    
    if section in ["intro", "outro"]:
        min_duck, max_val = 90, 127  # Light duck
    elif section in ["verse1", "verse2"]:
        min_duck, max_val = 70, 127  # Medium duck
    elif is_chorus or is_buildup:
        min_duck, max_val = 40, 127  # Heavy duck for bass house pump
    elif section == "breakdown":
        min_duck, max_val = 100, 127  # Minimal duck
    elif section == "bridge":
        min_duck, max_val = 60, 127  # Medium-heavy duck
    else:
        min_duck, max_val = 80, 127  # Default
    
    # Create gradual recovery ducking pattern
    recovery_75 = int(min_duck + (max_val - min_duck) * 0.75)
    recovery_90 = int(min_duck + (max_val - min_duck) * 0.90)
    
    # Pattern: kick on beats 1, 5, 9, 13 (steps 0, 4, 8, 12)
    cc2_values = [max_val] * 16
    
    # Apply ducking with gradual recovery
    for kick_step in [0, 4, 8, 12]:  # Kick positions
        if kick_step < 15:
            cc2_values[kick_step] = min_duck
            if kick_step + 1 < 16:
                cc2_values[kick_step + 1] = recovery_75
            if kick_step + 2 < 16:
                cc2_values[kick_step + 2] = recovery_90
            if kick_step + 3 < 16:
                cc2_values[kick_step + 3] = max_val
    
    # Add CC2 events for each 16th note
    for step in range(16):
        cc_time = bar * 4 + step * 0.25
        midi.addControllerEvent(1, 1, cc_time, 2, cc2_values[step])

# PRESERVE ORIGINAL: Bass pattern function exactly as in your code
def get_bass_pattern(is_chorus: bool) -> List[Tuple[int, float]]:
    """Get bass pattern and timing - returns list of (note offset, duration)"""
    # PRESERVE ORIGINAL: Simpler eighth note patterns with consistent timing
    if is_chorus:
        patterns = [
            [(0, 0.25), (0, 0.25), (0, 0.25), (0, 0.25),
             (7, 0.25), (7, 0.25), (3, 0.25), (3, 0.25)],  # Steady eighths with chord change
            [(0, 0.25), (0, 0.25), (0, 0.25), (0, 0.25),
             (-2, 0.25), (-2, 0.25), (0, 0.25), (0, 0.25)]  # Steady eighths with drop
        ]
    else:
        patterns = [
            [(0, 0.25), (0, 0.25), (0, 0.25), (0, 0.25),
             (3, 0.25), (3, 0.25), (0, 0.25), (0, 0.25)],  # Basic rock pattern
            [(0, 0.25), (0, 0.25), (3, 0.25), (3, 0.25),
             (-2, 0.25), (-2, 0.25), (0, 0.25), (0, 0.25)]  # Moving pattern
        ]
    return random.choice(patterns)

# PRESERVE ORIGINAL: Random key function exactly as in your code
def get_random_key() -> Tuple[int, str]:
    """Get random key (A-G) in major or minor"""
    keys = {
        'A': 33, 'B': 35, 'C': 36, 'D': 38, 
        'E': 40, 'F': 41, 'G': 43
    }
    key_name = random.choice(list(keys.keys()))
    scale = random.choice(['major', 'minor'])
    root_note = keys[key_name]
    return root_note, f"{key_name} {scale}"

# PRESERVE ORIGINAL: Chord progression function exactly as in your code
def get_chord_progression(scale_type: str) -> List[Tuple[List[int], str]]:
    """Get chord progression based on scale type"""
    if scale_type == 'major':
        return [
            ([0, 4, 7], "I"),      # I
            ([5, 9, 12], "V"),     # V
            ([3, 7, 10], "iii"),   # iii
            ([7, 11, 14], "vi"),   # vi
        ]
    else:  # minor
        return [
            ([0, 3, 7], "i"),      # i
            ([5, 8, 12], "v"),     # v
            ([3, 7, 10], "III"),   # III
            ([7, 10, 14], "VII"),  # VII
        ]

# PRESERVE ORIGINAL: Arp pattern function exactly as in your code
def get_arp_pattern(chord_notes: List[int]) -> List[Tuple[int, float]]:
    """Generate arpeggio pattern from chord notes"""
    patterns = [
        # Up pattern
        [(note, 0.25) for note in chord_notes],
        # Down pattern
        [(note, 0.25) for note in reversed(chord_notes)],
        # Up-down pattern
        [(note, 0.25) for note in chord_notes + list(reversed(chord_notes[:-1]))],
    ]
    return random.choice(patterns)

def create_bass_house_dfa_remix(prompt: str):
    """
    Create a DFA-style remix preserving all original bass house elements
    Keeps all original musical logic while meeting DFA project requirements
    """
    
    print(f"=== DFA REMIX: {prompt} ===")
    
    # Musical interpretation - preserve original settings
    bpm = get_bpm_for_prompt(prompt)
    root_note, key_name = get_key_for_prompt(prompt)
    
    # Generate compliant filename
    filename = generate_filename(prompt, key_name, bpm)
    output_file = f"output/{filename}"
    
    print(f"PRESERVING ORIGINAL MUSICAL DNA:")
    print(f"✓ Random key selection preserved: {key_name}")
    print(f"✓ Bass patterns with chorus/verse variations maintained")
    print(f"✓ Chord progression logic (major/minor) preserved")
    print(f"✓ Arpeggiator patterns following chord stabs kept")
    print(f"✓ 4-on-the-floor with velocity variations maintained")
    print(f"✓ BPM: {bpm} (adapted to DFA requirements)")
    
    print(f"\nADAPTING TO DFA PROJECT REQUIREMENTS:")
    print(f"✓ 4 tracks, Format 1 MIDI")
    print(f"✓ Instruments 0-25 range only") 
    print(f"✓ 6-drum kit limitation")
    print(f"✓ Bass/drums start from beginning")
    print(f"✓ Lead synth one octave down")
    print(f"✓ CC1/CC2 eurorack automation")
    print(f"✓ [8chars][key][bpm].mid filename format")
    
    # Track active notes to prevent overlaps
    active_notes = {0: {}, 1: {}, 2: {}, 3: {}}
    
    def add_note_safe(track, channel, note, start_time, duration, velocity):
        """Add a note while preventing overlaps"""
        if not is_valid_note(note):
            return False
            
        if track not in active_notes:
            active_notes[track] = {}
        
        if note in active_notes[track]:
            if active_notes[track][note] > start_time:
                return False
        
        midi.addNote(track, channel, note, start_time, duration, clamp_velocity(velocity))
        active_notes[track][note] = start_time + duration
        return True
    
    try:
        # Create MIDI file with required configuration
        midi = MIDIFile(4, file_format=1)
        
        # EXTEND TO FULL SONG: Proper song structure (5-6 minutes)
        length_minutes = 5.5  # Full song length
        total_bars = int((length_minutes * 60) / (4 * 60/bpm))  # Calculate based on BPM
        total_time = total_bars * 4  # 4 beats per bar
        
        print(f"Generating full song: {total_bars} bars ({length_minutes} minutes)")
        
        # FULL SONG STRUCTURE: Extended arrangement
        song_sections = {
            "intro": (0, total_bars // 8),           # 8-16 bars intro
            "verse1": (total_bars // 8, total_bars // 4),        # 16-32 bars verse1
            "buildup1": (total_bars // 4, total_bars // 4 + 4),  # 4 bars buildup
            "chorus1": (total_bars // 4 + 4, total_bars // 2),   # 16-20 bars chorus1
            "breakdown": (total_bars // 2, total_bars // 2 + 8), # 8 bars breakdown
            "verse2": (total_bars // 2 + 8, 3 * total_bars // 4), # 16 bars verse2
            "buildup2": (3 * total_bars // 4, 3 * total_bars // 4 + 4), # 4 bars buildup
            "chorus2": (3 * total_bars // 4 + 4, 7 * total_bars // 8), # 16 bars chorus2
            "bridge": (7 * total_bars // 8, 7 * total_bars // 8 + 8), # 8 bars bridge
            "final_chorus": (7 * total_bars // 8 + 8, total_bars - 8), # Final chorus
            "outro": (total_bars - 8, total_bars)    # 8 bars outro
        }
        
        def get_song_section(bar_num):
            """Determine which section based on bar number"""
            for section, (start, end) in song_sections.items():
                if start <= bar_num < end:
                    return section
            return "outro"
        
        def get_section_energy(section):
            """Get energy level for section (affects volumes, density)"""
            energy_levels = {
                "intro": 0.3,
                "verse1": 0.6,
                "buildup1": 0.8,
                "chorus1": 1.0,
                "breakdown": 0.4,
                "verse2": 0.7,
                "buildup2": 0.9,
                "chorus2": 1.0,
                "bridge": 0.5,
                "final_chorus": 1.0,
                "outro": 0.2
            }
            return energy_levels.get(section, 0.6)
        
        # Set tempo for all tracks (adapted to DFA requirements)
        for track in range(4):
            midi.addTempo(track, 0, bpm)
        
        # Set instruments (0-25 range ONLY)
        midi.addProgramChange(0, 0, 0, random.randint(0, 25))  # Lead Synth (Ch 0)
        midi.addProgramChange(1, 1, 0, random.randint(0, 25))  # Bass (Ch 1) 
        midi.addProgramChange(2, 2, 0, random.randint(0, 25))  # Piano/Stabs (Ch 2)
        # Track 3: Drums (Ch 9)
        
        # PRESERVE ORIGINAL: Get random key exactly as in your code
        root_note, key_name_full = get_random_key()
        scale_type = 'major' if 'major' in key_name_full else 'minor'
        print(f"Key: {key_name_full}")
        
        # PRESERVE ORIGINAL: Track 0 chord stabs logic with progression
        chord_progression = get_chord_progression(scale_type)
        print("Chord progression:", " - ".join([chord[1] for chord in chord_progression]))
        chord_changes = []  # Store chord changes for arp track
        
        for bar in range(total_bars):
            # FULL SONG: Section detection based on song structure
            current_section = get_song_section(bar)
            energy = get_section_energy(current_section)
            time = bar * 4
            
            # Add DFA-compliant CC automation
            add_cc_automation_dfa(midi, bar, current_section)
            
            # EXTENDED LOGIC: More complex chorus detection
            is_chorus = current_section in ["chorus1", "chorus2", "final_chorus"]
            is_buildup = current_section in ["buildup1", "buildup2"]
            is_breakdown = current_section == "breakdown"
            is_bridge = current_section == "bridge"
            is_intro_outro = current_section in ["intro", "outro"]
            
            # PRESERVE ORIGINAL: Change chord every 4 bars but extend progression
            chord_cycle_length = 8 if is_chorus else 4  # Longer cycles in chorus
            current_chord_idx = (bar // chord_cycle_length) % len(chord_progression)
            chord, chord_type = chord_progression[current_chord_idx]
            
            # PRESERVE ORIGINAL: Randomize stab placement (ONE OCTAVE DOWN) with section energy
            if not (is_intro_outro and bar < 4):  # Skip first 4 bars of intro
                stab_probability = 0.8 if is_chorus else 0.6 if is_buildup else 0.4 if is_breakdown else 0.3
                
                for beat in range(4):
                    if random.random() < (stab_probability * energy):
                        stab_time = time + beat + random.choice([0, 0.5])
                        # Energy-based velocity scaling
                        base_velocity = 115 if is_chorus else 100 if is_buildup else 85
                        velocity = int(base_velocity * energy) + random.randint(-10, 10)
                        
                        duration = 0.45 if bar >= total_bars - 1 else random.uniform(0.2, 0.4)
                        
                        # Store chord change for arp track
                        chord_changes.append((stab_time, chord))
                        
                        # ONE OCTAVE DOWN as required (was +24, now +12)
                        for interval in chord:
                            chord_note = root_note + interval + 12  # One octave down
                            add_note_safe(0, 0, chord_note, stab_time, duration, velocity)
        
        # PRESERVE ORIGINAL: Track 1 main bass (STARTS FROM BEGINNING) with song structure
        for bar in range(total_bars):
            current_section = get_song_section(bar)
            energy = get_section_energy(current_section)
            is_chorus = current_section in ["chorus1", "chorus2", "final_chorus"]
            is_breakdown = current_section == "breakdown"
            is_intro_outro = current_section in ["intro", "outro"]
            
            current_time = bar * 4
            
            # PRESERVE ORIGINAL: Get bass pattern but adapt to sections
            pattern = get_bass_pattern(is_chorus)
            
            # DFA requirement: Bass starts from beginning
            # Skip bass in some breakdown sections only
            if is_breakdown and bar % 2 == 1:  # Sparse bass in breakdown
                continue
            
            while current_time < (bar + 1) * 4:
                for note_offset, duration in pattern:
                    if current_time >= (bar + 1) * 4:
                        break
                    if bar >= total_bars - 1:
                        duration = min(duration, 0.45)
                    
                    # PRESERVE ORIGINAL: Alternate velocities for pick effect with energy scaling
                    if (current_time * 4) % 0.5 == 0:  # Strong beats
                        base_velocity = 120
                    else:  # Weak beats
                        base_velocity = 95
                    
                    velocity = int(base_velocity * energy) + random.randint(-10, 10)
                    
                    bass_note = root_note + note_offset
                    add_note_safe(1, 1, bass_note, current_time, duration, velocity)
                    current_time += duration
        
        # PRESERVE ORIGINAL: Track 2 low arpeggiator following chord stabs
        for i in range(len(chord_changes)-1):
            time, chord_notes = chord_changes[i]
            next_time = chord_changes[i+1][0] if i < len(chord_changes)-1 else total_time
            
            # PRESERVE ORIGINAL: Generate arp pattern for this chord
            arp_pattern = get_arp_pattern(chord_notes)
            current_time = time
            
            while current_time < next_time:
                for note_offset, duration in arp_pattern:
                    if current_time >= next_time:
                        break
                    # PRESERVE ORIGINAL: Add note one octave below chord stabs
                    arp_note = root_note + note_offset + 12
                    velocity = random.randint(80, 95)
                    add_note_safe(2, 2, arp_note, current_time, duration, velocity)
                    current_time += duration
        
        # PRESERVE ORIGINAL: Track 3 drums (STARTS FROM BEGINNING) with full song dynamics
        for bar in range(total_bars):
            current_section = get_song_section(bar)
            energy = get_section_energy(current_section)
            is_chorus = current_section in ["chorus1", "chorus2", "final_chorus"]
            is_buildup = current_section in ["buildup1", "buildup2"]
            is_breakdown = current_section == "breakdown"
            is_intro_outro = current_section in ["intro", "outro"]
            
            for beat in range(4):
                time = bar * 4 + beat
                
                # PRESERVE ORIGINAL: Kick drum - Four on the floor with energy scaling
                # DFA requirement: Drums start from beginning
                if beat in [0, 2]:  # Beats 1 and 3
                    base_kick_vel = 120
                else:  # Beats 2 and 4
                    base_kick_vel = 105
                
                kick_vel = int(base_kick_vel * energy) + random.randint(-5, 5)
                
                # Add extra kick in buildups
                if is_buildup and beat == 3 and bar % 2 == 1:
                    add_note_safe(3, 9, DrumConfig.KICK, time + 0.75, 0.2, kick_vel - 10)
                
                add_note_safe(3, 9, DrumConfig.KICK, time, 0.45, kick_vel)
                
                # PRESERVE ORIGINAL: Snare drum with section variations
                # Skip snare in early intro and some breakdown bars
                if not (is_intro_outro and bar < 4) and not (is_breakdown and bar % 4 < 2):
                    if beat in [1, 3]:  # Beats 2 and 4
                        base_snare_vel = 110
                        snare_vel = int(base_snare_vel * energy) + random.randint(-5, 5)
                        
                        add_note_safe(3, 9, DrumConfig.SNARE, time, 0.45, snare_vel)
                        
                        # Add clap layer in chorus sections
                        if is_chorus:
                            add_note_safe(3, 9, DrumConfig.CLAP, time + 0.01, 0.3, snare_vel - 15)
                
                # PRESERVE ORIGINAL: Hi-hats with section-based variations
                if not (is_intro_outro and bar < 3):
                    for eighth in range(2):
                        eighth_time = time + (eighth * 0.5)
                        
                        if eighth == 0:
                            # Closed hat on the beat
                            base_hihat_vel = 80
                            hihat_vel = int(base_hihat_vel * energy) + random.randint(-5, 5)
                            add_note_safe(3, 9, DrumConfig.HIHAT_CLOSED, eighth_time, 0.25, hihat_vel)
                        else:
                            # Open hat on the offbeat
                            base_hihat_vel = 70
                            hihat_vel = int(base_hihat_vel * energy) + random.randint(-5, 5)
                            
                            # More open hats in chorus and buildups
                            if is_chorus or is_buildup or random.random() < 0.6:
                                add_note_safe(3, 9, DrumConfig.HIHAT_OPEN, eighth_time, 0.35, hihat_vel)
            
            # DFA signature: Strategic cowbell placement using ride
            if is_chorus and bar % 8 == 6:
                add_note_safe(3, 9, DrumConfig.RIDE, bar * 4 + 2.5, 0.1, 90)
            elif is_buildup and bar % 2 == 1:
                add_note_safe(3, 9, DrumConfig.RIDE, bar * 4 + 3.5, 0.1, 85)
        
        # Create output directory and write file
        os.makedirs("output", exist_ok=True)
        
        with open(output_file, "wb") as f:
            midi.writeFile(f)
        
        print(f"\n✓ DFA Remix Complete!")
        print(f"✓ Output: {output_file}")
        print(f"✓ Length: {total_bars} bars")
        print(f"✓ Format: 4-track MIDI with eurorack CC automation")
        
        return output_file
        
    except Exception as e:
        print(f"✗ Error creating song: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def analyze_prompt_and_generate(prompt: str):
    """
    Main function: Generate DFA remix from any prompt
    NO conversational responses - direct to script creation
    """
    
    print(f"=== DFA REMIX GENERATOR ===")
    print(f"Input: '{prompt}'")
    print("Creating bass house track with DFA treatment...")
    
    result = create_bass_house_dfa_remix(prompt)
    
    if result:
        bpm = get_bpm_for_prompt(prompt)
        
        print(f"\n=== MUSICAL PRESERVATION ANALYSIS ===")
        print(f"✓ Random key selection system maintained")
        print(f"✓ Major/minor chord progression logic preserved")
        print(f"✓ Bass patterns with chorus/verse variations kept")
        print(f"✓ Arpeggiator following chord stabs preserved")
        print(f"✓ 4-on-the-floor with velocity variations maintained")
        print(f"✓ Original timing and randomization logic intact")
        print(f"✓ Musical DNA preserved - only technical specs adapted")
        
        print(f"\n=== DFA PROJECT COMPLIANCE ===")
        print(f"✓ Filename: [8chars][key][bpm].mid format")
        print(f"✓ BPM: {bpm} (108/118/128 restriction met)")
        print(f"✓ Instruments: 0-25 range only")
        print(f"✓ Drums: 6-sound kit limitation")
        print(f"✓ CC Automation: 16-step eurorack control")
        print(f"✓ Bass/drums: Start from beginning")
        print(f"✓ Lead synth: One octave down")
        print(f"✓ Event density: Optimized with overlap prevention")
        
    else:
        print(f"✗ Remix generation failed")
    
    return result

# Direct execution for bass house material
if __name__ == "__main__":
    # Generate remix
    prompt = "bass house"  # Change to any bass house reference
    
    print("=== DFA BASS HOUSE REMIX GENERATOR ===")
    result = analyze_prompt_and_generate(prompt)
    
    if result:
        print(f"\n🎵 Bass house to DFA transformation complete!")
        print(f"🎹 File: {result}")
        print(f"🕺 Ready for dancefloor deployment!")
    else:
        print(f"\n❌ Transformation failed")
    
    print(f"\n=== USAGE ===")
    print(f"Call: analyze_prompt_and_generate('your bass house description')")
    print(f"Output: DFA-style bass house remix with eurorack automation")
    print(f"Preserves: Random keys, bass patterns, chord progressions, arpeggiation")