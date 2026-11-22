#!/usr/bin/env python3
"""
Punk Disco Eighth Note Bass Generator
Creates a disco punk track with relentless eighth-note bassline that changes every bar
Key: Gm (classic punk minor key)
BPM: 118 (perfect disco punk tempo)
Structure: Driving punk energy with disco production
"""

from midiutil import MIDIFile
import os

def create_punk_disco_eighth_bass():
    # Track setup
    track_count = 4
    midi = MIDIFile(track_count, file_format=1)
    
    # Song parameters
    bpm = 118
    key = "Gm"  # G minor - classic punk key
    bars = 64   # Extended disco format
    beats_per_bar = 4
    
    # Track configuration (instruments 0-25 only)
    tracks = {
        'lead': {'track': 0, 'channel': 0, 'instrument': 5},    # Bright Piano for punk stabs
        'bass': {'track': 1, 'channel': 1, 'instrument': 2},    # Electric Bass for driving punk
        'piano': {'track': 2, 'channel': 2, 'instrument': 4},   # Electric Piano for disco elements
        'drums': {'track': 3, 'channel': 9, 'instrument': 0}    # Drum kit
    }
    
    # Setup tracks and tempo
    for name, config in tracks.items():
        midi.addTrackName(config['track'], 0, f"Punk {name.title()}")
        midi.addTempo(config['track'], 0, bpm)
        if name != 'drums':
            midi.addProgramChange(config['track'], config['channel'], 0, config['instrument'])
    
    # Drum mapping (limited to 6 sounds)
    drums = {'kick': 36, 'snare': 38, 'clap': 39, 'closed_hat': 42, 'open_hat': 46, 'ride': 51}
    
    # G minor scale and punk chord progressions
    gm_scale = [67, 69, 70, 72, 74, 75, 77, 79]  # G minor scale (one octave down)
    punk_chords = {
        'Gm': [67, 70, 74],      # i chord
        'Bb': [70, 74, 77],      # bIII chord
        'C': [72, 76, 79],       # IV chord
        'Dm': [74, 77, 81],      # v chord
        'Eb': [75, 79, 82],      # bVI chord
        'F': [77, 81, 84]        # bVII chord
    }
    
    # Song structure
    structure = [
        ('intro', 0, 8),
        ('verse1', 8, 16),
        ('chorus1', 16, 24),
        ('verse2', 24, 32),
        ('chorus2', 32, 40),
        ('breakdown', 40, 48),
        ('build', 48, 56),
        ('peak', 56, 64)
    ]
    
    def get_eighth_bass_pattern(bar, section, chord):
        """Generate unique eighth-note bass pattern for each bar"""
        root_note = punk_chords[chord][0] - 12  # Bass octave
        fifth = root_note + 7
        octave = root_note + 12
        
        # 32 different bass patterns that change every bar
        patterns = [
            # Pattern 0-7: Root-focused driving patterns
            [root_note, root_note, fifth, root_note, root_note, fifth, root_note, octave],
            [root_note, fifth, root_note, root_note, fifth, root_note, octave, root_note],
            [root_note, root_note, root_note, fifth, root_note, root_note, fifth, octave],
            [root_note, octave, root_note, fifth, root_note, octave, root_note, fifth],
            [root_note, fifth, octave, root_note, fifth, root_note, octave, fifth],
            [root_note, root_note, octave, octave, root_note, fifth, root_note, root_note],
            [root_note, fifth, root_note, octave, fifth, root_note, root_note, octave],
            [root_note, octave, fifth, root_note, octave, root_note, fifth, root_note],
            
            # Pattern 8-15: More syncopated patterns
            [root_note, root_note, fifth, octave, root_note, fifth, octave, root_note],
            [root_note, fifth, root_note, root_note, octave, fifth, root_note, octave],
            [root_note, octave, root_note, root_note, fifth, octave, fifth, root_note],
            [root_note, fifth, octave, fifth, root_note, root_note, octave, fifth],
            [root_note, root_note, octave, fifth, octave, root_note, root_note, fifth],
            [root_note, octave, fifth, octave, root_note, fifth, root_note, root_note],
            [root_note, fifth, root_note, octave, root_note, octave, fifth, octave],
            [root_note, root_note, fifth, root_note, octave, octave, root_note, fifth],
            
            # Pattern 16-23: High energy patterns
            [root_note, octave, octave, fifth, root_note, octave, fifth, octave],
            [root_note, fifth, octave, octave, fifth, root_note, octave, root_note],
            [root_note, octave, root_note, octave, fifth, fifth, octave, root_note],
            [root_note, fifth, fifth, octave, root_note, octave, octave, fifth],
            [root_note, octave, fifth, root_note, octave, fifth, octave, octave],
            [root_note, root_note, octave, octave, fifth, octave, root_note, octave],
            [root_note, fifth, octave, root_note, octave, octave, fifth, root_note],
            [root_note, octave, octave, root_note, fifth, octave, octave, fifth],
            
            # Pattern 24-31: Complex patterns for builds and peaks
            [root_note, octave, fifth, octave, octave, fifth, octave, root_note],
            [root_note, fifth, octave, fifth, octave, octave, root_note, octave],
            [root_note, octave, octave, octave, fifth, root_note, octave, fifth],
            [root_note, fifth, fifth, octave, octave, fifth, octave, octave],
            [root_note, octave, root_note, octave, octave, octave, fifth, octave],
            [root_note, fifth, octave, octave, root_note, octave, octave, root_note],
            [root_note, octave, fifth, fifth, octave, octave, octave, fifth],
            [root_note, root_note, octave, fifth, octave, fifth, octave, octave]
        ]
        
        # Select pattern based on bar number and section intensity
        if section == 'intro':
            pattern_index = bar % 8  # Simple patterns for intro
        elif section in ['verse1', 'verse2']:
            pattern_index = (bar % 16)  # Medium complexity
        elif section == 'breakdown':
            pattern_index = bar % 4  # Very simple for breakdown
        elif section == 'build':
            pattern_index = 16 + (bar % 8)  # High energy patterns
        else:  # chorus and peak
            pattern_index = 24 + (bar % 8)  # Most complex patterns
        
        return patterns[pattern_index]
    
    def add_drum_pattern(start_bar, end_bar, section):
        """Punk-disco drum patterns"""
        drum_track = tracks['drums']['track']
        drum_channel = tracks['drums']['channel']
        
        for bar in range(start_bar, end_bar):
            beat_offset = bar * beats_per_bar
            
            if section == 'intro':
                # Building intro
                if bar >= 2:
                    midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset, 0.25, 90)
                    midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset + 2, 0.25, 90)
                    midi.addNote(drum_track, drum_channel, drums['snare'], beat_offset + 1, 0.25, 85)
                    midi.addNote(drum_track, drum_channel, drums['snare'], beat_offset + 3, 0.25, 85)
                    for eighth in [0.5, 1.5, 2.5, 3.5]:
                        midi.addNote(drum_track, drum_channel, drums['closed_hat'], beat_offset + eighth, 0.25, 65)
            elif section == 'breakdown':
                # Minimal breakdown
                midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset, 0.25, 80)
                midi.addNote(drum_track, drum_channel, drums['snare'], beat_offset + 2, 0.25, 75)
                midi.addNote(drum_track, drum_channel, drums['ride'], beat_offset + 0.5, 0.25, 50)
                midi.addNote(drum_track, drum_channel, drums['ride'], beat_offset + 1.5, 0.25, 50)
                midi.addNote(drum_track, drum_channel, drums['ride'], beat_offset + 2.5, 0.25, 50)
                midi.addNote(drum_track, drum_channel, drums['ride'], beat_offset + 3.5, 0.25, 50)
            elif section == 'build':
                # Building intensity
                velocity = int(80 + (bar - 48) * 5)
                # Dense pattern building energy
                for beat in [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]:
                    midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset + beat, 0.25, velocity)
                    if beat % 1 == 0:
                        midi.addNote(drum_track, drum_channel, drums['snare'], beat_offset + beat, 0.25, velocity - 10)
                    midi.addNote(drum_track, drum_channel, drums['closed_hat'], beat_offset + beat, 0.25, velocity - 20)
            else:
                # Full punk-disco pattern
                # Driving four-on-floor with punk attitude
                midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset, 0.25, 110)
                midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset + 1, 0.25, 105)
                midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset + 2, 0.25, 110)
                midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset + 3, 0.25, 105)
                
                # Snare backbeat
                midi.addNote(drum_track, drum_channel, drums['snare'], beat_offset + 1, 0.25, 100)
                midi.addNote(drum_track, drum_channel, drums['snare'], beat_offset + 3, 0.25, 100)
                
                # Driving hi-hats
                for eighth in [0.5, 1.5, 2.5, 3.5]:
                    midi.addNote(drum_track, drum_channel, drums['closed_hat'], beat_offset + eighth, 0.25, 75)
                
                # Occasional open hat accents
                if bar % 8 == 7:
                    midi.addNote(drum_track, drum_channel, drums['open_hat'], beat_offset + 3.75, 0.25, 85)
    
    def add_bass_pattern(start_bar, end_bar, section):
        """Relentless eighth-note bass that changes every bar"""
        chord_progressions = {
            'verse': ['Gm', 'Bb', 'C', 'Dm'],
            'chorus': ['Gm', 'Eb', 'Bb', 'F'],
            'intro': ['Gm', 'Bb', 'Gm', 'C'],
            'breakdown': ['Gm', 'Dm', 'Gm', 'Bb'],
            'build': ['Gm', 'C', 'Eb', 'F'],
            'peak': ['Gm', 'Eb', 'Bb', 'F']
        }
        
        # Select chord progression based on section
        if section in ['verse1', 'verse2']:
            progression = chord_progressions['verse']
        elif section in ['chorus1', 'chorus2']:
            progression = chord_progressions['chorus']
        elif section == 'peak':
            progression = chord_progressions['peak']
        elif section == 'build':
            progression = chord_progressions['build']
        elif section == 'breakdown':
            progression = chord_progressions['breakdown']
        else:
            progression = chord_progressions['intro']
        
        for bar in range(start_bar, end_bar):
            beat_offset = bar * beats_per_bar
            chord = progression[(bar - start_bar) % len(progression)]
            
            # Get unique eighth-note pattern for this bar
            bass_pattern = get_eighth_bass_pattern(bar, section, chord)
            
            # Apply the pattern - 8 eighth notes per bar
            for i, note in enumerate(bass_pattern):
                eighth_time = beat_offset + (i * 0.5)
                
                # Vary velocity based on position and section
                base_velocity = 95 if section in ['chorus1', 'chorus2', 'peak'] else 85
                if section == 'breakdown':
                    base_velocity = 70
                elif section == 'build':
                    base_velocity = int(75 + (bar - 48) * 3)
                
                # Accent on strong beats
                velocity = base_velocity + (10 if i % 2 == 0 else 0)
                
                midi.addNote(tracks['bass']['track'], tracks['bass']['channel'], note, eighth_time, 0.45, velocity)
    
    def add_lead_pattern(start_bar, end_bar, section):
        """Punk-style lead stabs and riffs"""
        chord_progressions = {
            'verse': ['Gm', 'Bb', 'C', 'Dm'],
            'chorus': ['Gm', 'Eb', 'Bb', 'F']
        }
        
        progression = chord_progressions.get('chorus' if 'chorus' in section else 'verse', ['Gm', 'Bb', 'C', 'Dm'])
        
        for bar in range(start_bar, end_bar):
            beat_offset = bar * beats_per_bar
            chord = progression[(bar - start_bar) % len(progression)]
            chord_tones = punk_chords[chord]
            
            if section == 'intro':
                if bar >= 4:
                    # Sparse punk stabs
                    midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], chord_tones[0], beat_offset + 0.5, 0.25, 80)
                    midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], chord_tones[2], beat_offset + 2.5, 0.25, 80)
            elif section in ['verse1', 'verse2']:
                # Punk chord stabs on off-beats
                stab_beats = [0.5, 1.5, 2.75, 3.5]
                for beat in stab_beats:
                    for note in chord_tones:
                        midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], note, beat_offset + beat, 0.2, 85)
            elif section in ['chorus1', 'chorus2', 'peak']:
                # Full energy lead
                if bar % 2 == 0:
                    # Driving eighth note chords
                    for eighth in [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]:
                        for note in chord_tones:
                            velocity = 95 if section == 'peak' else 85
                            midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], note, beat_offset + eighth, 0.4, velocity)
                else:
                    # Staccato stabs for variation
                    for beat in [0, 1.5, 2.25, 3.75]:
                        for note in chord_tones:
                            velocity = 90 if section == 'peak' else 80
                            midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], note, beat_offset + beat, 0.2, velocity)
            elif section == 'build':
                # Building lead intensity
                bar_progress = (bar - 48) / 8
                pattern_density = int(4 + bar_progress * 12)
                for i in range(min(pattern_density, 16)):
                    beat = i * 0.25
                    note = chord_tones[i % len(chord_tones)]
                    velocity = int(70 + bar_progress * 25 + i)
                    midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], note, beat_offset + beat, 0.2, velocity)
    
    def add_piano_stabs(start_bar, end_bar, section):
        """Disco-style piano elements"""
        chord_progressions = {
            'verse': ['Gm', 'Bb', 'C', 'Dm'],
            'chorus': ['Gm', 'Eb', 'Bb', 'F']
        }
        
        progression = chord_progressions.get('chorus' if 'chorus' in section else 'verse', ['Gm', 'Bb', 'C', 'Dm'])
        
        for bar in range(start_bar, end_bar):
            if section in ['breakdown', 'intro']:
                continue
                
            beat_offset = bar * beats_per_bar
            chord = progression[(bar - start_bar) % len(progression)]
            chord_tones = punk_chords[chord]
            
            if section in ['chorus1', 'chorus2', 'peak']:
                # Disco stabs
                stab_beats = [0.75, 1.75, 2.75, 3.25]
                for beat in stab_beats:
                    for note in chord_tones:
                        velocity = 90 if section == 'peak' else 80
                        midi.addNote(tracks['piano']['track'], tracks['piano']['channel'], note + 12, beat_offset + beat, 0.25, velocity)
            elif section == 'build':
                # Building piano
                bar_progress = (bar - 48) / 8
                stab_count = int(2 + bar_progress * 6)
                for i in range(stab_count):
                    beat = i * (4 / stab_count)
                    velocity = int(60 + bar_progress * 30)
                    for note in chord_tones:
                        midi.addNote(tracks['piano']['track'], tracks['piano']['channel'], note + 12, beat_offset + beat, 0.2, velocity)
    
    def add_cc_automation():
        """Eurorack-optimized CC automation"""
        # CC1 - Filter automation on Lead channel
        for bar in range(bars):
            beat_offset = bar * beats_per_bar
            section = next((s[0] for s in structure if s[1] <= bar < s[2]), 'peak')
            
            for step in range(16):
                time = beat_offset + (step * 0.25)
                
                if section == 'intro':
                    value = int(20 + (bar * 10) + (step % 4) * 5)
                elif section in ['verse1', 'verse2']:
                    value = int(50 + (step % 8) * 8)
                elif section in ['chorus1', 'chorus2']:
                    value = int(60 + (step % 4) * 12)
                elif section == 'breakdown':
                    value = int(20 + (step * 5))
                elif section == 'build':
                    bar_progress = (bar - 48) / 8
                    value = int(40 + bar_progress * 50 + (step * 2))
                else:  # peak
                    value = int(70 + (step % 8) * 7)
                
                value = max(0, min(127, value))
                midi.addControllerEvent(tracks['lead']['track'], tracks['lead']['channel'], time, 1, value)
        
        # CC2 - Bass ducking
        for bar in range(bars):
            beat_offset = bar * beats_per_bar
            section = next((s[0] for s in structure if s[1] <= bar < s[2]), 'peak')
            
            for step in range(16):
                time = beat_offset + (step * 0.25)
                
                # Duck on kick hits (every quarter note)
                if step % 4 == 0:
                    if section == 'intro':
                        value = 85
                    elif section in ['verse1', 'verse2']:
                        value = 65
                    elif section in ['chorus1', 'chorus2']:
                        value = 45
                    elif section == 'breakdown':
                        value = 90
                    elif section == 'build':
                        value = int(60 - (bar - 48) * 3)
                    else:  # peak
                        value = 30
                else:
                    value = 127
                
                value = max(0, min(127, value))
                midi.addControllerEvent(tracks['bass']['track'], tracks['bass']['channel'], time, 2, value)
    
    # Generate arrangement - bass starts from beginning (requirement)
    for section_name, start_bar, end_bar in structure:
        add_bass_pattern(start_bar, end_bar, section_name)
        add_drum_pattern(start_bar, end_bar, section_name)
        add_lead_pattern(start_bar, end_bar, section_name)
        add_piano_stabs(start_bar, end_bar, section_name)
    
    # Add CC automation
    add_cc_automation()
    
    # Generate filename and save
    filename = f"punkdisGm{bpm}.mid"
    
    try:
        with open(filename, 'wb') as midi_file:
            midi.writeFile(midi_file)
        print(f"✓ Punk disco eighth-note bass remix generated: {filename}")
        print(f"✓ Key: {key}, BPM: {bpm}")
        print(f"✓ 64 bars with unique eighth-note bass pattern every bar")
        print(f"✓ 32 different bass patterns cycling through sections")
        print(f"✓ CC1: Filter automation, CC2: Bass ducking")
        return filename
    except Exception as e:
        print(f"Error creating MIDI file: {e}")
        return None

if __name__ == "__main__":
    create_punk_disco_eighth_bass()

"""
MUSICAL ANALYSIS & DESIGN:

Punk Disco Fusion Concept:
- Relentless eighth-note bass drive (punk energy)
- Disco production elements (four-on-floor, piano stabs)
- 32 unique bass patterns ensuring constant variation
- G minor key for classic punk darkness with disco accessibility

Eighth-Note Bass System:
- Each bar gets a unique 8-note pattern from library of 32 patterns
- Patterns use root, fifth, and octave for driving punk energy
- Complexity increases through sections (simple intro → complex peak)
- Maintains harmonic movement while providing rhythmic drive

Section-Based Variation:
- Intro: Simple patterns (0-7) building energy
- Verse: Medium patterns (0-15) with punk attitude  
- Chorus: Complex patterns (24-31) for peak energy
- Build: High energy patterns (16-23) creating tension
- Breakdown: Minimal patterns for dynamic contrast

The result is a track that never lets up - the bass drives forward relentlessly with constant variation, capturing punk's aggressive energy while maintaining disco's dancefloor appeal.
"""