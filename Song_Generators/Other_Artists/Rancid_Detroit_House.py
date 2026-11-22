#!/usr/bin/env python3
"""
Rancid Detroit Disco Punk Remix Generator
Transforms Rancid's aggressive punk energy into Detroit-inspired disco punk
Key: Dm (minor key matching punk's darker edge)
BPM: 118 (mid-tempo for disco punk groove)
Structure: Preserves punk's verse/chorus energy with disco arrangements
"""

from midiutil import MIDIFile
import os

def create_rancid_detroit_remix():
    # Track setup
    track_count = 4
    midi = MIDIFile(track_count, file_format=1)
    
    # Song parameters
    bpm = 118
    key = "Dm"  # D minor - punk's aggressive darkness
    bars = 64   # Extended for disco dance format
    beats_per_bar = 4
    
    # Track configuration (instruments 0-25 only)
    tracks = {
        'lead': {'track': 0, 'channel': 0, 'instrument': 4},    # Electric Piano for stabs
        'bass': {'track': 1, 'channel': 1, 'instrument': 1},    # Bright Acoustic for punch
        'piano': {'track': 2, 'channel': 2, 'instrument': 0},   # Acoustic Grand for chords
        'drums': {'track': 3, 'channel': 9, 'instrument': 0}    # Drum kit
    }
    
    # Setup tracks and tempo
    for name, config in tracks.items():
        midi.addTrackName(config['track'], 0, f"Rancid {name.title()}")
        midi.addTempo(config['track'], 0, bpm)
        if name != 'drums':
            midi.addProgramChange(config['track'], config['channel'], 0, config['instrument'])
    
    # Drum mapping (limited to 6 sounds)
    drums = {'kick': 36, 'snare': 38, 'clap': 39, 'closed_hat': 42, 'open_hat': 46, 'ride': 51}
    
    # D minor scale and chord progressions (Rancid's punk harmonies)
    dm_scale = [62, 64, 65, 67, 69, 70, 72, 74]  # D minor scale (one octave down)
    dm_chords = {
        'Dm': [62, 65, 69],      # i chord
        'Bb': [58, 62, 65],      # bVI chord 
        'F': [65, 69, 72],       # bIII chord
        'C': [60, 64, 67],       # bVII chord
        'Gm': [67, 70, 74],      # iv chord
        'A': [69, 73, 76]        # V chord (major for tension)
    }
    
    # Song structure (adapted from punk format to disco arrangement)
    structure = [
        ('intro', 0, 8),        # Filtered intro build
        ('verse1', 8, 16),      # Main punk riff adapted
        ('chorus1', 16, 24),    # Anthem-like disco punk
        ('verse2', 24, 32),     # Variation on verse
        ('chorus2', 32, 40),    # Full energy chorus
        ('breakdown', 40, 48),  # Stripped breakdown
        ('build', 48, 56),      # Rising tension
        ('peak', 56, 64)        # Final explosive chorus
    ]
    
    def add_drum_pattern(start_bar, end_bar, section):
        """Punk-inspired drum patterns adapted for disco"""
        drum_track = tracks['drums']['track']
        drum_channel = tracks['drums']['channel']
        
        for bar in range(start_bar, end_bar):
            beat_offset = bar * beats_per_bar
            
            if section in ['intro', 'breakdown']:
                # Minimal drums for dynamics
                midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset, 0.25, 100)
                midi.addNote(drum_track, drum_channel, drums['closed_hat'], beat_offset + 0.5, 0.25, 60)
                midi.addNote(drum_track, drum_channel, drums['snare'], beat_offset + 2, 0.25, 90)
                midi.addNote(drum_track, drum_channel, drums['closed_hat'], beat_offset + 2.5, 0.25, 60)
            elif section == 'build':
                # Building intensity
                for beat in [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]:
                    velocity = int(70 + (bar - 48) * 5)  # Building volume
                    midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset + beat, 0.25, velocity)
                    if beat % 1 == 0.5:
                        midi.addNote(drum_track, drum_channel, drums['snare'], beat_offset + beat, 0.25, velocity)
            else:
                # Full punk-disco pattern
                # Kick on 1 and 3 (disco four-on-floor adapted)
                midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset, 0.25, 110)
                midi.addNote(drum_track, drum_channel, drums['kick'], beat_offset + 2, 0.25, 110)
                
                # Snare on 2 and 4 (punk backbeat)
                midi.addNote(drum_track, drum_channel, drums['snare'], beat_offset + 1, 0.25, 100)
                midi.addNote(drum_track, drum_channel, drums['snare'], beat_offset + 3, 0.25, 100)
                
                # Closed hi-hats (punk's driving eighth notes)
                for eighth in [0.5, 1.5, 2.5, 3.5]:
                    midi.addNote(drum_track, drum_channel, drums['closed_hat'], beat_offset + eighth, 0.25, 70)
                
                # Open hat accent on offbeats
                if bar % 4 == 3:
                    midi.addNote(drum_track, drum_channel, drums['open_hat'], beat_offset + 3.5, 0.25, 80)
    
    def add_bass_pattern(start_bar, end_bar, section):
        """Rancid's driving bass adapted for disco punk"""
        chord_progression = ['Dm', 'Bb', 'F', 'C'] if section in ['verse1', 'verse2'] else ['Dm', 'Gm', 'Bb', 'A']
        
        for bar in range(start_bar, end_bar):
            beat_offset = bar * beats_per_bar
            chord = chord_progression[(bar - start_bar) % len(chord_progression)]
            root_note = dm_chords[chord][0] - 12  # Bass octave
            
            if section == 'intro':
                # Filtered bass entry
                midi.addNote(tracks['bass']['track'], tracks['bass']['channel'], root_note, beat_offset, 4, 60)
            elif section == 'breakdown':
                # Minimal bass
                midi.addNote(tracks['bass']['track'], tracks['bass']['channel'], root_note, beat_offset, 1, 70)
                midi.addNote(tracks['bass']['track'], tracks['bass']['channel'], root_note + 7, beat_offset + 2, 1, 70)
            elif section == 'build':
                # Building bass intensity
                velocity = int(60 + (bar - 48) * 8)
                for beat in [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]:
                    midi.addNote(tracks['bass']['track'], tracks['bass']['channel'], root_note, beat_offset + beat, 0.4, velocity)
            else:
                # Punk's driving eighth note bass
                for eighth in [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]:
                    note = root_note if eighth % 1 == 0 else root_note + 7
                    velocity = 90 if eighth % 1 == 0 else 70
                    midi.addNote(tracks['bass']['track'], tracks['bass']['channel'], note, beat_offset + eighth, 0.4, velocity)
    
    def add_lead_pattern(start_bar, end_bar, section):
        """Rancid's guitar riffs transformed to synth lead"""
        chord_progression = ['Dm', 'Bb', 'F', 'C'] if section in ['verse1', 'verse2'] else ['Dm', 'Gm', 'Bb', 'A']
        
        for bar in range(start_bar, end_bar):
            beat_offset = bar * beats_per_bar
            chord = chord_progression[(bar - start_bar) % len(chord_progression)]
            chord_tones = dm_chords[chord]
            
            if section == 'intro':
                # Filtered arpeggios
                for i, note in enumerate(chord_tones):
                    midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], note, beat_offset + i * 0.5, 0.4, 50)
            elif section in ['verse1', 'verse2']:
                # Punk riff pattern - staccato stabs
                midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], chord_tones[0], beat_offset, 0.25, 85)
                midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], chord_tones[2], beat_offset + 0.5, 0.25, 85)
                midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], chord_tones[1], beat_offset + 1.5, 0.25, 85)
                midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], chord_tones[0], beat_offset + 2, 0.25, 85)
                midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], chord_tones[2], beat_offset + 3, 0.25, 85)
            elif section in ['chorus1', 'chorus2', 'peak']:
                # Anthem-like lead melody
                melody_pattern = [0, 2, 1, 2, 0, 1, 2, 0]
                for i, interval in enumerate(melody_pattern):
                    if i < len(chord_tones):
                        note = chord_tones[interval % len(chord_tones)]
                        midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], note, beat_offset + i * 0.5, 0.4, 95)
            elif section == 'build':
                # Rising arpeggios
                arp_notes = chord_tones + [chord_tones[0] + 12]
                for i, note in enumerate(arp_notes):
                    if i < 8:
                        velocity = int(70 + (bar - 48) * 4 + i * 2)
                        midi.addNote(tracks['lead']['track'], tracks['lead']['channel'], note, beat_offset + i * 0.5, 0.25, velocity)
    
    def add_piano_stabs(start_bar, end_bar, section):
        """Disco-style chord stabs"""
        chord_progression = ['Dm', 'Bb', 'F', 'C'] if section in ['verse1', 'verse2'] else ['Dm', 'Gm', 'Bb', 'A']
        
        for bar in range(start_bar, end_bar):
            if section in ['breakdown', 'intro']:
                continue  # No piano in minimal sections
                
            beat_offset = bar * beats_per_bar
            chord = chord_progression[(bar - start_bar) % len(chord_progression)]
            chord_tones = dm_chords[chord]
            
            if section in ['chorus1', 'chorus2', 'peak']:
                # Classic disco stabs on off-beats
                for beat in [0.75, 1.75, 2.75, 3.75]:
                    for note in chord_tones:
                        velocity = 85 if section == 'peak' else 75
                        midi.addNote(tracks['piano']['track'], tracks['piano']['channel'], note + 12, beat_offset + beat, 0.2, velocity)
    
    def add_cc_automation():
        """Eurorack-optimized CC automation"""
        # CC1 - Filter automation on Lead channel (Channel 0)
        for bar in range(bars):
            beat_offset = bar * beats_per_bar
            section = next((s[0] for s in structure if s[1] <= bar < s[2]), 'peak')
            
            # 16-step automation per bar
            for step in range(16):
                time = beat_offset + (step * 0.25)
                
                if section == 'intro':
                    # Slow opening sweeps
                    value = int(20 + (step % 8) * 3)
                elif section in ['verse1', 'verse2']:
                    # Subtle rhythmic cuts
                    value = int(40 + (step % 4) * 10)
                elif section in ['chorus1', 'chorus2']:
                    # Aggressive filtering
                    value = int(30 + (step % 8) * 8)
                elif section == 'breakdown':
                    # Wide dramatic sweeps
                    value = int(10 + (step * 6))
                elif section == 'build':
                    # Fast ascending values
                    bar_progress = (bar - 48) / 8
                    value = int(40 + bar_progress * 40 + (step * 2))
                else:  # peak
                    # Quick rhythmic cuts
                    value = int(60 + (step % 4) * 10)
                
                value = max(0, min(127, value))
                midi.addControllerEvent(tracks['lead']['track'], tracks['lead']['channel'], time, 1, value)
        
        # CC2 - Bass ducking on Bass channel (Channel 1)
        for bar in range(bars):
            beat_offset = bar * beats_per_bar
            section = next((s[0] for s in structure if s[1] <= bar < s[2]), 'peak')
            
            # 16-step ducking per bar synced to kick pattern
            for step in range(16):
                time = beat_offset + (step * 0.25)
                
                # Duck on kick hits (steps 0, 8 = beats 1, 3)
                if step in [0, 8]:  # Kick positions
                    if section == 'intro':
                        value = 90
                    elif section in ['verse1', 'verse2']:
                        value = 70
                    elif section in ['chorus1', 'chorus2']:
                        value = 50
                    elif section == 'breakdown':
                        value = 100
                    elif section == 'build':
                        value = int(70 - (bar - 48) * 3)
                    else:  # peak
                        value = 30
                else:
                    # Release between kicks
                    if section == 'peak':
                        value = 127
                    elif section in ['chorus1', 'chorus2']:
                        value = 120
                    else:
                        value = 127
                
                value = max(0, min(127, value))
                midi.addControllerEvent(tracks['bass']['track'], tracks['bass']['channel'], time, 2, value)
    
    # Generate arrangement
    for section_name, start_bar, end_bar in structure:
        if section_name not in ['intro']:  # Bass starts from beginning except intro
            add_bass_pattern(start_bar, end_bar, section_name)
        add_drum_pattern(start_bar, end_bar, section_name)
        add_lead_pattern(start_bar, end_bar, section_name)
        add_piano_stabs(start_bar, end_bar, section_name)
    
    # Add bass for intro (starts from beginning requirement)
    add_bass_pattern(0, 8, 'intro')
    
    # Add CC automation
    add_cc_automation()
    
    # Generate filename and save
    filename = f"rancidDm{bpm}.mid"
    
    try:
        with open(filename, 'wb') as midi_file:
            midi.writeFile(midi_file)
        print(f"✓ Rancid Detroit disco punk remix generated: {filename}")
        print(f"✓ Key: {key}, BPM: {bpm}")
        print(f"✓ 64 bars of punk energy transformed into disco format")
        print(f"✓ CC1: Filter automation on Lead channel")
        print(f"✓ CC2: Bass ducking automation")
        return filename
    except Exception as e:
        print(f"Error creating MIDI file: {e}")
        return None

if __name__ == "__main__":
    create_rancid_detroit_remix()

"""
MUSICAL ANALYSIS & ADAPTATION:

Source Material: Rancid (punk rock band)
- Harmonic DNA: Fast power chord progressions, minor keys, aggressive rhythms
- Characteristic elements: Driving eighth-note bass, punk backbeat, staccato riffs
- Energy level: High-intensity, rebellious, anthemic choruses

Detroit Influence:
- Electronic dance heritage merged with punk's raw energy
- Disco elements: Four-on-floor adapted, synth leads, filtered effects
- Industrial undertones matching Detroit's gritty aesthetic

Disco Punk Transformation:
- BPM: 118 (mid-tempo for groove while preserving punk energy)
- Key: D minor (maintains punk's darker edge)
- Structure: Extended disco format with punk verse/chorus dynamics
- Instruments: Synthesized interpretations of punk elements
- Automation: Eurorack-style filtering and ducking effects

The remix preserves Rancid's rebellious spirit and driving energy while making it suitable for the dancefloor, with Detroit's electronic influence adding sophisticated production elements.
"""