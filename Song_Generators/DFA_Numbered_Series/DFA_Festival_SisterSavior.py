#!/usr/bin/env python3
"""
FESTIVAL TECHNO BANGER GENERATOR - SISTER SAVIOUR DESTROYER
============================================================
Transforms "The Rapture - Sister Saviour" into a peak-time festival destroyer
Original: 117 BPM D minor → Festival: 134 BPM D minor CRUSHER
Target: Maximum crowd destruction and dancefloor annihilation
"""

from midiutil import MIDIFile
import random
import math
import os

def create_festival_destroyer():
    """Generate peak-time festival destroyer based on Sister Saviour"""
    
    # FESTIVAL DESTROYER CONFIGURATION
    bpm = 134  # Peak-time festival energy
    key = "Dm"  # Keep original key but AMPLIFY IT
    filename = "SISTRCHRdm134.mid"  # 8 chars max + key + bpm
    
    # Create 4-track festival weapon
    midi = MIDIFile(4, file_format=1)
    
    # AGGRESSIVE track setup
    track_names = ["SCREAMING_STABS", "CRUSHING_BASS", "FESTIVAL_PERC", "POUNDING_DRUMS"]
    
    for track in range(4):
        midi.addTrackName(track, 0, track_names[track])
        midi.addTempo(track, 0, bpm)
    
    # FESTIVAL WEAPON ARSENAL
    festival_drums = {
        'KICK': 36,        # CHEST-CRUSHING 4/4
        'SNARE': 38,       # EXPLOSIVE backbeat  
        'CLAP': 39,        # STADIUM claps
        'CLOSED_HAT': 42,  # MACHINE-GUN 16ths
        'OPEN_HAT': 46,    # AGGRESSIVE crashes
        'CRASH': 49,       # SECTION destroyer
        'RIDE': 51,        # DRIVING layer
        'LOW_TOM': 43,     # THUNDEROUS fills
        'HIGH_TOM': 50,    # RAPID-FIRE accents
        'TAMBOURINE': 54,  # FESTIVAL energy
        'COWBELL': 56,     # PEAK-TIME madness
        'SPLASH': 55       # CUTTING accents
    }
    
    # FESTIVAL INSTRUMENTS (0-25 only)
    instruments = {
        'lead': 4,   # Electric Piano - SCREAMING stabs
        'bass': 18,  # Rock Organ - CRUSHING low end
        'perc': 14   # Tubular Bells - DRIVING percussion
    }
    
    # Set instruments for festival destruction
    midi.addProgramChange(0, 0, 0, instruments['lead'])   # STAB channel
    midi.addProgramChange(1, 1, 0, instruments['bass'])   # CRUSH channel  
    midi.addProgramChange(2, 2, 0, instruments['perc'])   # DRIVE channel
    # Channel 9 (drums) uses built-in kit
    
    # FESTIVAL STRUCTURE - NO MERCY
    total_bars = 128
    sections = {
        'BLAST': (0, 16),      # IMMEDIATE ENERGY - NO INTRO
        'BUILD_1': (16, 32),   # CROWD PREPARATION
        'DESTROY': (32, 64),   # PEAK MAYHEM - CROWD LOSES MINDS
        'BREATH': (64, 72),    # 8-BAR RECOVERY (keep kick!)
        'BUILD_2': (72, 88),   # FINAL PREPARATION - MORE AGGRESSIVE
        'ANNIHILATE': (88, 128) # FESTIVAL CLIMAX - TOTAL DESTRUCTION
    }
    
    # D MINOR FESTIVAL CHORD PROGRESSION (amplified from original)
    dm_chords = [
        [62, 65, 69],  # Dm (D-F-A) - ROOT POWER
        [62, 65, 69],  # Dm - SUSTAINED AGGRESSION
        [67, 70, 74],  # Gm (G-Bb-D) - TENSION BUILD
        [60, 64, 67]   # Bb (Bb-D-F) - RELEASE & POWER
    ]
    
    # BASS LINE from original (FESTIVAL AMPLIFIED)
    festival_bass = [
        26, 26, 26, 26,  # D1 - FOUNDATION CRUSHER
        29, 29, 31, 31,  # F1-G1 - MOVEMENT POWER
        26, 26, 29, 29,  # D1-F1 - RHYTHMIC DRIVE
        24, 24, 26, 26   # C1-D1 - SUB-BASS DESTRUCTION
    ]
    
    print("🔥 GENERATING FESTIVAL DESTROYER: SISTER SAVIOUR CRUSHER 🔥")
    print(f"Target: {bpm} BPM {key} - PEAK-TIME MAYHEM")
    
    # GENERATE FESTIVAL SECTIONS
    for section_name, (start_bar, end_bar) in sections.items():
        print(f"\n⚡ {section_name}: Bars {start_bar}-{end_bar}")
        
        for bar in range(start_bar, end_bar):
            time = bar * 4  # 4 beats per bar
            position = bar / total_bars
            
            # SECTION-SPECIFIC ENERGY LEVELS
            if section_name == 'BLAST':
                energy = 0.8 + (position * 0.2)  # 80-100% immediate
                add_blast_elements(midi, bar, time, energy, dm_chords, festival_bass, festival_drums)
                
            elif section_name == 'BUILD_1':
                energy = 0.6 + (((bar - 16) / 16) * 0.3)  # 60-90% building
                add_build_elements(midi, bar, time, energy, dm_chords, festival_bass, festival_drums, 1)
                
            elif section_name == 'DESTROY':
                energy = 0.9 + (random.random() * 0.1)  # 90-100% chaos
                add_destroy_elements(midi, bar, time, energy, dm_chords, festival_bass, festival_drums)
                
            elif section_name == 'BREATH':
                energy = 0.4 + (random.random() * 0.2)  # 40-60% recovery
                add_breath_elements(midi, bar, time, energy, festival_bass, festival_drums)
                
            elif section_name == 'BUILD_2':
                build_progress = (bar - 72) / 16
                energy = 0.5 + (build_progress * 0.5)  # 50-100% final build
                add_build_elements(midi, bar, time, energy, dm_chords, festival_bass, festival_drums, 2)
                
            elif section_name == 'ANNIHILATE':
                energy = 0.95 + (random.random() * 0.05)  # 95-100% destruction
                add_annihilate_elements(midi, bar, time, energy, dm_chords, festival_bass, festival_drums)
            
            # AGGRESSIVE CC AUTOMATION - EVERY SINGLE BAR
            add_festival_automation(midi, bar, time, section_name, position)
    
    # SAVE FESTIVAL DESTROYER
    output_dir = "Output/Festival_Destroyers"
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, "wb") as output_file:
        midi.writeFile(output_file)
    
    print(f"\n🎆 FESTIVAL DESTROYER COMPLETE! 🎆")
    print(f"File: {filepath}")
    print(f"Weapon: {bpm} BPM {key} CRUSHER")
    print(f"Target: 50,000+ CROWD DESTRUCTION")
    print(f"Energy: RELENTLESS PEAK-TIME MAYHEM")
    
    return filepath

def add_blast_elements(midi, bar, time, energy, chords, bass_notes, drums):
    """BLAST section - IMMEDIATE FESTIVAL ENERGY from beat 1"""
    velocity_base = int(80 + (energy * 47))  # 80-127 range
    
    # POUNDING 4/4 KICK - NEVER STOPS
    for beat in range(4):
        beat_time = time + beat
        midi.addNote(3, 9, drums['KICK'], beat_time, 1, velocity_base)
    
    # CRUSHING BASS from bar 4
    if bar >= 4:
        bass_note = bass_notes[bar % len(bass_notes)]
        for beat in range(0, 4, 2):  # On beats 1 & 3
            midi.addNote(1, 1, bass_note, time + beat, 1.5, velocity_base - 10)
    
    # SCREAMING STABS from bar 8  
    if bar >= 8:
        chord = chords[bar % len(chords)]
        # Two octaves UP for festival cutting power
        festival_chord = [note + 24 for note in chord]
        for note in festival_chord:
            midi.addNote(0, 0, note, time, 0.5, velocity_base)
            midi.addNote(0, 0, note, time + 2, 0.5, velocity_base)  # On 1 & 3
    
    # MACHINE-GUN HATS
    if bar >= 2:
        for sixteenth in range(16):
            hat_time = time + (sixteenth * 0.25)
            hat_vel = velocity_base - 20 if sixteenth % 4 == 0 else velocity_base - 40
            midi.addNote(3, 9, drums['CLOSED_HAT'], hat_time, 0.2, hat_vel)

def add_build_elements(midi, bar, time, energy, chords, bass_notes, drums, build_num):
    """BUILD sections - CROWD PREPARATION with rising intensity"""
    velocity_base = int(60 + (energy * 67))
    
    # RELENTLESS KICK continues
    for beat in range(4):
        midi.addNote(3, 9, drums['KICK'], time + beat, 1, velocity_base)
    
    # EXPLOSIVE SNARE on 2 & 4
    midi.addNote(3, 9, drums['SNARE'], time + 1, 1, velocity_base)
    midi.addNote(3, 9, drums['SNARE'], time + 3, 1, velocity_base)
    
    # CRUSHING BASS - every beat during builds
    bass_note = bass_notes[bar % len(bass_notes)]
    for beat in range(4):
        midi.addNote(1, 1, bass_note, time + beat, 0.8, velocity_base)
    
    # STAB PATTERN builds complexity
    chord = chords[bar % len(chords)]
    festival_chord = [note + 24 for note in chord]
    
    if build_num == 1:
        # Build 1: Every 2 beats
        for beat in [0, 2]:
            for note in festival_chord:
                midi.addNote(0, 0, note, time + beat, 0.5, velocity_base)
    else:
        # Build 2: MORE AGGRESSIVE - every beat
        for beat in range(4):
            for note in festival_chord:
                midi.addNote(0, 0, note, time + beat, 0.3, velocity_base + 10)
    
    # ADD PERCUSSION LAYERS every 4 bars
    build_progress = bar % 16
    if build_progress >= 4:
        # Add RIDE for drive
        for beat in range(0, 4, 2):
            midi.addNote(3, 9, drums['RIDE'], time + beat, 1, velocity_base - 20)
    
    if build_progress >= 8:
        # Add TAMBOURINE for festival energy
        for beat in range(4):
            midi.addNote(3, 9, drums['TAMBOURINE'], time + beat + 0.5, 0.5, velocity_base - 30)
    
    if build_progress >= 12:
        # Add COWBELL for peak-time madness
        midi.addNote(3, 9, drums['COWBELL'], time + 1.5, 0.5, velocity_base - 10)
        midi.addNote(3, 9, drums['COWBELL'], time + 3.5, 0.5, velocity_base - 10)

def add_destroy_elements(midi, bar, time, energy, chords, bass_notes, drums):
    """DESTROY section - PEAK MAYHEM where crowd loses their minds"""
    velocity_base = int(90 + (energy * 37))  # 90-127 MAX POWER
    
    # CRUSHING 4/4 KICK - EARTH SHAKING
    for beat in range(4):
        midi.addNote(3, 9, drums['KICK'], time + beat, 1, 127)  # MAX VELOCITY
    
    # EXPLOSIVE SNARE/CLAP combo
    for beat in [1, 3]:
        midi.addNote(3, 9, drums['SNARE'], time + beat, 1, 127)
        midi.addNote(3, 9, drums['CLAP'], time + beat + 0.1, 0.8, velocity_base)
    
    # SUB-BASS DESTRUCTION - octave doubled
    bass_note = bass_notes[bar % len(bass_notes)]
    for beat in range(4):
        # Original bass
        midi.addNote(1, 1, bass_note, time + beat, 1, velocity_base)
        # Sub octave for festival subs
        midi.addNote(1, 1, bass_note - 12, time + beat, 1, velocity_base - 10)
    
    # SCREAMING STAB MAYHEM - multiple layers
    chord = chords[bar % len(chords)]
    festival_chord = [note + 24 for note in chord]
    high_chord = [note + 12 for note in festival_chord]
    
    # Layer 1: Main stabs every beat
    for beat in range(4):
        for note in festival_chord:
            midi.addNote(0, 0, note, time + beat, 0.4, velocity_base)
    
    # Layer 2: High octave on 1 & 3
    for beat in [0, 2]:
        for note in high_chord:
            midi.addNote(0, 0, note, time + beat, 0.3, velocity_base - 20)
    
    # PERCUSSION ARMY - all elements firing
    hat_pattern = [0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2, 2.25, 2.5, 2.75, 3, 3.25, 3.5, 3.75]
    for offset in hat_pattern:
        hat_vel = 127 if offset % 1 == 0 else velocity_base - 30
        midi.addNote(3, 9, drums['CLOSED_HAT'], time + offset, 0.2, hat_vel)
    
    # FESTIVAL ENERGY layers
    midi.addNote(3, 9, drums['RIDE'], time, 4, velocity_base - 20)  # Sustained ride
    midi.addNote(2, 2, drums['TAMBOURINE'], time + 0.5, 0.5, velocity_base)
    midi.addNote(2, 2, drums['TAMBOURINE'], time + 2.5, 0.5, velocity_base)
    
    # Random CRASH for impact
    if random.random() > 0.7:
        midi.addNote(3, 9, drums['CRASH'], time, 2, 127)

def add_breath_elements(midi, bar, time, energy, bass_notes, drums):
    """BREATH section - 8-bar recovery but KEEP THE KICK GOING"""
    velocity_base = int(50 + (energy * 40))
    
    # KICK NEVER STOPS - festival rule #1
    for beat in range(4):
        midi.addNote(3, 9, drums['KICK'], time + beat, 1, velocity_base + 20)
    
    # Minimal bass to keep foundation
    bass_note = bass_notes[bar % len(bass_notes)]
    midi.addNote(1, 1, bass_note, time, 2, velocity_base)
    midi.addNote(1, 1, bass_note, time + 2, 2, velocity_base)
    
    # Sparse hats for texture
    midi.addNote(3, 9, drums['CLOSED_HAT'], time + 0.5, 0.2, velocity_base - 20)
    midi.addNote(3, 9, drums['CLOSED_HAT'], time + 2.5, 0.2, velocity_base - 20)

def add_annihilate_elements(midi, bar, time, energy, chords, bass_notes, drums):
    """ANNIHILATE section - FESTIVAL CLIMAX - TOTAL CROWD DESTRUCTION"""
    velocity_base = 127  # MAXIMUM DESTRUCTION
    
    # DEVASTATING 4/4 KICK
    for beat in range(4):
        midi.addNote(3, 9, drums['KICK'], time + beat, 1, 127)
        # Double kick for extra impact
        midi.addNote(3, 9, drums['KICK'], time + beat + 0.05, 0.95, 100)
    
    # EXPLOSIVE SNARE MAYHEM
    for beat in [1, 3]:
        midi.addNote(3, 9, drums['SNARE'], time + beat, 1, 127)
        midi.addNote(3, 9, drums['CLAP'], time + beat + 0.1, 0.8, 120)
        # Add tom fills randomly
        if random.random() > 0.6:
            midi.addNote(3, 9, drums['HIGH_TOM'], time + beat + 0.5, 0.5, 100)
    
    # CRUSHING BASS DESTRUCTION - triple layer
    bass_note = bass_notes[bar % len(bass_notes)]
    for beat in range(4):
        midi.addNote(1, 1, bass_note, time + beat, 0.8, 127)          # Main bass
        midi.addNote(1, 1, bass_note - 12, time + beat, 0.8, 110)     # Sub octave
        midi.addNote(1, 1, bass_note + 12, time + beat, 0.6, 90)      # High octave
    
    # SCREAMING STAB CHAOS - maximum layers
    chord = chords[bar % len(chords)]
    festival_chord = [note + 24 for note in chord]
    high_chord = [note + 12 for note in festival_chord]
    higher_chord = [note + 24 for note in festival_chord]
    
    # Triple stab layers for maximum impact
    for beat in range(4):
        # Layer 1: Main festival stabs
        for note in festival_chord:
            midi.addNote(0, 0, note, time + beat, 0.3, 127)
        
        # Layer 2: High octave accents
        for note in high_chord:
            midi.addNote(0, 0, note, time + beat, 0.25, 100)
        
        # Layer 3: Screaming high notes on strong beats
        if beat % 2 == 0:
            for note in higher_chord:
                midi.addNote(0, 0, note, time + beat, 0.2, 80)
    
    # PERCUSSION ANNIHILATION - everything firing
    # Machine gun hats
    for sixteenth in range(16):
        hat_time = time + (sixteenth * 0.25)
        midi.addNote(3, 9, drums['CLOSED_HAT'], hat_time, 0.2, 120)
    
    # Open hat crashes
    for beat in [0.75, 2.75]:
        midi.addNote(3, 9, drums['OPEN_HAT'], time + beat, 0.5, 127)
    
    # Continuous ride
    midi.addNote(3, 9, drums['RIDE'], time, 4, 90)
    
    # Festival energy percussion
    midi.addNote(2, 2, drums['TAMBOURINE'], time + 0.5, 0.5, 120)
    midi.addNote(2, 2, drums['TAMBOURINE'], time + 1.5, 0.5, 120)
    midi.addNote(2, 2, drums['TAMBOURINE'], time + 2.5, 0.5, 120)
    midi.addNote(2, 2, drums['TAMBOURINE'], time + 3.5, 0.5, 120)
    
    # COWBELL MADNESS
    midi.addNote(3, 9, drums['COWBELL'], time + 1, 0.5, 110)
    midi.addNote(3, 9, drums['COWBELL'], time + 3, 0.5, 110)
    
    # Random crash impacts
    if random.random() > 0.5:
        crash_time = time + random.choice([0, 2])
        midi.addNote(3, 9, drums['CRASH'], crash_time, 1, 127)

def add_festival_automation(midi, bar, time, section, position):
    """AGGRESSIVE CC automation - EVERY SINGLE BAR for maximum festival impact"""
    
    # CC74: SCREAMING Filter Cutoff on Channel 0 (Lead Stabs)
    # CC71: CRUSHING Filter Resonance on Channel 1 (Bass Destruction)  
    # CC91: FESTIVAL Reverb on Channel 0 (Stadium sound)
    # CC93: DELAY Feedback on Channel 1 (Echo madness)
    
    if section == 'BLAST':
        # IMMEDIATE AGGRESSION - 60-100 range
        cc74_value = int(60 + random.randint(0, 40))
        cc71_value = int(70 + random.randint(0, 57))
        cc91_value = int(50 + random.randint(0, 30))  # Moderate reverb
        
    elif section == 'BUILD_1' or section == 'BUILD_2':
        # RAPID 16th note sweeps for builds
        build_intensity = 2 if section == 'BUILD_2' else 1
        
        for sixteenth in range(16):
            sweep_time = time + (sixteenth * 0.25)
            # Rising sweep values
            sweep_progress = sixteenth / 16
            
            cc74_sweep = int(40 + (sweep_progress * 87 * build_intensity))
            cc71_sweep = int(30 + (sweep_progress * 97 * build_intensity))
            
            midi.addControllerEvent(0, 0, sweep_time, 74, min(127, cc74_sweep))
            midi.addControllerEvent(1, 1, sweep_time, 71, min(127, cc71_sweep))
        
        # Stadium reverb increases in builds
        cc91_value = int(60 + (position * 67))
        
    elif section == 'DESTROY':
        # FULL DESTRUCTION - 80-127 range
        cc74_value = int(80 + random.randint(0, 47))
        cc71_value = int(90 + random.randint(0, 37))
        cc91_value = int(80 + random.randint(0, 47))  # Full stadium reverb
        cc93_value = int(70 + random.randint(0, 57))  # Delay madness
        
        # Add delay feedback for chaos
        midi.addControllerEvent(1, 1, time, 93, cc93_value)
        
    elif section == 'BREATH':
        # RECOVERY - lower but keep some energy
        cc74_value = int(30 + random.randint(0, 30))
        cc71_value = int(40 + random.randint(0, 40))
        cc91_value = int(20 + random.randint(0, 30))
        
    elif section == 'ANNIHILATE':
        # MAXIMUM DESTRUCTION - 90-127 range
        cc74_value = int(90 + random.randint(0, 37))
        cc71_value = int(100 + random.randint(0, 27))
        cc91_value = int(90 + random.randint(0, 37))
        cc93_value = int(80 + random.randint(0, 47))
        
        # Full delay chaos
        midi.addControllerEvent(1, 1, time, 93, cc93_value)
        
        # Additional modulation for total chaos
        cc_mod = int(100 + random.randint(0, 27))
        midi.addControllerEvent(0, 0, time + 2, 74, cc_mod)  # Mid-bar filter hit
    
    # Apply main CC automation (except during rapid sweeps)
    if section not in ['BUILD_1', 'BUILD_2']:
        midi.addControllerEvent(0, 0, time, 74, cc74_value)  # Filter cutoff
        midi.addControllerEvent(1, 1, time, 71, cc71_value)  # Resonance
        midi.addControllerEvent(0, 0, time, 91, cc91_value)  # Stadium reverb

if __name__ == "__main__":
    print("🎆 FESTIVAL TECHNO BANGER GENERATOR - SISTER SAVIOUR DESTROYER 🎆")
    print("Converting The Rapture into PEAK-TIME FESTIVAL MAYHEM")
    print("Target: MAXIMUM CROWD DESTRUCTION")
    
    try:
        filepath = create_festival_destroyer()
        print(f"\n✅ SUCCESS! Festival destroyer saved to: {filepath}")
        print("\n🔥 TRACK ANALYSIS:")
        print("- Original: 117 BPM laid-back → Festival: 134 BPM CRUSHER")
        print("- Key: D minor maintained but FESTIVAL AMPLIFIED")
        print("- Energy: Transformed from chill to RELENTLESS PEAK-TIME")
        print("- Crowd Impact: DESIGNED FOR 50,000+ FESTIVAL DESTRUCTION")
        print("\n⚡ FESTIVAL FEATURES:")
        print("- POUNDING 4/4 that never stops")
        print("- SCREAMING stabs cut through massive sound systems")
        print("- CRUSHING sub-bass for festival subs")
        print("- RAPID CC automation every bar")
        print("- Multiple percussion layers for maximum energy")
        print("- Built-in crowd control moments")
        print("\n🎯 GUARANTEED TO DESTROY FESTIVAL CROWDS! 🎯")
        
    except Exception as e:
        print(f"❌ Error creating festival destroyer: {e}")
        print("Check file permissions and try again!")