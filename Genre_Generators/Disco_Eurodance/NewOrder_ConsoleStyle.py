from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_age_of_consent_inspired_track(output_file: str, bars: int = 16):
    """Create a MIDI track inspired by New Order's 'Age of Consent'"""
    midi = MIDIFile(4, file_format=1)
    
    # Tempo characteristic of the song
    tempo = 120  # New Order's typical post-punk/new wave tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Root note capturing the song's synth-pop feel
    root_note = 48  # C3 - bright, synthesizer-like range
    
    # Synth patterns mimicking the iconic melodic lines
    synth_patterns = [
        # Ascending, repeating patterns with new wave feel
        [0, 5, 7, 12, 0, 5, 7, 12, 0, 5, 7, 12, 0, 5, 7, 12],  # Ascending pattern
        [12, 7, 5, 0, 12, 7, 5, 0, 12, 7, 5, 0, 12, 7, 5, 0],  # Descending variation
    ]
    
    # Bass patterns with post-punk groove
    bass_patterns = [
        [0, 0, 7, 7, 12, 12, 5, 5, 0, 0, 7, 7, 12, 12, 5, 5],  # Steady walking bass
        [0, 5, 7, 12, 0, 5, 7, 12, 5, 7, 12, 0, 0, 5, 7, 12],  # Syncopated line
    ]
    
    # Drum patterns capturing post-punk/new wave rhythm
    kick_pattern = [
        1, 0, 0, 1, 1, 0, 0, 1,  # Syncopated kick
        1, 0, 1, 0, 1, 0, 1, 0   # More dance-oriented variation
    ]
    
    snare_pattern = [
        0, 0, 1, 0, 0, 0, 1, 0,  # Classic new wave snare
        0, 1, 0, 1, 0, 1, 0, 1   # More active second half
    ]
    
    hihat_pattern = [1, 1, 1, 1, 1, 1, 1, 1] * 2  # Constant eighth notes
    
    # Track 0: Lead Synth - Melodic New Order-style line
    time = 0
    current_pattern = random.choice(synth_patterns)
    
    for beat in range(bars * 8):
        position = beat % 16
        
        # Dynamic velocity
        if beat < (bars * 8 // 2):
            velocity = random.randint(65, 85)  # Initial intensity
        else:
            velocity = random.randint(85, 105)  # Increased energy
        
        if current_pattern[position] is not None:
            note = root_note + current_pattern[position]
            midi.addNote(0, 0, note, time, 0.4, velocity)
        
        time += 0.5
    
    # Track 1: Bass Synth - Driving New Wave Bass
    time = 0
    current_bass_pattern = random.choice(bass_patterns)
    
    for beat in range(bars * 8):
        position = beat % 16
        
        if current_bass_pattern[position] is not None:
            note = root_note + current_bass_pattern[position] - 12  # Lower octave
            
            # Bass intensity
            if beat < (bars * 8 // 2):
                velocity = random.randint(80, 100)
            else:
                velocity = random.randint(90, 110)
            
            midi.addNote(1, 1, note, time, 0.4, velocity)
        
        time += 0.5
    
    # Track 2: Pad/Chord Layers - Synth-Pop Harmony
    time = 0
    first_half_chord_notes = [0, 4, 7]  # Major chord
    second_half_chord_notes = [0, 3, 7]  # Minor chord for contrast
    
    for beat in range(bars * 8):
        position = beat % 16
        
        # Chord placement in first half
        if beat < (bars * 8 // 2):
            if position in [0, 4, 8, 12]:
                velocity = random.randint(50, 70)
                
                for chord_offset in first_half_chord_notes:
                    note = root_note + chord_offset
                    midi.addNote(2, 2, note, time, 1.0, velocity)
        
        # Different chord in second half
        else:
            if position in [0, 4, 8, 12]:
                velocity = random.randint(50, 70)
                
                for chord_offset in second_half_chord_notes:
                    note = root_note + chord_offset
                    midi.addNote(2, 2, note, time, 1.0, velocity)
        
        time += 0.5
    
    # Track 3: Drums - Post-Punk Rhythm
    time = 0
    for beat in range(bars * 8):
        position = beat % 16
        
        # Kick drum
        if kick_pattern[position]:
            velocity = random.randint(100, 120)
            midi.addNote(3, 9, 36, time, 0.4, velocity)
        
        # Snare
        if snare_pattern[position]:
            velocity = random.randint(90, 110)
            midi.addNote(3, 9, 38, time, 0.4, velocity)
        
        # Hi-hat
        if hihat_pattern[position]:
            velocity = random.randint(70, 90)
            midi.addNote(3, 9, 42, time, 0.4, velocity)
        
        # Additional electronic percussion
        if random.random() < 0.2:  # 20% chance
            midi.addNote(3, 9, 56, time, 0.2, random.randint(60, 80))
        
        time += 0.5
    
    # Create output directory
    os.makedirs("output/newordersoundsystem", exist_ok=True)
    
    # Write the file
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    
    print(f"Created 'Age of Consent'-inspired track: {output_file}")

def generate_age_of_consent_tracks(num_tracks: int = 10):
    """Generate multiple 'Age of Consent'-inspired tracks"""
    # Different root notes to create variation
    root_note_options = [
        48,  # C3 - bright, standard range
        45,  # A2 - slightly lower, more introspective
        51   # D3 - slightly higher, more bright and energetic
    ]
    
    for i in range(num_tracks):
        now = datetime.now()
        # Choose a random root note
        root_note = random.choice(root_note_options)
        
        # Convert root note to note name for filename
        note_names = {
            48: 'C', 
            45: 'A', 
            51: 'D'
        }
        key_name = note_names.get(root_note, 'Unknown')
        
        filename = f"output/newordersoundsystem/AGE_CONSENT_{i+1:03d}_BPM120_{key_name}_{now.month:02d}{now.day:02d}.mid"
        create_age_of_consent_inspired_track(filename, bars=16, root_note=root_note)

# Update the main function to accept root_note parameter
def create_age_of_consent_inspired_track(output_file: str, bars: int = 16, root_note: int = 48):
    """Create a MIDI track inspired by New Order's 'Age of Consent'"""
    midi = MIDIFile(4, file_format=1)
    
    # Tempo characteristic of the song
    tempo = 120  # New Order's typical post-punk/new wave tempo
    for track in range(4):
        midi.addTempo(track, 0, tempo)
    
    # Synth patterns mimicking the iconic melodic lines
    synth_patterns = [
        # Ascending, repeating patterns with new wave feel
        [0, 5, 7, 12, 0, 5, 7, 12, 0, 5, 7, 12, 0, 5, 7, 12],  # Ascending pattern
        [12, 7, 5, 0, 12, 7, 5, 0, 12, 7, 5, 0, 12, 7, 5, 0],  # Descending variation
    ]
    
    # Bass patterns with post-punk groove
    bass_patterns = [
        [0, 0, 7, 7, 12, 12, 5, 5, 0, 0, 7, 7, 12, 12, 5, 5],  # Steady walking bass
        [0, 5, 7, 12, 0, 5, 7, 12, 5, 7, 12, 0, 0, 5, 7, 12],  # Syncopated line
    ]
    
    # Rest of the function remains the same as in the previous version...