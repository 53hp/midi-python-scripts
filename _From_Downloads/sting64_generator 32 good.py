#!/usr/bin/env python3
"""
STING 64 by SKINNERBOX - Python Recreation
Recreates the Max for Live acid pattern generator logic
Creates Type 1 MIDI files with:
- Channel 1: 16-step acid bassline pattern (303-style)
- Channel 2: Simplified bassline (1/4 notes from channel 1)
- Channel 10: Drum track (4-on-floor + hi-hats)

Based on the original Max patch analysis
"""

import random
import os
from datetime import datetime
from midiutil import MIDIFile

class Sting64Generator:
    """Recreation of STING 64 by SKINNERBOX acid pattern generator"""
    
    def __init__(self):
        # MIDI setup
        self.tempo = 128  # Classic acid tempo
        self.duration_16th = 0.25  # Duration of 16th note in beats
        self.duration_quarter = 1.0  # Duration of quarter note in beats
        
        # Pattern settings (from Max patch)
        self.pattern_length = 16  # 16 steps as mentioned
        
        # Note ranges for acid bassline (303 range from patch scaling)
        # scale 0 60 5 90 -> Maps MIDI notes
        self.min_note = 24  # C1
        self.max_note = 48  # C3
        self.root_note = 36  # C2 (typical 303 root)
        
        # Acid scale (minor with blues notes for that acid sound)
        self.scale = [0, 2, 3, 5, 7, 8, 10, 12]  
        
        # Velocity ranges from patch (scale objects)
        # scale 0 60 30 50 -> non-accented velocity
        # scale 0 60 10 80 -> accented velocity
        self.velocity_low_min = 30
        self.velocity_low_max = 50
        self.velocity_high_min = 60
        self.velocity_high_max = 110
        
        # Drum note mappings (General MIDI)
        self.kick = 36  # Bass Drum 1
        self.snare = 38  # Acoustic Snare
        self.hihat_closed = 42  # Closed Hi-Hat
        self.hihat_open = 46  # Open Hi-Hat
        self.ride = 51  # Ride Cymbal 1
        self.clap = 39  # Hand Clap
        
        # Generation parameters (from random objects in patch)
        self.note_probability = 0.25  # Probability of note vs rest
        self.accent_probability = 0.25  # Probability of accent
        self.slide_probability = 0.15  # Probability of slide (longer note)
        self.octave_jump_probability = 0.1  # Probability of octave jump
        
    def generate_acid_pattern(self):
        """
        Generate a 16-step acid bassline pattern following STING 64 rules
        Rule: "1st note is always on, otherwise no acid!"
        """
        pattern = []
        previous_note = self.root_note
        
        for step in range(self.pattern_length):
            if step == 0:
                # CRITICAL RULE: First note is ALWAYS on!
                note = self.root_note
                velocity = random.randint(self.velocity_high_min, self.velocity_high_max)
                pattern.append({
                    'note': note,
                    'velocity': velocity,
                    'on': True,
                    'slide': False,
                    'accent': True
                })
                previous_note = note
            else:
                # Determine if this step has a note
                if random.random() < self.note_probability:
                    # Choose note from scale
                    if random.random() < 0.7:  # 70% chance to use scale
                        scale_degree = random.choice(self.scale)
                        note = self.root_note + scale_degree
                    else:  # 30% chance for chromatic movement
                        note = previous_note + random.randint(-3, 3)
                    
                    # Octave jumps (from patch random 64 logic)
                    if random.random() < self.octave_jump_probability:
                        if random.random() < 0.5:
                            note += 12  # Up octave
                        else:
                            note -= 12  # Down octave
                    
                    # Clamp to valid range
                    note = max(self.min_note, min(self.max_note, note))
                    
                    # Determine accent (affects velocity and filter)
                    accent = random.random() < self.accent_probability
                    
                    # Set velocity based on accent
                    if accent:
                        velocity = random.randint(self.velocity_high_min, self.velocity_high_max)
                    else:
                        velocity = random.randint(self.velocity_low_min, self.velocity_low_max)
                    
                    # Determine slide (classic 303 feature)
                    slide = random.random() < self.slide_probability
                    
                    pattern.append({
                        'note': note,
                        'velocity': velocity,
                        'on': True,
                        'slide': slide,
                        'accent': accent
                    })
                    previous_note = note
                else:
                    # Rest
                    pattern.append({
                        'on': False,
                        'slide': False,
                        'accent': False
                    })
        
        return pattern
    
    def extract_quarter_notes(self, acid_pattern):
        """
        Extract only the 1/4 note positions from acid pattern
        Positions 0, 4, 8, 12 from the 16-step pattern
        """
        quarter_positions = [0, 4, 8, 12]
        bass_pattern = []
        
        for pos in quarter_positions:
            if pos < len(acid_pattern) and acid_pattern[pos]['on']:
                # Use the note from the acid pattern
                bass_pattern.append({
                    'note': acid_pattern[pos]['note'],
                    'velocity': max(60, acid_pattern[pos]['velocity'] - 20)  # Slightly lower velocity
                })
            else:
                # Find nearest active note or use root
                found = False
                for offset in [1, -1, 2, -2]:
                    check_pos = pos + offset
                    if 0 <= check_pos < len(acid_pattern) and acid_pattern[check_pos]['on']:
                        bass_pattern.append({
                            'note': acid_pattern[check_pos]['note'],
                            'velocity': 60
                        })
                        found = True
                        break
                
                if not found:
                    # Default to root note
                    bass_pattern.append({
                        'note': self.root_note,
                        'velocity': 50
                    })
        
        return bass_pattern
    
    def create_drum_pattern(self, variation_type=None):
        """
        Create drum patterns with variations
        Each track gets a different drum pattern style
        
        Variations:
        0: Classic 4-on-floor with snare on 2 & 4
        1: Busy hi-hats with ghost snares
        2: Minimal with ride instead of hi-hats
        4: Double kick pattern with claps
        """
        if variation_type is None:
            variation_type = random.randint(0, 4)
            
        drum_pattern = []
        
        for step in range(16):
            drums = []
            
            if variation_type == 0:
                # Classic house/acid pattern
                # Kick on quarter notes (4-on-floor)
                if step % 4 == 0:
                    drums.append({
                        'note': self.kick,
                        'velocity': 100
                    })
                
                # Snare on 2 and 4 (every other kick)
                if step == 4 or step == 12:
                    drums.append({
                        'note': self.snare,
                        'velocity': 80
                    })
                
                # Hi-hats on 8th notes
                if step % 2 == 0:
                    if step % 4 == 0:
                        velocity = 70  # Accented
                    else:
                        velocity = 40  # Unaccented
                    drums.append({
                        'note': self.hihat_closed,
                        'velocity': velocity
                    })
                    
            elif variation_type == 1:
                # Busy hi-hat pattern with ghost snares
                # Kick on quarter notes
                if step % 4 == 0:
                    drums.append({
                        'note': self.kick,
                        'velocity': 100
                    })
                
                # Main snare on 2 and 4
                if step == 4 or step == 12:
                    drums.append({
                        'note': self.snare,
                        'velocity': 85
                    })
                # Ghost snares
                elif step in [5,13] and random.random() < 0.6:
                    drums.append({
                        'note': self.snare,
                        'velocity': 30  # Very quiet ghost notes
                    })
                
                # Busy hi-hats on every 16th note
                if random.random() < 0.85:  # Skip some for groove
                    velocity = [60, 35, 45, 35][step % 4]  # Pattern variation
                    drums.append({
                        'note': self.hihat_closed,
                        'velocity': velocity
                    })
                # Occasional open hat
                if step in [1, 3, 5, 7, 11, 12, 13, 15] and random.random() < 0.9:
                    drums.append({
                        'note': self.hihat_open,
                        'velocity': 40
                    })
                    
            elif variation_type == 2:
                # Minimal with ride cymbal
                # Kick on quarter notes
                if step % 4 == 0:
                    drums.append({
                        'note': self.kick,
                        'velocity': 105
                    })
                
                # Snare on 2 and 4
                if step == 4 or step == 12:
                    drums.append({
                        'note': self.snare,
                        'velocity': 70
                    })
                
                # Ride instead of hi-hat (sparser)
                if step % 2 == 0:
                    drums.append({
                        'note': self.ride,
                        'velocity': 50
                    })
       
            elif variation_type == 3:
                # Broken beat variation
                # Syncopated kicks
                if step in [1, 9]:
                    drums.append({
                        'note': self.kick,
                        'velocity': 95
                    })
                
                # Offset snares
                if step in [5,13]:
                    drums.append({
                        'note': self.snare,
                        'velocity': 85
                    })
                
                # Scattered hi-hats
                if step in [2, 4, 6, 8, 10, 12, 14, 16]:
                    velocity = 60 if step % 4 == 0 else 40
                    drums.append({
                        'note': self.hihat_closed,
                        'velocity': velocity
                    })
                # Occasional open hat
                if step in [1, 3, 5, 7, 9, 11, 15] and random.random() < 0.7:
                    drums.append({
                        'note': self.hihat_open,
                        'velocity': 40
                    })
                    
            else:  # variation_type == 4
                # Double kick with claps
                # Double kicks
                if step % 4 == 0:
                    drums.append({
                        'note': self.kick,
                        'velocity': 100
                    })
                # Extra kicks for double kick pattern
                if step in [1, 7, 9, 15] and random.random() < 0.1:
                    drums.append({
                        'note': self.kick,
                        'velocity': 60
                    })
                
                # Claps instead of snare (more acid/techno feel)
                if step == 4 or step == 12:
                    drums.append({
                        'note': self.clap,
                        'velocity': 75
                    })
                
                # Reduced hi-hats
                if step in [0, 2, 6, 8, 10, 14]:
                    drums.append({
                        'note': self.hihat_closed,
                        'velocity': 50
                    })
                # Ride for variation
                if step % 8 == 4:
                    drums.append({
                        'note': self.ride,
                        'velocity': 40
                    })
            
            drum_pattern.append(drums)
        
        return drum_pattern, variation_type
    
    def create_midi_file(self, filename, acid_pattern, drum_variation=None):
        """
        Create a Type 1 MIDI file with 3 tracks
        Following the original STING 64 structure
        Each file gets a unique drum variation
        """
        # Create Type 1 MIDI file with 3 tracks
        midi = MIDIFile(numTracks=3, file_format=1)
        
        # Track setup
        tracks = [
            {"name": "Acid Bassline", "channel": 0, "program": 38},  # Synth Bass 1
            {"name": "Bass", "channel": 1, "program": 39},  # Synth Bass 2
            {"name": "Drums", "channel": 9, "program": 0}   # Channel 10 (drums)
        ]
        
        # Add track names and tempo
        for i, track_info in enumerate(tracks):
            midi.addTrackName(i, 0, track_info["name"])
            midi.addTempo(i, 0, self.tempo)
            if track_info["channel"] != 9:  # Don't set program for drum channel
                midi.addProgramChange(i, track_info["channel"], 0, track_info["program"])
        
        # Pattern length in beats
        pattern_length = self.pattern_length * self.duration_16th
        num_repeats = 32  # 32 repetitions = 32 bars total
        
        # Key shifts for progression (semitones)
        # Classic acid moves: up a 5th (+7), up a 4th (+5), or down a 3rd (-3)
        key_shifts = [0, +5, -3, +7]  # Different shifts to choose from
        key_shift = random.choice(key_shifts)  # Pick one for this track
        
        # Track 0: Acid Bassline (Channel 1)
        track = 0
        channel = 0
        
        for repeat in range(num_repeats):
            start_time = repeat * pattern_length
            
            # Apply key shift after 16 bars (halfway through)
            if repeat >= 16:
                transpose = key_shift
            else:
                transpose = 0
            
            # Optional: Add another shift at bar 24 for extra movement
            if repeat >= 24:
                transpose = key_shift * -1  # Double the shift for climax
                # Keep it in reasonable range
                if transpose > 12:
                    transpose = 12
                elif transpose < -12:
                    transpose = -12
            
            for i, step in enumerate(acid_pattern):
                if step['on']:
                    time = start_time + (i * self.duration_16th)
                    
                    # Note length varies based on slide
                    if step['slide'] and i < len(acid_pattern) - 1 and acid_pattern[i + 1]['on']:
                        # Slide to next note (legato)
                        duration = self.duration_16th * 1.8
                    else:
                        # Normal note length with slight variation
                        duration = self.duration_16th * random.uniform(0.7, 0.95)
                    
                    # Apply transpose for key shift
                    note = step['note'] + transpose
                    # Keep in valid MIDI range
                    note = max(24, min(72, note))
                    
                    midi.addNote(track, channel, note, time, duration, step['velocity'])
        
        # Track 1: Simplified Bass (Channel 2)
        track = 1
        channel = 1
        bass_pattern = self.extract_quarter_notes(acid_pattern)
        
        for repeat in range(num_repeats):
            start_time = repeat * pattern_length
            
            # Apply same key shift as acid line
            if repeat >= 16:
                transpose = key_shift
            else:
                transpose = 0
                
            # Extra shift at bar 24
            if repeat >= 24:
                transpose = key_shift * 2
                if transpose > 12:
                    transpose = 12
                elif transpose < -12:
                    transpose = -12
            
            for i, note_data in enumerate(bass_pattern):
                time = start_time + (i * self.duration_quarter)
                # Bass plays an octave lower with longer sustained notes
                duration = self.duration_quarter * 0.9
                note = note_data['note'] - 12 + transpose  # Apply transpose
                note = max(24, note)  # Ensure it doesn't go too low
                
                midi.addNote(track, channel, note, time, duration, note_data['velocity'])
        
        # Track 2: Drums (Channel 10)
        track = 2
        channel = 9  # Channel 10 in 0-indexed
        drum_pattern, drum_type = self.create_drum_pattern(drum_variation)
        
        for repeat in range(num_repeats):
            start_time = repeat * pattern_length
            
            for step_num, drums in enumerate(drum_pattern):
                time = start_time + (step_num * self.duration_16th)
                
                for drum in drums:
                    # Drum notes are very short
                    duration = self.duration_16th * 0.1
                    midi.addNote(track, channel, drum['note'], time, duration, drum['velocity'])
        
        # Write the MIDI file
        with open(filename, 'wb') as output_file:
            midi.writeFile(output_file)
            
        return drum_type, key_shift  # Return drum variation and key shift used
    
    def generate_batch(self, num_files=5, output_dir="acid_patterns"):
        """
        Generate multiple MIDI files as specified
        Creates 5 files per generation by default
        Each with unique drum patterns
        """
        # Create output directory if it doesn't exist
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        generated_files = []
        
        drum_variation_names = [
            "Classic 4-on-floor",
            "Busy hi-hats & ghost snares",
            "Minimal with ride",
            "Broken beat",
            "Double kick & claps"
        ]
        
        print(f"STING 64 Pattern Generator - Python Recreation")
        print(f"=" * 50)
        print(f"Generating {num_files} acid patterns with unique drums...")
        print(f"Output directory: {output_dir}/")
        print()
        
        for i in range(num_files):
            # Generate new pattern for each file
            acid_pattern = self.generate_acid_pattern()
            
            # Use different drum variation for each file
            drum_variation = i % 5  # Cycles through all 5 variations
            
            # Create filename
            filename = os.path.join(output_dir, f"acid_pattern_{timestamp}_{i+1:02d}.mid")
            
            # Create MIDI file with specific drum variation
            drum_type, key_shift = self.create_midi_file(filename, acid_pattern, drum_variation)
            generated_files.append(filename)
            
            # Display pattern info
            active_steps = sum(1 for step in acid_pattern if step['on'])
            accented_steps = sum(1 for step in acid_pattern if step.get('accent', False))
            
            # Key shift description
            shift_names = {0: "none", 5: "up 4th", -3: "down 3rd", 7: "up 5th", 
                          10: "up m7", -5: "down 4th", 12: "up octave", -12: "down octave"}
            shift_desc = shift_names.get(key_shift, f"{key_shift:+d} semitones")
            
            print(f"File {i+1}: {os.path.basename(filename)}")
            print(f"  - Active steps: {active_steps}/16")
            print(f"  - Accented steps: {accented_steps}")
            print(f"  - First note: MIDI {acid_pattern[0]['note']} (Always on!)")
            print(f"  - Drum pattern: {drum_variation_names[drum_type]}")
            print(f"  - Key shift @ bar 16: {shift_desc}")
            print()
        
        print(f"=" * 50)
        print(f"✓ Generation complete!")
        print(f"✓ {num_files} MIDI files created in '{output_dir}/'")
        print()
        print("Each file contains:")
        print("  • Channel 1: 16-step acid bassline (32 bars)")
        print("  • Channel 2: Quarter-note bass (32 bars)")
        print("  • Channel 10: Unique drum pattern variation")
        print()
        print("Structure:")
        print("  • Bars 1-16: Original pattern")
        print("  • Bars 16-24: Pattern shifts key")
        print("  • Bars 24-32: Further shift for climax")
        print()
        print("Drum Variations:")
        for i, name in enumerate(drum_variation_names):
            print(f"  {i+1}. {name}")
        print()
        print("2014, SKINNERBOX - Python Recreation")
        
        return generated_files


def main():
    """Main function to run the generator"""
    generator = Sting64Generator()
    
    # Generate 5 MIDI files as requested
    generator.generate_batch(num_files=5)
    
    print("\nTip: Import these into your DAW and assign a TB-303 emulator")
    print("     to Channel 1 for authentic acid sound!")
    print("\nRemember: 'it is highly irresponsible to swing an acid pattern' ;)")


if __name__ == "__main__":
    main()
