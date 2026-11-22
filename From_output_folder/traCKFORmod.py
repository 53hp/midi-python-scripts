from midiutil import MIDIFile
import random
import math

# Define the dance track to draw inspiration from
inspiration_track = "Sandstorm by Darude"

# Define the fixed channel structure (now with Channel 5)
channel_structure = {
    1: "Lead/Arp/Synth",
    2: "Bass",
    3: "Second Synth/Arp/Pads",
    10: "Drums",
    5: "Modulation Track"  # Added Channel 5
}

# Changed to 128 BPM and key of A minor (more driving for trance)
original_tempo = 128  # BPM (was 138)
approximate_song_length = 5 * 60  # seconds
root_note = 57  # A3 instead of random - perfect for trance

# Define similar drum patterns and musical feel
similar_drum_patterns = ["Four on the floor", "Snare on beats 2 and 4"]
musical_feel = "Energetic and driving"

# Creative Sandstorm-style modulation sequences for all MIDI 1U outputs
trance_lead_seq = [57, 60, 64, 67, 69, 67, 64, 60]      # A minor arpeggios for V/OCT
trance_bass_seq = [45, 48, 52, 48]                      # Bass triggers for GATE
stutter_pattern = [1, 0, 1, 1, 0, 1, 0, 0]             # Rhythmic gate pattern

# Generate MIDI patterns for each channel
midi_patterns = {}
for channel, instrument in channel_structure.items():
    if instrument == "Drums":
        # Generate drum pattern
        drum_pattern = []
        for i in range(approximate_song_length // (60 // original_tempo)):
            drum_pattern.append(random.choice([36, 38, 40, 41, 43, 45]))
        midi_patterns[channel] = drum_pattern
    elif instrument == "Bass":
        # Generate bass pattern (adjusted for A minor)
        bass_pattern = []
        for i in range(approximate_song_length // (60 // original_tempo)):
            bass_pattern.append(random.choice([33, 35, 36, 38]))  # A1, B1, C2, D2
        midi_patterns[channel] = bass_pattern
    elif instrument == "Modulation Track":
        # This will be handled separately with proper timing
        midi_patterns[channel] = []
    else:
        # Generate melodic pattern (adjusted for A minor)
        melodic_pattern = []
        for i in range(approximate_song_length // (60 // original_tempo)):
            melodic_pattern.append(random.choice([57, 59, 60, 62, 64, 65, 67, 69]))  # A minor scale
        midi_patterns[channel] = melodic_pattern

# Create a new MIDI file with 5 tracks (including Channel 5 modulation)
midi = MIDIFile(5)

# Set tempo for all tracks
for track in range(5):
    midi.addTempo(track, 0, original_tempo)

# Set instruments for each track
midi.addProgramChange(0, 0, 0, 81)    # Track 0: Lead synth (Device ch 1)
midi.addProgramChange(1, 1, 0, 38)    # Track 1: Bass (Device ch 2)
midi.addProgramChange(2, 2, 0, 89)    # Track 2: Pad (Device ch 3)
# Track 3: Drums (Device ch 10)
midi.addProgramChange(4, 4, 0, 0)     # Track 4: Channel 5 Modulation

# Calculate total bars and timing
total_bars = int((approximate_song_length * original_tempo) // (60 * 4))

# Add the original patterns to tracks 0-3
for channel, pattern in midi_patterns.items():
    if channel != 5:  # Skip modulation track for now
        track_num = 0 if channel == 1 else (1 if channel == 2 else (2 if channel == 3 else 3))
        midi_channel = channel - 1 if channel != 10 else 9
        
        for i, note in enumerate(pattern):
            beat_time = i * 1.0  # Each note on the beat
            midi.addNote(track_num, midi_channel, note, beat_time, 0.5, 64)

# NOW ADD CHANNEL 5 MODULATION TRACK - Creative Sandstorm-style for all MIDI 1U outputs
def get_vol(pos, start=0, end=127):
    """Helper function to calculate volume based on position in the track"""
    return int(start + (pos * (end - start)))

# Generate modulation for each bar
for bar in range(total_bars):
    time = bar * 4
    position = bar / total_bars  # Track progress 0.0 to 1.0
    
    # Process each 16th note in the bar
    for step in range(16):
        beat_time = time + step * 0.25
        step_in_bar = step % 16
        
        # V/OCT OUT - Melodic sequences for oscillator pitch control (8th notes)
        if step % 2 == 0:  # 8th notes - main melodic sequence
            if position < 0.25:  # Intro - simple pattern
                seq_idx = (step // 2) % 4  # Cycle through first 4 notes
                pitch_note = trance_lead_seq[seq_idx]
                velocity = get_vol(position * 4, 60, 75)  # Build 60-75
            elif position < 0.5:  # Build - full arpeggio
                seq_idx = (step // 2) % len(trance_lead_seq)
                pitch_note = trance_lead_seq[seq_idx]
                velocity = get_vol(position, 75, 87)  # Build 75-87
            elif position < 0.75:  # Drop - octave up for energy
                seq_idx = (step // 2) % len(trance_lead_seq)
                pitch_note = trance_lead_seq[seq_idx] + 12  # Octave up
                velocity = get_vol(position, 90, 100) + int(10 * math.sin(step * 0.2))  # Pulsing
            else:  # Outro - back down
                seq_idx = (step // 2) % len(trance_lead_seq)
                pitch_note = trance_lead_seq[seq_idx]
                velocity = get_vol(1 - position, 65, 85)  # Fade
            
            velocity = max(1, min(127, velocity))
            midi.addNote(4, 4, pitch_note, beat_time, 0.18, velocity)
        
        # GATE OUT - Rhythmic triggers (using different notes for gate types)
        if position > 0.1:  # Start after short intro
            if step_in_bar in [0, 4, 8, 12]:  # Quarter notes - main pulse
                gate_note = 36  # Low note for gate trigger
                gate_vel = 127 if position > 0.5 else 100  # Stronger in drop section
                midi.addNote(4, 4, gate_note, beat_time, 0.1, gate_vel)
            
            # Add syncopated triggers during build/drop
            elif position > 0.4 and stutter_pattern[step_in_bar % 8] == 1:
                stutter_note = 37  # Different note for stutter triggers
                stutter_vel = get_vol(position, 80, 110)
                midi.addNote(4, 4, stutter_note, beat_time, 0.05, stutter_vel)
        
        # MOD OUT (CC1) - Filter cutoff sweeps for that classic trance sound
        if step % 4 == 0:  # Every quarter note for smooth sweeps
            if position < 0.25:  # Intro - gentle movement
                mod_val = 64 + int(20 * math.sin(step * 0.1))
            elif 0.4 < position < 0.5:  # Build section - dramatic sweep up
                build_progress = (position - 0.4) / 0.1
                mod_val = int(30 + (build_progress * 80))  # Sweep from 30 to 110
            elif 0.49 < position < 0.51:  # Drop moment - reset filter
                mod_val = 20  # Close filter for impact
            elif position < 0.75:  # Drop - pulsing filter
                mod_val = 70 + int(30 * math.sin(step * 0.3))  # Pulsing 70-100
            else:  # Outro - slow sweep down
                mod_val = int(100 - ((position - 0.75) * 4 * 60))
            
            mod_val = max(0, min(127, mod_val))
            midi.addControllerEvent(4, 4, beat_time, 1, mod_val)
        
        # CC OUT (CC2) - Resonance/intensity control
        if step % 6 == 0:  # Slightly off-beat for interesting rhythm
            if position < 0.25:  # Intro - low resonance
                cc_val = 40 + random.randint(-10, 10)
            elif position < 0.5:  # Build - increasing resonance
                cc_val = get_vol(position, 50, 80)  # Build 50-80
            elif position < 0.75:  # Drop - high resonance with rhythm
                rhythm_vals = [90, 70, 95, 75, 88, 72, 92, 78]
                cc_val = rhythm_vals[step % len(rhythm_vals)]
            else:  # Outro - decreasing
                cc_val = int(80 - ((position - 0.75) * 4 * 40))
            
            cc_val = max(0, min(127, cc_val))
            midi.addControllerEvent(4, 4, beat_time, 2, cc_val)
        
        # TRIG OUT (CC3) - Envelope triggers for percussion/effects
        if step % 8 == 0:  # Every half note
            if position > 0.3:  # Start during build
                trig_val = 127 if step_in_bar in [0, 8] else 0  # Strong trigger on 1 and 3
                midi.addControllerEvent(4, 4, beat_time, 3, trig_val)
        
        # Additional CC for extra modulation - CC7 (Volume/Expression)
        if step % 12 == 0:  # Slower rhythm for expression
            if 0.35 < position < 0.45:  # Pre-drop build
                expr_progress = (position - 0.35) / 0.1
                expr_val = int(40 + (expr_progress * 70))  # Build 40-110
            elif 0.48 < position < 0.52:  # Drop impact
                expr_val = 127  # Maximum expression
            else:  # Normal operation
                expr_val = 80 + int(20 * math.sin(step * 0.15))  # Gentle movement
            
            expr_val = max(0, min(127, expr_val))
            midi.addControllerEvent(4, 4, beat_time, 7, expr_val)
        
        # CC10 (Pan) - Stereo width effects
        if step % 16 == 0:  # Once per bar for slower movement
            pan_val = 64 + int(30 * math.sin(step * 0.05))  # Slow stereo sweep
            pan_val = max(0, min(127, pan_val))
            midi.addControllerEvent(4, 4, beat_time, 10, pan_val)

# Write the MIDI file
with open('sandstorm_trance_with_channel5_modulation.mid', 'wb') as f:
    midi.writeFile(f)

print(f"Generated Sandstorm-style track with Channel 5 modulation at {original_tempo} BPM in A minor")
print("Channel 5 covers ALL MIDI 1U outputs:")
print("  🎵 V/OCT OUT: Trance arpeggios (A minor sequences)")
print("  🚪 GATE OUT: Quarter note pulse + syncopated stutters") 
print("  🌊 MOD OUT (CC1): Classic trance filter sweeps")
print("  ⚡ CC OUT (CC2): Resonance/intensity rhythms")
print("  💥 TRIG OUT (CC3): Percussion envelope triggers")
print("  📢 CC7: Expression builds and drops")
print("  🎛️ CC10: Stereo width control")
print("Perfect for driving eurorack modules with musical modulation!")