from midiutil import MIDIFile
from typing import List, Tuple
import os
import random
from datetime import datetime

class SongGenerator:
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
        
        self.templates = [
            "I8[F5-Bb5-Ab5-Db5]→V16[F5-Bb5-Ab5-Db5]→PC8[Ab5-Db5-F5-F5]→C16[F5-Eb5-Ab5-Db5]→V16→PC8→C16→O8",
            "I8[Em-D-Em-D]→V16[Em-D-Em-D]→PC4[C-D-C-D]→C16[Em-G-D-Em]→V16→PC4→C16→O8",
            "I8[D-F#m-Bm-G]→V16[D-F#m-Bm-G]→PC8[A-G-D-D]→C16[D-G-Bm-G]→V16→PC8→C16→O8",
            "I32[Em-C-D-G]→V16[Em-C-D-G]→C16[C-D-Em]→IS32→V16→C16→O24",
            "I24[Am-F-C-G]→V16[Am-F-C-G]→C16[F-G-Am]→IS24→V16→C16→O16",
            "I32[Dm-C-Dm-C]→V16[Dm-C-Bb-A]→C16[Dm-F-C-Bb]→IS24→V16→C16→O24",
            "I16[A-E-F#m-D]→V16[A-E-F#m-D]→PC8[F#m-D-A-E]→C16[D-A-E-F#m]→V16→C16→O16",
            "I24[Bm-G-D-A]→V16[Bm-G-D-A]→PC8[G-A-Bm]→C16[Bm-G-D-A]→V16→PC8→C16→O16",
            "I8[Am-D7-G-Em]→V16[Am-D7-G-Em]→PC8[D7-G-Am]→C16[Am-D7-G-Em]→V16→C16→O8",
            "I16[Gmaj7-Em7-Am7-D7]→V16[Gmaj7-Em7-Am7-D7]→PC8[Em7-Am7-D7]→C16→V16→C16→O8"
        ]

    def parse_section(self, section: str) -> Tuple[str, int, List[str]]:
        section_type = section[0]
        if '[' in section:
            bars = int(section[1:section.find('[')])
            chord_str = section[section.find('[')+1:section.find(']')]
            chords = chord_str.split('-')
        else:
            bars = int(section[1:])
            chords = []
        return section_type, bars, chords

    def get_chord_notes(self, chord: str) -> List[int]:
        root = chord.replace('5', '').replace('7', '').replace('maj', '').replace('m', '')
        
        if 'm' in chord:
            intervals = [0, 3, 7]
        else:
            intervals = [0, 4, 7]
            
        if '7' in chord:
            intervals.append(10 if 'm' in chord else 11)
            
        base_note = self.note_values[root]
        return [base_note + interval for interval in intervals]

    def add_section(self, midi: MIDIFile, current_time: int, section_type: str, 
                   bars: int, chords: List[str]):
        if chords:
            chord_length = bars / len(chords)
            for i, chord in enumerate(chords):
                time = current_time + (i * chord_length * 4)
                notes = self.get_chord_notes(chord)
                
                midi.addNote(0, 0, notes[0] - 24, time, chord_length * 4, 90)
                
                for note in notes:
                    midi.addNote(1, 0, note, time, chord_length * 4, 80)
                    
                for beat in range(int(chord_length * 4)):
                    if beat % 2 == 0:
                        midi.addNote(9, 9, self.drum_notes['kick'], time + beat, 1, 100)
                    if beat % 2 == 1:
                        midi.addNote(9, 9, self.drum_notes['snare'], time + beat, 1, 90)
                    midi.addNote(9, 9, self.drum_notes['hihat'], time + beat, 0.5, 70)

    def create_song(self, sequence: str) -> MIDIFile:
        midi = MIDIFile(3)
        tempo = random.randint(90, 120)
        midi.addTempo(0, 0, tempo)
        
        midi.addProgramChange(0, 0, 0, 33)
        midi.addProgramChange(1, 0, 0, 0)
        midi.addProgramChange(9, 9, 0, 0)
        
        current_time = 0
        sections = sequence.split('→')
        
        for section in sections:
            section_type, bars, chords = self.parse_section(section)
            self.add_section(midi, current_time, section_type, bars, chords)
            current_time += bars * 4
            
        return midi

    def generate_songs(self, num_songs: int = 10):
        timestamp = datetime.now().strftime("%H%M")
        
        for i in range(num_songs):
            sequence = random.choice(self.templates)
            midi = self.create_song(sequence)
            
            filename = f"song_{timestamp}_{i+1}.mid"
            with open(filename, "wb") as f:
                midi.writeFile(f)
            print(f"Generated: {filename}")

if __name__ == "__main__":
    generator = SongGenerator()
    generator.generate_songs(10)