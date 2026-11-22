#!/usr/bin/env python3
"""
The Cure "Heaven" Trip Hop Generator
Transforms the atmospheric gothic essence into hypnotic downtempo
BPM: 85 (classic trip hop tempo)
Key: Em (dark, melancholic)
Filename: cureheavEm85.mid
"""

from midiutil import MIDIFile
import os
import random
import math

def create_cure_heaven_trip_hop():
    # Track setup - 4 tracks, format 1
    midi = MIDIFile(4, file_format=1)
    
    # Configuration
    bpm = 85  # Classic trip hop tempo for atmospheric gothic transformation
    key = "Em"  # Dark, melancholic minor key matching The Cure's mood
    filename = "cureheavEm85.mid"
    
    # Track configuration
    tracks = {
        0: {"name": "Atmospheric Pad", "channel": 0, "instrument": 2},  # Warm electric piano for gothic atmosphere
        1: {"name": "Bass", "channel": 1, "instrument": 1},  # Bright acoustic piano for deep bass
        2: {"name": "Rhodes", "channel": 2, "instrument": 4},  # Electric Piano 1 for melodic elements
        3: {"name": "Drums", "channel": 9, "instrument": 0}   # Standard drum kit
    }
    
    # Initialize tracks
    for track_num, track_info in tracks.items():
        midi.addTrackName(track_num, 0, track_info["name"])
        midi.addTempo(track_num, 0, bpm)
        if track_num != 3:  # Don't set program for drums (channel 9)
            midi.addProgramChange(track_num, track_info["channel"], 0, track_info["instrument"])
    
    # Song structure (64 bars total, 4/4 time)
    total_bars = 64
    beats_per_bar = 4
    
    # The Cure "Heaven" inspired chord progression in Em
    # Gothic minor progression with suspended chords
    chords = {
        "Em": [64, 67, 71],      # E minor (root)
        "C": [60, 64, 67],       # C major (relative major)
        "G": [67, 71, 74],       # G major (dominant of relative)
        "Am": [57, 60, 64],      # A minor (subdominant)
        "D": [62, 66, 69],       # D major (leading to Em)
        "Bm": [59, 62, 66],      # B minor (darker variant)
        "F#dim": [66, 69, 72]    # F# diminished (gothic tension)
    }
    
    # Atmospheric pad progression (The Cure's layered guitar sound)
    pad_progression = [
        ("Em", 8), ("C", 4), ("G", 4),
        ("Am", 6), ("D", 2), ("Em", 8),
        ("Bm", 4), ("F#dim", 4), ("Em", 8)
    ]
    
    # Bass patterns - deep, dubby trip hop style
    bass_pattern_a = [
        (40, 1, 127), (None, 0.5, 0), (40, 0.5, 100),  # E root with ghost
        (None, 1, 0), (43, 1, 110), (None, 1, 0)          # G accent
    ]
    
    bass_pattern_b = [
        (36, 1.5, 127), (None, 0.5, 0),                # C root held longer
        (40, 0.5, 90), (None, 0.5, 0),                 # E ghost note
        (43, 1, 120), (None, 1, 0)                     # G finish
    ]
    
    # Trip hop drum patterns (8 allowed sounds only)
    # 36=kick, 38=snare, 37=rimshot, 42=closed_hat, 46=open_hat, 49=crash, 51=ride, 54=tambourine
    
    drum_pattern_verse = [
        (36, 1, 127),           # Kick on 1
        (42, 0.5, 60),          # Closed hat
        (37, 0.5, 40),          # Rim ghost
        (42, 0.5, 65),          # Closed hat
        (38, 1, 120),           # Snare on 3
        (42, 0.5, 55),          # Closed hat
        (37, 0.25, 30),         # Rim ghost
        (42, 0.25, 70)          # Closed hat
    ]
    
    drum_pattern_chorus = [
        (36, 1, 127),           # Kick
        (42, 0.33, 70),         # Hat triplet
        (42, 0.33, 65),
        (42, 0.34, 75),
        (38, 0.5, 125),         # Snare
        (46, 0.5, 80),          # Open hat
        (36, 0.5, 100),         # Kick
        (51, 1, 90)             # Ride bell
    ]
    
    # Rhodes melody - ethereal interpretation of Heaven's main motif
    rhodes_melody = [
        (79, 2, 85),    # G high - opening motif
        (76, 1, 80),    # E
        (74, 1, 75),    # D
        (72, 2, 90),    # C - resolution
        (71, 1, 70),    # B
        (69, 1, 85),    # A
        (67, 2, 95)     # G - return
    ]
    
    # Generate music sections
    current_bar = 0
    
    # SECTION 1: Intro (8 bars) - Bass starts immediately for hypnotic groove
    for bar in range(8):
        beat_time = current_bar * 4
        
        # Deep bass foundation from the start
        if bar % 2 == 0:
            add_bass_pattern(midi, 1, beat_time, bass_pattern_a, 1.0)
        else:
            add_bass_pattern(midi, 1, beat_time, bass_pattern_b, 0.8)
        
        # Subtle atmospheric pad enters bar 4
        if bar >= 4:
            chord_notes = chords["Em"]
            for i, note in enumerate(chord_notes):
                midi.addNote(0, 0, note-12, beat_time + i*0.1, 3.8, 60-i*5)  # One octave down, staggered
        
        current_bar += 1
    
    # SECTION 2: Verse 1 (16 bars) - Full arrangement
    for bar in range(16):
        beat_time = current_bar * 4
        
        # Drums enter with hypnotic pattern
        add_drum_pattern(midi, 3, beat_time, drum_pattern_verse)
        
        # Bass continues the groove
        pattern = bass_pattern_a if bar % 4 < 2 else bass_pattern_b
        add_bass_pattern(midi, 1, beat_time, pattern, 0.9)
        
        # Atmospheric pad chord progression
        chord_index = bar % len(pad_progression)
        chord_name = pad_progression[chord_index][0]
        chord_notes = chords[chord_name]
        
        for i, note in enumerate(chord_notes):
            midi.addNote(0, 0, note-12, beat_time, 3.8, 65-i*3)
        
        # Rhodes melody enters halfway through verse
        if bar >= 8:
            melody_index = (bar - 8) % len(rhodes_melody)
            note, duration, velocity = rhodes_melody[melody_index]
            midi.addNote(2, 2, note, beat_time, duration, velocity-10)
        
        current_bar += 1
    
    # SECTION 3: Bridge (8 bars) - Atmospheric breakdown
    for bar in range(8):
        beat_time = current_bar * 4
        
        # Minimal drums with tambourine texture
        if bar % 2 == 0:
            midi.addNote(3, 9, 36, beat_time, 0.5, 100)      # Kick
            midi.addNote(3, 9, 54, beat_time + 2, 0.5, 70)   # Tambourine on 3
        
        # Bass drops out for atmospheric space
        if bar >= 4:
            add_bass_pattern(midi, 1, beat_time, bass_pattern_b, 0.6)
        
        # Pad with gothic suspended chords
        if bar % 2 == 0:
            sus_chord = [64, 69, 71]  # Em(add4)
        else:
            sus_chord = [60, 65, 67]  # C(add4)
        
        for i, note in enumerate(sus_chord):
            midi.addNote(0, 0, note-12, beat_time, 7.8, 50-i*2)
        
        current_bar += 1
    
    # SECTION 4: Chorus (16 bars) - Peak intensity
    for bar in range(16):
        beat_time = current_bar * 4
        
        # Full drum pattern with more complexity
        add_drum_pattern(midi, 3, beat_time, drum_pattern_chorus)
        
        # Bass more active with both patterns
        if bar % 3 == 0:
            add_bass_pattern(midi, 1, beat_time, bass_pattern_a, 1.0)
        else:
            add_bass_pattern(midi, 1, beat_time, bass_pattern_b, 0.9)
        
        # Pad progression more dramatic
        prog_index = bar % 4
        if prog_index == 0:
            chord_notes = chords["Em"]
        elif prog_index == 1:
            chord_notes = chords["C"]
        elif prog_index == 2:
            chord_notes = chords["G"]
        else:
            chord_notes = chords["Am"]
        
        for i, note in enumerate(chord_notes):
            midi.addNote(0, 0, note-12, beat_time, 3.8, 75-i*3)
        
        # Rhodes plays full melody
        melody_index = bar % len(rhodes_melody)
        note, duration, velocity = rhodes_melody[melody_index]
        midi.addNote(2, 2, note, beat_time, duration, velocity)
        
        current_bar += 1
    
    # SECTION 5: Outro (16 bars) - Atmospheric fade
    for bar in range(16):
        beat_time = current_bar * 4
        fade_factor = 1.0 - (bar / 16) * 0.6  # Gradual fade
        
        # Drums become more sparse
        if bar < 8:
            add_drum_pattern(midi, 3, beat_time, drum_pattern_verse, fade_factor)
        else:
            # Just kick and rim shots
            midi.addNote(3, 9, 36, beat_time, 0.5, int(100 * fade_factor))
            midi.addNote(3, 9, 37, beat_time + 2, 0.5, int(60 * fade_factor))
        
        # Bass fades gradually
        pattern = bass_pattern_a if bar % 2 == 0 else bass_pattern_b
        add_bass_pattern(midi, 1, beat_time, pattern, fade_factor * 0.8)
        
        # Pad holds final Em chord
        for i, note in enumerate([64, 67, 71]):
            velocity = int((65-i*5) * fade_factor)
            if velocity > 10:
                midi.addNote(0, 0, note-12, beat_time, 3.8, velocity)
        
        current_bar += 1
    
    # Add CC automation for trip hop filter movements
    add_cc_automation(midi, total_bars)
    
    # Create output directory and save
    output_dir = "Output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, 'wb') as output_file:
        midi.writeFile(output_file)
    
    return filepath, bpm, key

def add_bass_pattern(midi, track, start_time, pattern, velocity_factor=1.0):
    """Add bass pattern with swing timing"""
    current_time = start_time
    for note, duration, velocity in pattern:
        if note is not None:
            adjusted_velocity = int(velocity * velocity_factor)
            midi.addNote(track, 1, note, current_time, duration, adjusted_velocity)
        current_time += duration

def add_drum_pattern(midi, track, start_time, pattern, velocity_factor=1.0):
    """Add drum pattern with precise timing"""
    current_time = start_time
    for note, duration, velocity in pattern:
        adjusted_velocity = int(velocity * velocity_factor)
        midi.addNote(track, 9, note, current_time, duration, adjusted_velocity)
        current_time += duration

def add_cc_automation(midi, total_bars):
    """Add trip hop appropriate CC automation every 2 bars"""
    
    for bar in range(0, total_bars, 2):  # Every 2 bars for slower automation
        time = bar * 4
        position = bar / total_bars
        
        # Determine section for appropriate CC values
        if position < 0.125:  # Intro (0-8 bars)
            cc74_value = int(20 + position * 200)  # Filter opens slowly
            cc71_value = int(15 + position * 150)  # Low resonance
        elif position < 0.375:  # Verse (8-24 bars)  
            section_progress = (position - 0.125) / 0.25
            cc74_value = int(40 + section_progress * 30)  # Gradual opening
            cc71_value = int(30 + section_progress * 25)
        elif position < 0.5:  # Bridge (24-32 bars)
            cc74_value = int(25 + (position - 0.375) * 80)  # Return to atmospheric
            cc71_value = int(20 + (position - 0.375) * 60)
        elif position < 0.75:  # Chorus (32-48 bars)
            section_progress = (position - 0.5) / 0.25
            cc74_value = int(70 + section_progress * 40)  # Most open
            cc71_value = int(50 + section_progress * 30)
        else:  # Outro (48-64 bars)
            fade_progress = (position - 0.75) / 0.25
            cc74_value = int(80 - fade_progress * 60)  # Fade to filtered
            cc71_value = int(60 - fade_progress * 45)
        
        # Clamp values to MIDI range
        cc74_value = max(0, min(127, cc74_value))
        cc71_value = max(0, min(127, cc71_value))
        
        # Add CC events
        midi.addControllerEvent(0, 0, time, 74, cc74_value)  # Pad filter cutoff
        midi.addControllerEvent(1, 1, time, 71, cc71_value)  # Bass resonance

def main():
    print("Generating The Cure 'Heaven' Trip Hop Interpretation...")
    print("Transforming gothic atmosphere into hypnotic downtempo...")
    
    filepath, bpm, key = create_cure_heaven_trip_hop()
    
    print(f"\n✓ Trip Hop MIDI Generated Successfully!")
    print(f"File: {filepath}")
    print(f"BPM: {bpm} (classic trip hop tempo)")
    print(f"Key: {key} (dark, melancholic)")
    print(f"Style: Atmospheric gothic trip hop")
    
    print(f"\nMusical Interpretation:")
    print(f"- Transformed The Cure's ethereal guitar atmospherics into ambient pads")
    print(f"- Deep, dubby bassline establishes hypnotic groove from the start")
    print(f"- Trip hop drums with ghost notes and polyrhythmic elements")
    print(f"- Gothic chord progressions adapted for downtempo context")
    print(f"- CC automation creates characteristic filter sweeps")
    print(f"- Maintains the melancholic, otherworldly essence of 'Heaven'")
    
    return filepath

if __name__ == "__main__":
    main()