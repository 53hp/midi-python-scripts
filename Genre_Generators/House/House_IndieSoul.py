import pandas as pd
import numpy as np
import mido
from mido import Message, MidiFile, MidiTrack
import os
import re
from tkinter import Tk, Label, Button, Entry, StringVar, Frame, Checkbutton, BooleanVar, filedialog, messagebox
from collections import Counter
import difflib
import math
from sklearn.cluster import AgglomerativeClustering
from scipy.spatial.distance import pdist, squareform
from datetime import datetime

class ChordSequence:
    def __init__(self, chords, start_positions, end_positions):
        self.chords = chords  # List of chord names
        self.start_positions = start_positions  # List of start positions
        self.end_positions = end_positions  # List of end positions
        self.unique_chords = sorted(list(set(chords)))
        self.n_grams = {}
        self.chord_transitions = {}
        self.sections = {}
        self.section_labels = []
    
    def get_n_gram(self, n):
        """Generate n-grams from chord sequence"""
        if n in self.n_grams:
            return self.n_grams[n]
        
        n_grams = []
        for i in range(len(self.chords) - n + 1):
            n_gram = tuple(self.chords[i:i+n])
            n_grams.append((i, n_gram))
        
        self.n_grams[n] = n_grams
        return n_grams
    
    def find_repeating_patterns(self, min_length=4, max_length=16, min_occurrences=2):
        """Find repeating chord patterns of various lengths"""
        all_patterns = []
        
        for n in range(min_length, max_length + 1):
            if len(self.chords) < n:
                continue
                
            n_grams = self.get_n_gram(n)
            pattern_counts = {}
            
            for position, pattern in n_grams:
                if pattern not in pattern_counts:
                    pattern_counts[pattern] = []
                pattern_counts[pattern].append(position)
            
            # Filter for patterns that repeat
            repeating_patterns = {
                pattern: positions 
                for pattern, positions in pattern_counts.items() 
                if len(positions) >= min_occurrences
            }
            
            # Convert to a format easier to work with
            for pattern, positions in repeating_patterns.items():
                pattern_info = {
                    'length': n,
                    'pattern': pattern,
                    'positions': positions,
                    'occurrences': len(positions),
                    'start_times': [self.start_positions[pos] for pos in positions],
                    'end_times': [self.end_positions[pos + n - 1] for pos in positions]
                }
                all_patterns.append(pattern_info)
        
        # Sort by number of occurrences and then by length (prioritize longer patterns)
        all_patterns.sort(key=lambda x: (x['occurrences'], x['length']), reverse=True)
        return all_patterns
    
    def analyze_structure(self):
        """Analyze the song structure to identify verses, choruses, etc."""
        # Find repeating patterns
        patterns = self.find_repeating_patterns()
        
        if not patterns:
            # If no clear patterns, make a simple structure based on chord groups
            return self._simple_structure_analysis()
        
        # Get the most common repeating patterns (likely choruses)
        chorus_candidates = [p for p in patterns if p['occurrences'] >= 3 and p['length'] >= 4]
        
        if chorus_candidates:
            chorus_pattern = chorus_candidates[0]  # Most common significant pattern
            print(f"Identified chorus pattern: {' - '.join(chorus_pattern['pattern'])}")
            
            # Mark chorus sections
            for i, pos in enumerate(chorus_pattern['positions']):
                section_name = f"Chorus {i+1}"
                self.sections[section_name] = {
                    'start_pos': pos,
                    'end_pos': pos + chorus_pattern['length'] - 1,
                    'start_time': self.start_positions[pos],
                    'end_time': self.end_positions[pos + chorus_pattern['length'] - 1],
                    'chords': chorus_pattern['pattern']
                }
            
            # Identify verses (sections between choruses)
            chorus_positions = sorted(chorus_pattern['positions'])
            for i in range(len(chorus_positions)):
                chorus_start = chorus_positions[i]
                
                # Beginning to first chorus is Verse 1 or Intro
                if i == 0:
                    if chorus_start > 0:
                        section_name = "Intro/Verse 1"
                        self.sections[section_name] = {
                            'start_pos': 0,
                            'end_pos': chorus_start - 1,
                            'start_time': self.start_positions[0],
                            'end_time': self.end_positions[chorus_start - 1],
                            'chords': tuple(self.chords[0:chorus_start])
                        }
                
                # Between choruses are verses or bridges
                if i < len(chorus_positions) - 1:
                    chorus_end = chorus_positions[i] + chorus_pattern['length'] - 1
                    next_chorus_start = chorus_positions[i + 1]
                    
                    if next_chorus_start - chorus_end > 1:
                        # Check if this pattern significantly differs from previously identified verses
                        current_pattern = tuple(self.chords[chorus_end + 1:next_chorus_start])
                        
                        # If significantly different from previous verse, it might be a bridge
                        if i >= 1 and self._pattern_similarity(
                                current_pattern, 
                                self.sections.get(f"Verse {i}", {}).get('chords', ())
                            ) < 0.6:
                            section_name = "Bridge"
                        else:
                            section_name = f"Verse {i+1}"
                            
                        self.sections[section_name] = {
                            'start_pos': chorus_end + 1,
                            'end_pos': next_chorus_start - 1,
                            'start_time': self.start_positions[chorus_end + 1],
                            'end_time': self.end_positions[next_chorus_start - 1],
                            'chords': current_pattern
                        }
            
            # After last chorus to end is outro or final verse
            last_chorus_end = chorus_positions[-1] + chorus_pattern['length'] - 1
            if last_chorus_end < len(self.chords) - 1:
                section_name = "Outro"
                self.sections[section_name] = {
                    'start_pos': last_chorus_end + 1,
                    'end_pos': len(self.chords) - 1,
                    'start_time': self.start_positions[last_chorus_end + 1],
                    'end_time': self.end_positions[-1],
                    'chords': tuple(self.chords[last_chorus_end + 1:])
                }
        else:
            return self._simple_structure_analysis()
        
        # Generate a sequential list of section labels
        self._generate_section_labels()
        return self.sections
    
    def _simple_structure_analysis(self):
        """Fallback method for songs without clear repeating patterns"""
        # Divide the song into roughly equal sections
        total_chords = len(self.chords)
        
        # Try to identify similar segments using clustering
        features = self._extract_chord_features()
        
        # Determine appropriate number of sections based on song length
        num_sections = max(3, min(8, int(total_chords / 16)))
        
        # Cluster chord progressions
        if len(features) > num_sections:
            clustering = AgglomerativeClustering(n_clusters=num_sections, affinity='precomputed', linkage='average')
            
            # Convert features to distance matrix
            distance_matrix = squareform(pdist(features, 'hamming'))
            
            # Apply clustering
            cluster_labels = clustering.fit_predict(distance_matrix)
        else:
            # Fallback for very short songs
            cluster_labels = np.array([0] * len(features))
            
        # Identify contiguous sections
        section_boundaries = []
        current_label = None
        
        for i, label in enumerate(cluster_labels):
            if label != current_label:
                section_boundaries.append(i)
                current_label = label
        
        # Add final boundary
        section_boundaries.append(len(cluster_labels))
        
        # Create sections based on boundaries
        for i in range(len(section_boundaries) - 1):
            start_idx = section_boundaries[i]
            end_idx = section_boundaries[i+1] - 1
            
            # Determine section type based on position
            if i == 0:
                section_name = "Intro/Verse 1"
            elif i == len(section_boundaries) - 2:
                section_name = "Outro"
            elif i % 2 == 0:
                section_name = f"Verse {(i//2) + 1}"
            else:
                section_name = f"Chorus {(i//2) + 1}"
            
            self.sections[section_name] = {
                'start_pos': start_idx,
                'end_pos': end_idx,
                'start_time': self.start_positions[start_idx],
                'end_time': self.end_positions[end_idx],
                'chords': tuple(self.chords[start_idx:end_idx+1])
            }
        
        # Generate section labels
        self._generate_section_labels()
        return self.sections
    
    def _extract_chord_features(self, window_size=8):
        """Extract features for chord sequences using sliding windows"""
        if len(self.chords) < window_size:
            window_size = len(self.chords)
            
        features = []
        
        # Create sliding windows of chords
        for i in range(0, len(self.chords) - window_size + 1, max(1, window_size // 2)):
            window = self.chords[i:i+window_size]
            
            # Create binary feature vector
            feature_vector = np.zeros(len(self.unique_chords))
            for chord in window:
                if chord in self.unique_chords:
                    feature_vector[self.unique_chords.index(chord)] = 1
                    
            features.append(feature_vector)
            
        return np.array(features)
    
    def _pattern_similarity(self, pattern1, pattern2):
        """Calculate similarity between two chord patterns"""
        # Handle empty patterns
        if not pattern1 or not pattern2:
            return 0
            
        # Use difflib to compare sequences
        matcher = difflib.SequenceMatcher(None, pattern1, pattern2)
        return matcher.ratio()
    
    def _generate_section_labels(self):
        """Generate sequential section labels based on position"""
        # Sort sections by start position
        sorted_sections = sorted(
            [(name, data['start_pos']) for name, data in self.sections.items()],
            key=lambda x: x[1]
        )
        
        # Create sequential list of section labels
        self.section_labels = [name for name, _ in sorted_sections]
        
        return self.section_labels
    
    def get_chord_for_section(self, section_name):
        """Get the chord progression for a specific section"""
        if section_name in self.sections:
            return self.sections[section_name]['chords']
        return []
    
    def print_structure(self):
        """Print the song structure in a readable format"""
        print("\nSONGWRITER'S ANALYSIS - SONG STRUCTURE:")
        print("="*60)
        
        for section_name in self.section_labels:
            section = self.sections[section_name]
            print(f"\n{section_name} - {section['start_time']:.2f}s to {section['end_time']:.2f}s:")
            print("-"*60)
            
            # Print chord progression
            chord_str = " - ".join(section['chords'])
            
            # If too long, break it up
            if len(chord_str) > 70:
                chunks = []
                current_chunk = []
                for chord in section['chords']:
                    current_chunk.append(chord)
                    if len(" - ".join(current_chunk)) > 65:
                        chunks.append(" - ".join(current_chunk))
                        current_chunk = []
                if current_chunk:
                    chunks.append(" - ".join(current_chunk))
                print("\n".join(chunks))
            else:
                print(chord_str)
                
        print("\n" + "="*60)
        
        class ChordProcessor:
    """Class to process chord data and convert to MIDI"""
    
    def __init__(self):
        # Dictionary mapping chord names to MIDI note numbers
        # Starting with C3 (MIDI note 48) as base
        self.chord_map = {
            # Major chords
            "C:maj": [48, 52, 55, 60],     # C, E, G, C
            "C#:maj": [49, 53, 56, 61],    # C#, F, G#, C#
            "Db:maj": [49, 53, 56, 61],    # Same as C#
            "D:maj": [50, 54, 57, 62],     # D, F#, A, D
            "D#:maj": [51, 55, 58, 63],    # D#, G, A#, D#
            "Eb:maj": [51, 55, 58, 63],    # Same as D#
            "E:maj": [52, 56, 59, 64],     # E, G#, B, E
            "F:maj": [53, 57, 60, 65],     # F, A, C, F
            "F#:maj": [54, 58, 61, 66],    # F#, A#, C#, F#
            "Gb:maj": [54, 58, 61, 66],    # Same as F#
            "G:maj": [55, 59, 62, 67],     # G, B, D, G
            "G#:maj": [56, 60, 63, 68],    # G#, C, D#, G#
            "Ab:maj": [56, 60, 63, 68],    # Same as G#
            "A:maj": [57, 61, 64, 69],     # A, C#, E, A
            "A#:maj": [58, 62, 65, 70],    # A#, D, F, A#
            "Bb:maj": [58, 62, 65, 70],    # Same as A#
            "B:maj": [59, 63, 66, 71],     # B, D#, F#, B
            
            # Minor chords (m)
            "C:min": [48, 51, 55, 60],    # C, Eb, G, C
            "C#:min": [49, 52, 56, 61],   # C#, E, G#, C#
            "Db:min": [49, 52, 56, 61],   # Same as C#m
            "D:min": [50, 53, 57, 62],    # D, F, A, D
            "D#:min": [51, 54, 58, 63],   # D#, F#, A#, D#
            "Eb:min": [51, 54, 58, 63],   # Same as D#m
            "E:min": [52, 55, 59, 64],    # E, G, B, E
            "F:min": [53, 56, 60, 65],    # F, Ab, C, F
            "F#:min": [54, 57, 61, 66],   # F#, A, C#, F#
            "Gb:min": [54, 57, 61, 66],   # Same as F#m
            "G:min": [55, 58, 62, 67],    # G, Bb, D, G
            "G#:min": [56, 59, 63, 68],   # G#, B, D#, G#
            "Ab:min": [56, 59, 63, 68],   # Same as G#m
            "A:min": [57, 60, 64, 69],    # A, C, E, A
            "A#:min": [58, 61, 65, 70],   # A#, C#, F, A#
            "Bb:min": [58, 61, 65, 70],   # Same as A#m
            "B:min": [59, 62, 66, 71],    # B, D, F#, B
            
            # Seventh chords (7)
            "C:7": [48, 52, 55, 58],    # C, E, G, Bb
            "C#:7": [49, 53, 56, 59],   # C#, F, G#, B
            "D:7": [50, 54, 57, 60],    # D, F#, A, C
            "D#:7": [51, 55, 58, 61],   # D#, G, A#, C#
            "E:7": [52, 56, 59, 62],    # E, G#, B, D
            "F:7": [53, 57, 60, 63],    # F, A, C, Eb
            "F#:7": [54, 58, 61, 64],   # F#, A#, C#, E
            "G:7": [55, 59, 62, 65],    # G, B, D, F
            "G#:7": [56, 60, 63, 66],   # G#, C, D#, F#
            "A:7": [57, 61, 64, 67],    # A, C#, E, G
            "A#:7": [58, 62, 65, 68],   # A#, D, F, G#
            "B:7": [59, 63, 66, 69],    # B, D#, F#, A
            
            # Major seventh chords (maj7)
            "C:maj7": [48, 52, 55, 59], # C, E, G, B
            "C#:maj7": [49, 53, 56, 60], # C#, F, G#, C
            "D:maj7": [50, 54, 57, 61], # D, F#, A, C#
            "D#:maj7": [51, 55, 58, 62], # D#, G, A#, D
            "E:maj7": [52, 56, 59, 63], # E, G#, B, D#
            "F:maj7": [53, 57, 60, 64], # F, A, C, E
            "F#:maj7": [54, 58, 61, 65], # F#, A#, C#, F
            "G:maj7": [55, 59, 62, 66], # G, B, D, F#
            "G#:maj7": [56, 60, 63, 67], # G#, C, D#, G
            "A:maj7": [57, 61, 64, 68], # A, C#, E, G#
            "A#:maj7": [58, 62, 65, 69], # A#, D, F, A
            "B:maj7": [59, 63, 66, 70], # B, D#, F#, A#
            
            # Default chord for any unrecognized chord
            "N": [0, 0, 0, 0]          # Silent/No chord
        }
        
        # Add alternative chord naming conventions
        self._add_chord_alternatives()
    
    def _add_chord_alternatives(self):
        """Add alternative chord names to the chord map"""
        alternatives = {
            # Major alternatives (C to Cmaj)
            "C": "C:maj", "C#": "C#:maj", "Db": "Db:maj", 
            "D": "D:maj", "D#": "D#:maj", "Eb": "Eb:maj",
            "E": "E:maj", "F": "F:maj", "F#": "F#:maj", 
            "Gb": "Gb:maj", "G": "G:maj", "G#": "G#:maj",
            "Ab": "Ab:maj", "A": "A:maj", "A#": "A#:maj", 
            "Bb": "Bb:maj", "B": "B:maj",
            
            # Minor alternatives (Cm to C:min)
            "Cm": "C:min", "C#m": "C#:min", "Dbm": "Db:min",
            "Dm": "D:min", "D#m": "D#:min", "Ebm": "Eb:min",
            "Em": "E:min", "Fm": "F:min", "F#m": "F#:min",
            "Gbm": "Gb:min", "Gm": "G:min", "G#m": "G#:min",
            "Abm": "Ab:min", "Am": "A:min", "A#m": "A#:min",
            "Bbm": "Bb:min", "Bm": "B:min",
            
            # Seventh alternatives (C7 to C:7)
            "C7": "C:7", "C#7": "C#:7", "Db7": "Db:7",
            "D7": "D:7", "D#7": "D#:7", "Eb7": "Eb:7",
            "E7": "E:7", "F7": "F:7", "F#7": "F#:7",
            "Gb7": "Gb:7", "G7": "G:7", "G#7": "G#:7",
            "Ab7": "Ab:7", "A7": "A:7", "A#7": "A#:7",
            "Bb7": "Bb:7", "B7": "B:7",
            
            # Major seventh alternatives (Cmaj7 to C:maj7)
            "Cmaj7": "C:maj7", "C#maj7": "C#:maj7", "Dbmaj7": "Db:maj7",
            "Dmaj7": "D:maj7", "D#maj7": "D#:maj7", "Ebmaj7": "Eb:maj7",
            "Emaj7": "E:maj7", "Fmaj7": "F:maj7", "F#maj7": "F#:maj7",
            "Gbmaj7": "Gb:maj7", "Gmaj7": "G:maj7", "G#maj7": "G#:maj7",
            "Abmaj7": "Ab:maj7", "Amaj7": "A:maj7", "A#maj7": "A#:maj7",
            "Bbmaj7": "Bb:maj7", "Bmaj7": "B:maj7"
        }
        
        # Add all alternatives to the chord map
        for alt, standard in alternatives.items():
            if standard in self.chord_map and alt not in self.chord_map:
                self.chord_map[alt] = self.chord_map[standard]
    
    def parse_chord(self, chord_name):
        """Parse chord name and return corresponding MIDI notes"""
        # Clean up chord name
        clean_chord = str(chord_name).strip()
        
        # Handle special case for no chord
        if clean_chord == "N" or clean_chord == "":
            return self.chord_map["N"]
        
        # Try to match the chord directly
        if clean_chord in self.chord_map:
            return self.chord_map[clean_chord]
        
        # Try to normalize the chord format (e.g., "C:maj" or "Cmaj")
        normalized = self._normalize_chord_name(clean_chord)
        if normalized in self.chord_map:
            return self.chord_map[normalized]
        
        # For complex chords not in our map, try to find the closest match
        # Extract the root note
        match = re.match(r'([A-G][b#]?)(.*)$', clean_chord)
        if match:
            root, quality = match.groups()
            
            # Try root as major chord
            if root in self.chord_map:
                print(f"Using {root} for complex chord {clean_chord}")
                return self.chord_map[root]
                
            # Try root with major suffix
            root_maj = f"{root}:maj"
            if root_maj in self.chord_map:
                print(f"Using {root_maj} for complex chord {clean_chord}")
                return self.chord_map[root_maj]
                
            # Try root as minor
            root_min = f"{root}:min"
            if root_min in self.chord_map:
                print(f"Using {root_min} for complex chord {clean_chord}")
                return self.chord_map[root_min]
                
            # Try root as minor alternative
            root_m = f"{root}m"
            if root_m in self.chord_map:
                print(f"Using {root_m} for complex chord {clean_chord}")
                return self.chord_map[root_m]
        
        # If all fails, return C major as fallback
        print(f"Unrecognized chord: {clean_chord}, using C major as fallback")
        return self.chord_map["C:maj"]
    
    def _normalize_chord_name(self, chord_name):
        """Normalize chord names to match our dictionary format"""
        # Map for converting alternative formats to our standard format
        pattern_map = [
            # Major chord patterns
            (r'^([A-G][b#]?)$', r'\1:maj'),  # C -> C:maj
            (r'^([A-G][b#]?)maj$', r'\1:maj'),  # Cmaj -> C:maj
            
            # Minor chord patterns
            (r'^([A-G][b#]?)min$', r'\1:min'),  # Cmin -> C:min
            (r'^([A-G][b#]?)m$', r'\1:min'),  # Cm -> C:min
            
            # Seventh chord patterns
            (r'^([A-G][b#]?)7$', r'\1:7'),  # C7 -> C:7
            
            # Major seventh patterns
            (r'^([A-G][b#]?)maj7$', r'\1:maj7'),  # Cmaj7 -> C:maj7
            (r'^([A-G][b#]?)M7$', r'\1:maj7'),  # CM7 -> C:maj7
        ]
        
        # Try each pattern
        for pattern, replacement in pattern_map:
            if re.match(pattern, chord_name):
                return re.sub(pattern, replacement, chord_name)
        
        return chord_name
    
    def create_midi_from_structure(self, chord_sequence, output_file=None, bpm=120):
        """Create a MIDI file from a chord sequence and song structure"""
        try:
            # Make sure chord sequence has structure analyzed
            if not chord_sequence.sections:
                chord_sequence.analyze_structure()
            
            # Get song title if possible
            title = os.path.splitext(os.path.basename(output_file))[0] if output_file else "song"
            
            # Create a new MIDI file
            midi_file = MidiFile(ticks_per_beat=480)  # Standard MIDI resolution
            
            # Create a track for the song info
            info_track = MidiTrack()
            midi_file.tracks.append(info_track)
            
            # Add metadata
            info_track.append(mido.MetaMessage('track_name', name=title, time=0))
            info_track.append(mido.MetaMessage('copyright', text='Generated by Song Structure Analyzer', time=0))
            
            # Add tempo and time signature
            info_track.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm), time=0))
            info_track.append(mido.MetaMessage('time_signature', numerator=4, denominator=4, 
                                              clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
            
            # Create a track for the chords
            chord_track = MidiTrack()
            midi_file.tracks.append(chord_track)
            
            # Set instrument to piano (program change 0)
            chord_track.append(Message('program_change', program=0, time=0))
            
            # Calculate ticks per quarter note (1 beat)
            ticks_per_quarter = 480
            
            # Process each section in order
            current_time = 0
            
            for section_name in chord_sequence.section_labels:
                # Add a marker for the section
                chord_track.append(mido.MetaMessage('marker', text=section_name, time=current_time))
                current_time = 0
                
                # Get chords for this section
                section = chord_sequence.sections[section_name]
                chords = section['chords']
                
                # Process each chord
                for chord_name in chords:
                    # Convert chord to MIDI notes
                    notes = self.parse_chord(chord_name)
                    
                    # Add each note in the chord
                    for i, note in enumerate(notes):
                        if note > 0:  # Skip silent notes
                            # First note includes the time offset
                            if i == 0:
                                chord_track.append(Message('note_on', note=note, velocity=100, time=current_time))
                            else:
                                chord_track.append(Message('note_on', note=note, velocity=100, time=0))
                    
                    # Reset current time for the next chord
                    current_time = 0
                    
                    # Each chord lasts exactly one quarter note
                    for i, note in enumerate(notes):
                        if note > 0:  # Skip silent notes
                            # First note includes the time offset
                            if i == 0:
                                chord_track.append(Message('note_off', note=note, velocity=64, time=ticks_per_quarter))
                            else:
                                chord_track.append(Message('note_off', note=note, velocity=64, time=0))
            
            # Save the MIDI file
            if output_file is None:
                # Create a default filename
                if hasattr(chord_sequence, 'title'):
                    base_name = chord_sequence.title
                else:
                    base_name = "song_analysis"
                
                output_file = f"{base_name}_structure.mid"
            
            midi_file.save(output_file)
            return output_file
            
        except Exception as e:
            raise Exception(f"Error creating MIDI file: {str(e)}")


def analyze_csv_to_midi(csv_file, output_file=None, bpm=120):
    """Analyze a CSV file containing chord data and generate a MIDI file"""
    try:
        # Read the CSV file
        df = pd.read_csv(csv_file)
        
        # Validate required columns
        required_columns = ['chord', 'start', 'end']
        for col in required_columns:
            if col not in df.columns:
                raise ValueError(f"Missing required column: {col}")
        
        # Extract chord data
        chords = df['chord'].tolist()
        start_positions = df['start'].tolist()
        end_positions = df['end'].tolist()
        
        # Create chord sequence
        chord_seq = ChordSequence(chords, start_positions, end_positions)
        
        # Analyze structure
        chord_seq.analyze_structure()
        
        # Print the structure analysis
        chord_seq.print_structure()
        
        # Create processor and generate MIDI
        processor = ChordProcessor()
        
        # If no output file specified, create one based on input file name
        if output_file is None:
            base_name = os.path.splitext(os.path.basename(csv_file))[0]
            output_file = f"{base_name}_analysis.mid"
        
        # Generate MIDI file
        result_file = processor.create_midi_from_structure(chord_seq, output_file, bpm)
        
        print(f"\nMIDI file created: {result_file}")
        return result_file
    
    except Exception as e:
        print(f"Error analyzing CSV: {str(e)}")
        raise
    
    class SongStructureAnalyzerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Song Structure Analyzer")
        self.root.geometry("600x450")
        self.root.configure(bg="#333333")
        
        # Create main frame
        main_frame = Frame(root, padx=20, pady=20, bg="#333333")
        main_frame.pack(fill="both", expand=True)
        
        # Title label
        title_label = Label(main_frame, text="Song Structure Analyzer", 
                           font=("Arial", 16, "bold"), bg="#333333", fg="white")
        title_label.pack(pady=(0, 20))
        
        # Description
        desc_label = Label(main_frame, text="Analyzes chord CSVs and identifies verse/chorus structure", 
                          bg="#333333", fg="#AAAAAA", font=("Arial", 10))
        desc_label.pack(pady=(0, 20))
        
        # File selection
        file_frame = Frame(main_frame, bg="#333333")
        file_frame.pack(fill="x", pady=10)
        
        file_label = Label(file_frame, text="CSV File:", bg="#333333", fg="white", font=("Arial", 10))
        file_label.pack(side="left", padx=(0, 10))
        
        self.file_path_var = StringVar()
        file_entry = Entry(file_frame, textvariable=self.file_path_var, width=40)
        file_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        browse_button = Button(file_frame, text="Browse", command=self.browse_file, 
                              bg="#007BFF", fg="white", padx=10)
        browse_button.pack(side="right")
        
        # BPM setting
        bpm_frame = Frame(main_frame, bg="#333333")
        bpm_frame.pack(fill="x", pady=10)
        
        bpm_label = Label(bpm_frame, text="BPM:", bg="#333333", fg="white", font=("Arial", 10))
        bpm_label.pack(side="left", padx=(0, 5))
        
        self.bpm_var = StringVar(value="120")
        bpm_entry = Entry(bpm_frame, textvariable=self.bpm_var, width=5)
        bpm_entry.pack(side="left")
        
        # Options frame
        options_frame = Frame(main_frame, bg="#333333")
        options_frame.pack(fill="x", pady=10)
        
        # Output folder
        output_frame = Frame(main_frame, bg="#333333")
        output_frame.pack(fill="x", pady=10)
        
        output_label = Label(output_frame, text="Output File (optional):", bg="#333333", fg="white", font=("Arial", 10))
        output_label.pack(side="left", padx=(0, 10))
        
        self.output_path_var = StringVar()
        output_entry = Entry(output_frame, textvariable=self.output_path_var, width=40)
        output_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        output_browse_button = Button(output_frame, text="Browse", command=self.browse_output, 
                                     bg="#007BFF", fg="white", padx=10)
        output_browse_button.pack(side="right")
        
        # Analyze button
        analyze_button = Button(main_frame, text="Analyze and Generate MIDI", 
                               command=self.analyze, bg="#4CAF50", fg="white", 
                               font=("Arial", 12), padx=20, pady=10)
        analyze_button.pack(pady=20)
        
        # Status message
        self.status_var = StringVar()
        status_label = Label(main_frame, textvariable=self.status_var, 
                            fg="#4FC3F7", bg="#333333", wraplength=550, justify="left")
        status_label.pack(pady=10, fill="x")
    
    def browse_file(self):
        file_path = filedialog.askopenfilename(
            title="Select CSV File",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if file_path:
            self.file_path_var.set(file_path)
            
            # Auto-suggest output file name
            if not self.output_path_var.get():
                base_name = os.path.splitext(os.path.basename(file_path))[0]
                suggested_output = f"{base_name}_analysis.mid"
                self.output_path_var.set(suggested_output)
    
    def browse_output(self):
        file_path = filedialog.asksaveasfilename(
            title="Save MIDI File",
            defaultextension=".mid",
            filetypes=[("MIDI files", "*.mid"), ("All files", "*.*")]
        )
        if file_path:
            self.output_path_var.set(file_path)
    
    def analyze(self):
        # Get input CSV file
        csv_file = self.file_path_var.get()
        if not csv_file:
            messagebox.showerror("Error", "Please select a CSV file.")
            return
        
        # Get output file
        output_file = self.output_path_var.get() or None
        
        try:
            # Get BPM value
            bpm = int(self.bpm_var.get())
            if bpm < 30 or bpm > 300:
                messagebox.showwarning("Warning", "BPM should be between 30 and 300. Using 120 BPM instead.")
                bpm = 120
        except ValueError:
            messagebox.showwarning("Warning", "Invalid BPM value. Using 120 BPM instead.")
            bpm = 120
        
        try:
            # Update status
            self.status_var.set("Analyzing chord structure... Please wait.")
            self.root.update_idletasks()
            
            # Analyze CSV and create MIDI
            result_file = analyze_csv_to_midi(csv_file, output_file, bpm)
            
            # Show success message
            message = f"Analysis complete! MIDI file created:\n{result_file}"
            self.status_var.set(message)
            messagebox.showinfo("Success", message)
            
        except Exception as e:
            # Show error message
            error_message = f"Error: {str(e)}"
            self.status_var.set(error_message)
            messagebox.showerror("Error", error_message)
            
            # Print detailed error for debugging
            import traceback
            traceback.print_exc()


def main():
    """Main function to run the song structure analyzer"""
    print("\n=== Song Structure Analyzer and MIDI Generator ===")
    print("This tool analyzes CSV files with chord data and identifies song structure\n")
    
    # Start the app
    try:
        root = Tk()
        app = SongStructureAnalyzerApp(root)
        root.mainloop()
    except Exception as e:
        print(f"Error starting application: {str(e)}")
        import traceback
        traceback.print_exc()


# Main execution
if __name__ == "__main__":
    main()
    
    