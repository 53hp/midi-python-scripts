from mido import MidiFile
from midiutil import MIDIFile
import os
from datetime import datetime

def extract_midi_info(midi_file: str):
    """Extract notes and timing information from the input MIDI file, preserving track info and timing."""
    midi = MidiFile(midi_file)
    tracks_notes = []
    
    for track_idx, track in enumerate(midi.tracks):
        track_notes = []
        current_time = 0
        for msg in track:
            current_time += msg.time  # Accumulate time
            if msg.type == 'note_on' and msg.velocity > 0:  # Only capture note-on messages
                # Only include notes that fall within 16 bars
                if current_time <= 16 * 4:  # 16 bars * 4 beats per bar
                    track_notes.append({
                        'note': msg.note,
                        'velocity': msg.velocity,
                        'time': current_time,
                        'channel': msg.channel,
                        'track': track_idx
                    })
        if track_notes:  # Only add tracks that contain notes
            tracks_notes.append(track_notes)
    
    return tracks_notes

def create_arpeggiated_pattern(note_time, base_note, velocity, max_time=64):  # 16 bars * 4 beats
    """Create a slow arpeggio pattern for a single note, ensuring it doesn't exceed 16 bars."""
    pattern = []
    intervals = [0, 12, 7, 12]  # Root, octave, fifth, octave
    
    for i, interval in enumerate(intervals):
        new_time = note_time + (i * 1.0)  # One beat between each note
        if new_time < max_time:  # Only add notes that fit within 16 bars
            pattern.append({
                'note': base_note + interval,
                'time': new_time,
                'velocity': max(30, velocity - (i * 3))  # Ensure velocity doesn't go below 30
            })
    return pattern

def create_arpeggiated_midi(input_midi: str, output_midi: str, tempo: int = 90):
    """Convert the input MIDI file into a version where notes in each track are arpeggiated."""
    # Extract notes from the input MIDI file, organized by track
    tracks_notes = extract_midi_info(input_midi)
    
    # Ensure we have at least one track
    if not tracks_notes:
        tracks_notes = [[]]
    
    # Create a new MIDI file with same number of tracks
    midi = MIDIFile(max(1, len(tracks_notes)))  # Ensure at least 1 track
    
    # Set tempo and time signature for all tracks
    for track in range(len(tracks_notes)):
        midi.addTempo(track, 0, tempo)
        # Add 4/4 time signature
        midi.addTimeSignature(track, 0, 4, 2, 24)
    
    # Process each track separately
    for track_idx, track_notes in enumerate(tracks_notes):
        # For each original note, either keep as is (drums) or create arpeggio pattern
        for note in track_notes:
            if note['time'] >= 64:  # Skip notes beyond 16 bars
                continue
                
            if note['channel'] == 9:  # MIDI channel 10 (drums)
                # Keep drum notes as they are, but ensure they're within 16 bars
                midi.addNote(
                    track_idx,
                    note['channel'],
                    note['note'],
                    min(note['time'], 63.75),  # Ensure we don't exceed 16 bars
                    0.25,  # Standard drum note length
                    min(127, max(1, note['velocity']))  # Ensure valid velocity
                )
            else:
                # Create arpeggio pattern for non-drum notes
                arp_notes = create_arpeggiated_pattern(
                    note['time'], 
                    note['note'],
                    note['velocity']
                )
                
                # Add each note of the arpeggio pattern
                for arp_note in arp_notes:
                    if arp_note['time'] < 64:  # Only add notes within 16 bars
                        midi.addNote(
                            track_idx,
                            note['channel'],
                            arp_note['note'],
                            arp_note['time'],
                            0.9,  # Long notes for dreamy effect
                            min(127, max(1, arp_note['velocity']))  # Ensure valid velocity
                        )

    # Save the output MIDI file
    try:
        os.makedirs(os.path.dirname(output_midi), exist_ok=True)
        with open(output_midi, "wb") as f:
            midi.writeFile(f)
        print(f"Successfully created arpeggiated version: {output_midi}")
    except Exception as e:
        print(f"Error writing file: {str(e)}")

def main():
    # Use the specific directory where the MIDI files are
    input_dir = "/Users/danoconnor/Desktop/Home/Midi1/processed_midis"
    output_dir = os.path.join(input_dir, "arpeggiated")
    
    print(f"\nLooking for MIDI files in: {input_dir}")
    print(f"Will save arpeggiated files to: {output_dir}")
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    try:
        files = os.listdir(input_dir)
        print(f"\nFound these files in input directory:")
        for f in files:
            print(f"  - {f}")
        
        midi_count = 0
        for filename in files:
            if filename.endswith(".mid"):
                midi_count += 1
                input_midi = os.path.join(input_dir, filename)
                output_midi = os.path.join(output_dir, f"arp_{filename}")
                print(f"\nProcessing: {filename}")
                create_arpeggiated_midi(input_midi, output_midi)
        
        print(f"\nProcessed {midi_count} MIDI files.")
        print(f"Arpeggiated versions saved to: {output_dir}")
        
        if midi_count == 0:
            print("\nNo .mid files found! Please check that your files end with '.mid' (not .midi)")
            
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    main()