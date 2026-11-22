from midiutil import MIDIFile
from typing import List, Dict
import os
import random
from datetime import datetime

class LofiGenerator:
    def __init__(self):
        self.note_values = {
            'C': 60, 'C#': 61, 'Db': 61, 'D': 62, 'D#': 63, 'Eb': 63,
            'E': 64, 'F': 65, 'F#': 66, 'Gb': 66, 'G': 67, 'G#': 68,
            'Ab': 68, 'A': 69, 'A#': 70, 'Bb': 70, 'B': 71
        }
        self.drum_notes = {
            'kick': 36,
            'snare': 38,
            'hihat': 42,
            'open_hihat': 43
        }
        
        self.progression_variations = [
            {  # Nostalgic
                'intro': ['I', 'iii', 'V', 'II'],
                'verse': ['iii', 'I', 'V', 'II'],
                'chorus': ['I', 'V', 'II', 'iii'],
                'prechorus': ['iii', 'II', 'I', 'V'],
                'outro': ['I', 'iii', 'II', 'V']
            },
            {  # Melancholic
                'intro': ['iii', 'II', 'I', 'V'],
                'verse': ['iii', 'I', 'II', 'V'],
                'chorus': ['I', 'iii', 'V', 'II'],
                'prechorus': ['V', 'iii', 'I', 'II'],
                'outro': ['iii', 'I', 'V', 'II']
            },
            {  # Hopeful
                'intro': ['I', 'V', 'II', 'iii'],
                'verse': ['V', 'II', 'iii', 'I'],
                'chorus': ['I', 'iii', 'II', 'V'],
                'prechorus': ['V', 'I', 'II', 'iii'],
                'outro': ['I', 'II', 'V', 'iii']
            },
            {  # Dreamy
                'intro': ['V', 'iii', 'I', 'II'],
                'verse': ['iii', 'V', 'I', 'II'],
                'chorus': ['I', 'V', 'iii', 'II'],
                'prechorus': ['II', 'iii', 'I', 'V'],
                'outro': ['V', 'I', 'II', 'iii']
            },
            {  # Bittersweet
                'intro': ['iii', 'V', 'I', 'II'],
                'verse': ['I', 'iii', 'II', 'V'],
                'chorus': ['V', 'II', 'I', 'iii'],
                'prechorus': ['iii', 'I', 'II', 'V'],
                'outro': ['I', 'V', 'II', 'iii']
            }
        ]

    def get_chord_for_degree(self, key: str, degree: str) -> str:
        scale_degrees = {
            'I': 0,
            'II': 2,
            'iii': 4,
            'IV': 5,
            'V': 7,
            'vi': 9,
            'VII': 11
        }
        
        root_note = self.note_values[key.replace('m', '')]
        target_note = (root_note + scale_degrees[degree]) % 12
        
        for note, value in self.note_values.items():
            if value % 12 == target_note:
                return note + ('m' if degree.islower() else '')
        return key

    def get_chord_notes(self, root: str, chord_type: str = 'major') -> List[int]:
        root_note = self.note_values[root.replace('m', '')]
        while root_note > 64:  # E4 = 64
            root_note -= 12
            
        if chord_type == 'minor':
            chord = [root_note, root_note + 3, root_note + 7, root_note + 10]
        else:
            chord = [root_note, root_note + 4, root_note + 7, root_note + 11]
            
        return [note - 12 if note > 64 else note for note in chord]

    def get_two_note_chord(self, root: str) -> List[int]:
        root_note = self.note_values[root.replace('m', '')]
        while root_note > 64:
            root_note -= 12
        return [root_note, root_note + 7 if root_note + 7 <= 64 else root_note - 5]

    def get_bass_note(self, chord_notes: List[int]) -> int:
        return chord_notes[0] - 24

    def add_lofi_drums(self, midi: MIDIFile, time: int, bars: int):
        for bar in range(bars):
            bar_time = time + (bar * 4)
            # Kick on every beat
            for beat in range(4):
                midi.addNote(3, 9, self.drum_notes['kick'], bar_time + beat, 0.5, 100)
                # Snare between kicks
                midi.addNote(3, 9, self.drum_notes['snare'], bar_time + beat + 0.5, 0.5, 90)
            
            # Alternating hihat patterns (16th notes)
            for beat in range(16):
                time_point = bar_time + beat/4
                if beat % 2 == 0:
                    # Open hihat (43)
                    velocity = 100 if beat % 4 == 0 else random.randint(45, 55)
                    midi.addNote(3, 9, self.drum_notes['open_hihat'], time_point, 0.25, velocity)
                else:
                    # Closed hihat (42)
                    velocity = random.randint(45, 55) if beat % 4 == 1 else 100
                    midi.addNote(3, 9, self.drum_notes['hihat'], time_point, 0.25, velocity)

    def create_lofi_beat(self, name: str, key: str):
        midi = MIDIFile(4)
        tempo = random.randint(90, 108)
        
        for track in range(4):
            midi.addTempo(track, 0, tempo)
            if track == 3:
                midi.addProgramChange(track, 9, track, 0)
            elif track == 0:
                midi.addProgramChange(track, 0, track, 4)
            elif track == 1:
                midi.addProgramChange(track, 1, track, 35)
            else:
                midi.addProgramChange(track, 2, track, 80)

        progression_set = random.choice(self.progression_variations)
        
        progressions = {
            section: [self.get_chord_for_degree(key, degree) for degree in progression]
            for section, progression in progression_set.items()
        }

        structure = [
            ('intro', 4),
            ('verse', 4),
            ('chorus', 4),
            ('verse', 4),
            ('prechorus', 4),
            ('chorus', 8),
            ('outro', 4)
        ]

        time = 0
        for section, bars in structure:
            for bar in range(bars):
                current_chord = progressions[section][bar % 4]
                chord_type = 'minor' if 'm' in current_chord else 'major'
                chord_notes = self.get_chord_notes(current_chord.replace('m', ''), chord_type)
                two_note_chord = self.get_two_note_chord(current_chord.replace('m', ''))
                
                if bar % 2 == 0:
                    for note in chord_notes:
                        midi.addNote(0, 0, note, time, 8, 80)
                
                bass = self.get_bass_note(chord_notes)
                midi.addNote(1, 1, bass, time, 4, 90)
                
                for note in two_note_chord:
                    midi.addNote(2, 2, note, time, 4, 60)
                
                time += 4
            
            self.add_lofi_drums(midi, time - (bars * 4), bars)
        
        output_path = os.path.join('/Users/danoconnor/Desktop/Python/midisongs', f"lofi_{name}.mid")
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "wb") as output_file:
            midi.writeFile(output_file)

if __name__ == "__main__":
    generator = LofiGenerator()
    timestamp = datetime.now().strftime("%H%M")
    
    key = input("Enter key (A-G): ").upper()
    key_type = input("Enter 1 for major, 2 for minor: ")
    
    if key_type == '2':
        key += 'm'
        
    for i in range(5):
        generator.create_lofi_beat(f"beat_{i+1}_{timestamp}", key)