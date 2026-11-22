from midiutil import MIDIFile
import random
from datetime import datetime
import os

def create_disco_track(output_file: str, length_minutes: float = 9.0, root_note: int = 48):
    midi = MIDIFile(4)  # 4 tracks: lead, bass, pads, drums
    
    # Basic setup
    tempo = 128
    midi.addTempo(0, 0, tempo)
    total_bars = int((length_minutes * 60) / (4 * 60/tempo))
    
    # Set instruments
    midi.addProgramChange(0, 0, 0, 81)  # Lead: Square wave
    midi.addProgramChange(1, 1, 0, 80)  # Bass: Sine wave
    midi.addProgramChange(2, 2, 0, 91)  # Pads
    
    # Basic patterns (16th notes for disco feel)
    arp = [0, 4, 7, 12, 7, 4, 0, 4,
           7, 12, 7, 4, 0, 4, 7, 12]
    
    bass = [0, -999, 0, 0, -5, -999, -5, -5,
            -7, -999, -7, -7, 0, 0, -5, -7]
    
    # Simple function to get volume based on position
    def get_vol(pos, start=0, end=127):
        return int(start + (pos * (end - start)))
    
    # Generate all bars
    for bar in range(total_bars):
        time = bar * 4
        # Calculate position (0-1) through the track
        position = bar / total_bars
        
        # 16th notes per bar
        for step in range(16):
            beat_time = time + step * 0.25
            
            # Drums (always playing)
            # Kick on quarter notes
            if step % 4 == 0:
                midi.addNote(3, 9, 36, beat_time, 0.2, 100)
            # Hi-hats on 16ths
            midi.addNote(3, 9, 42, beat_time, 0.2, 70 + (step % 2) * 20)
            # Snare on 2 and 4
            if step in [4, 12]:
                midi.addNote(3, 9, 38, beat_time, 0.2, 90)
            
            # Add elements based on position in track
            # First quarter: just drums
            if position > 0.25:  # After first quarter, add bass
                if bass[step] != -999:
                    vol = get_vol(position, 70, 110)
                    midi.addNote(1, 1, root_note + bass[step], beat_time, 0.2, vol)
            
            if position > 0.4:  # Add arpeggio
                vol = get_vol(position, 60, 100)
                midi.addNote(0, 0, root_note + arp[step], beat_time, 0.2, vol)
            
            # Add pads every 4 bars after halfway
            if position > 0.5 and bar % 4 == 0 and step == 0:
                for note in [0, 4, 7]:
                    midi.addNote(2, 2, root_note + note + 24, beat_time, 4.0, 70)
    
    # Save the file
    os.makedirs("output/disco", exist_ok=True)
    with open(output_file, "wb") as f:
        midi.writeFile(f)

def generate_tracks(num_tracks: int = 3):
    for i in range(num_tracks):
        root = random.choice([48, 50, 53])  # C3, D3, F3
        key_name = {48:'C', 50:'D', 53:'F'}[root]
        now = datetime.now()
        filename = f"output/disco/DISCO_{i+1:03d}_BPM128_{key_name}_{now.month:02d}{now.day:02d}.mid"
        create_disco_track(filename, length_minutes=9.0, root_note=root)
        print(f"Created track {i+1}")

if __name__ == "__main__":
    generate_tracks(3)