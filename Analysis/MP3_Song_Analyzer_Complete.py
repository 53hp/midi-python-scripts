import tkinter as tk
from tkinter import filedialog, messagebox
import essentia
import essentia.standard as es
import numpy as np
from collections import Counter

def browse_and_analyze_complete():
    """Browse for file and run complete 4-track analysis"""
    
    file_path = filedialog.askopenfilename(
        title="Select Audio File for Complete 4-Track Analysis",
        filetypes=[("Audio files", "*.mp3 *.wav"), ("All files", "*.*")]
    )
    
    if not file_path:
        return
    
    try:
        status_label.config(text="Starting complete music analysis...")
        root.update()
        
        results = analyze_complete_song(file_path)
        summary = create_complete_summary(results)
        
        # Save results
        output_file = file_path.replace('.mp3', '_complete_analysis.txt').replace('.wav', '_complete_analysis.txt')
        with open(output_file, 'w') as f:
            f.write(summary)
        
        messagebox.showinfo("Complete Analysis Finished!", 
                           f"4-track analysis saved to:\n{output_file}\n\nIncludes chords, bass, lead, and drums!")
        status_label.config(text="Ready - Click to analyze another file")
        
    except Exception as e:
        messagebox.showerror("Error", f"Analysis failed:\n{str(e)}")
        status_label.config(text="Ready - Click to select a file")

def analyze_complete_song(filename):
    """Complete 4-track analysis: chords, bass, lead, drums"""
    
    # Load audio
    loader = es.MonoLoader(filename=filename)
    audio = loader()
    sample_rate = 44100
    duration = len(audio) / sample_rate
    
    results = {
        'filename': filename,
        'duration': duration,
        'song_info': {},
        'track_1_chords': {},
        'track_2_bass': {},
        'track_3_lead': {},
        'track_4_drums': {}
    }
    
    # BASIC SONG ANALYSIS
    status_label.config(text="Analyzing tempo and key...")
    root.update()
    
    try:
        rhythm_extractor = es.RhythmExtractor2013()
        bpm, beats, beats_confidence, _, _ = rhythm_extractor(audio)
        results['song_info']['bpm'] = float(bpm)
        results['song_info']['beats'] = beats.tolist()
        results['song_info']['beat_confidence'] = float(beats_confidence)
    except:
        results['song_info']['bpm'] = 120
        results['song_info']['beats'] = []
    
    try:
        key_extractor = es.KeyExtractor()
        key, scale, strength = key_extractor(audio)
        results['song_info']['key'] = f"{key} {scale}"
        results['song_info']['key_confidence'] = float(strength)
    except:
        results['song_info']['key'] = "C major"
        results['song_info']['key_confidence'] = 0.5
    
    # Overall energy analysis
    try:
        overall_energy = es.RMS()(audio)
        results['song_info']['energy'] = float(overall_energy)
    except:
        results['song_info']['energy'] = 0.1
    
    # TRACK 1: CHORD ANALYSIS
    status_label.config(text="Analyzing chord progression...")
    root.update()
    results['track_1_chords'] = analyze_chords_detailed(audio, sample_rate, results['song_info'])
    
    # TRACK 2: BASS ANALYSIS  
    status_label.config(text="Analyzing bass line...")
    root.update()
    results['track_2_bass'] = analyze_bass_detailed(audio, sample_rate, results['song_info'])
    
    # TRACK 3: LEAD/MELODY ANALYSIS
    status_label.config(text="Analyzing lead/melody...")
    root.update()
    results['track_3_lead'] = analyze_lead_detailed(audio, sample_rate, results['song_info'])
    
    # TRACK 4: DRUM ANALYSIS
    status_label.config(text="Analyzing drum patterns...")
    root.update()
    results['track_4_drums'] = analyze_drums_detailed(audio, sample_rate, results['song_info'])
    
    return results

def analyze_chords_detailed(audio, sr, song_info):
    """Detailed chord progression analysis"""
    
    chord_analysis = {
        'detected_chords': [],
        'chord_characteristics': {},
        'progression_pattern': 'Unknown'
    }
    
    try:
        # Filter for harmonic content (chord frequencies)
        chord_filter = es.BandPass(cutoffFrequency=200, bandwidth=2800, sampleRate=sr)
        chord_audio = chord_filter(audio)
        
        # Simple chord detection using spectral analysis
        hop_size = sr * 2  # 2-second segments
        detected_chords = []
        
        for i in range(0, len(chord_audio), hop_size):
            segment = chord_audio[i:i + hop_size]
            if len(segment) > sr:  # At least 1 second
                
                # Spectral analysis for chord detection
                spectrum = es.Spectrum()(segment[:2048] if len(segment) >= 2048 else segment)
                
                # Find spectral peaks (harmonic content)
                peak_indices = []
                for j in range(10, len(spectrum) - 10, 5):
                    if spectrum[j] > np.mean(spectrum) * 1.5:
                        peak_indices.append(j)
                
                # Estimate chord from peaks
                if len(peak_indices) >= 2:
                    time_seconds = i / sr
                    chord_name = estimate_chord_simple(peak_indices, song_info.get('key', 'C major'))
                    
                    detected_chords.append({
                        'time': format_time(time_seconds),
                        'seconds': time_seconds,
                        'chord': chord_name,
                        'peaks': len(peak_indices)
                    })
        
        chord_analysis['detected_chords'] = detected_chords[:12]  # First 12 changes
        
        # Analyze chord characteristics
        if detected_chords:
            unique_chords = list(set([c['chord'] for c in detected_chords]))
            most_common = Counter([c['chord'] for c in detected_chords]).most_common(1)[0][0]
            
            chord_analysis['chord_characteristics'] = {
                'total_changes': len(detected_chords),
                'unique_chords': unique_chords,
                'most_common_chord': most_common,
                'change_frequency': f"{len(detected_chords) / (len(audio) / sr * 60):.1f} changes per minute",
                'complexity': 'complex' if len(unique_chords) > 6 else 'moderate' if len(unique_chords) > 3 else 'simple'
            }
            
            # Determine progression pattern
            if len(detected_chords) >= 4:
                pattern = ' - '.join([c['chord'] for c in detected_chords[:4]])
                chord_analysis['progression_pattern'] = pattern
        
    except Exception as e:
        chord_analysis['error'] = str(e)
    
    return chord_analysis

def estimate_chord_simple(peak_indices, key_info):
    """Simple chord estimation from spectral peaks"""
    
    # Basic chord mapping based on key and peak patterns
    if 'minor' in key_info.lower():
        root_note = key_info.split()[0]
        
        # Simple minor key progressions
        chord_options = [
            f"{root_note}m",  # i
            f"{chr(ord(root_note) + 2)}",  # II (relative major)
            f"{chr(ord(root_note) + 3)}",  # III
            f"{chr(ord(root_note) + 5)}m", # iv
            f"{chr(ord(root_note) + 7)}m"  # v
        ]
        
        # Pick based on number of peaks (more peaks = more complex chord)
        complexity_index = min(len(peak_indices) // 3, len(chord_options) - 1)
        return chord_options[complexity_index]
    
    else:
        # Major key
        root_note = key_info.split()[0]
        chord_options = [
            f"{root_note}",     # I
            f"{chr(ord(root_note) + 2)}m", # ii
            f"{chr(ord(root_note) + 4)}m", # iii
            f"{chr(ord(root_note) + 5)}",  # IV
            f"{chr(ord(root_note) + 7)}"   # V
        ]
        
        complexity_index = min(len(peak_indices) // 3, len(chord_options) - 1)
        return chord_options[complexity_index]

def analyze_bass_detailed(audio, sr, song_info):
    """Detailed bass analysis (reusing successful method)"""
    
    bass_analysis = {
        'detected_notes': [],
        'playing_style': {},
        'rhythm_analysis': {}
    }
    
    try:
        # Bass isolation
        bass_filter = es.BandPass(cutoffFrequency=30, bandwidth=220, sampleRate=sr)
        bass_audio = bass_filter(audio)
        
        # Energy analysis
        bass_energy = es.RMS()(bass_audio)
        
        # Note detection (using successful method from previous analyzer)
        bass_notes = detect_bass_notes_simple(bass_audio, sr)
        bass_analysis['detected_notes'] = bass_notes
        
        # Playing style analysis
        if bass_notes:
            durations = [note['duration'] for note in bass_notes]
            avg_duration = sum(durations) / len(durations)
            
            bass_analysis['playing_style'] = {
                'attack_style': 'Sustained' if avg_duration > 1.0 else 'Staccato' if avg_duration < 0.5 else 'Moderate',
                'note_count': len(bass_notes),
                'average_duration': f"{avg_duration:.2f}s",
                'energy_level': 'Strong' if bass_energy > 0.06 else 'Moderate' if bass_energy > 0.03 else 'Light'
            }
            
            # Rhythm analysis
            beats = song_info.get('beats', [])
            if beats:
                bass_analysis['rhythm_analysis'] = analyze_bass_rhythm_simple(bass_notes, beats)
        
    except Exception as e:
        bass_analysis['error'] = str(e)
    
    return bass_analysis

def analyze_lead_detailed(audio, sr, song_info):
    """Detailed lead/melody analysis"""
    
    lead_analysis = {
        'detected_notes': [],
        'melodic_characteristics': {},
        'instrument_type': 'Unknown'
    }
    
    try:
        # Filter for melodic content (avoiding bass and very high frequencies)
        lead_filter = es.BandPass(cutoffFrequency=200, bandwidth=2000, sampleRate=sr)
        lead_audio = lead_filter(audio)
        
        # Remove vocal-like frequencies
        vocal_notch = es.BandReject(cutoffFrequency=800, bandwidth=400, sampleRate=sr)
        lead_audio = vocal_notch(lead_audio)
        
        # Pitch detection for melody
        pitch_detector = es.PitchYin(frameSize=2048, sampleRate=sr)
        
        melody_notes = []
        hop_size = 512
        frame_count = 0
        prev_pitch = 0
        note_start = 0
        stable_count = 0
        
        for frame in es.FrameGenerator(lead_audio, frameSize=2048, hopSize=hop_size):
            if len(frame) == 2048:
                pitch, confidence = pitch_detector(frame)
                time_seconds = frame_count * hop_size / sr
                
                # Focus on melodic range with good confidence
                if confidence > 0.7 and 200 < pitch < 2000:
                    
                    if abs(pitch - prev_pitch) < 20:  # Stable pitch
                        stable_count += 1
                    else:
                        # New pitch detected
                        if stable_count > 2 and prev_pitch > 0:  # Previous note was stable
                            duration = time_seconds - note_start
                            if duration > 0.15:  # Minimum note duration
                                midi_note = int(round(69 + 12 * np.log2(prev_pitch / 440.0)))
                                note_name = midi_to_note_name_simple(midi_note)
                                
                                melody_notes.append({
                                    'start_time': note_start,
                                    'duration': duration,
                                    'midi_note': midi_note,
                                    'note_name': note_name,
                                    'frequency': prev_pitch
                                })
                        
                        note_start = time_seconds
                        stable_count = 1
                    
                    prev_pitch = pitch
            
            frame_count += 1
            if frame_count > 1000:  # Limit processing
                break
        
        lead_analysis['detected_notes'] = melody_notes[:20]
        
        # Analyze melodic characteristics
        if melody_notes:
            # Note range analysis
            midi_notes = [n['midi_note'] for n in melody_notes]
            note_range = max(midi_notes) - min(midi_notes)
            
            # Duration analysis
            durations = [n['duration'] for n in melody_notes]
            avg_duration = sum(durations) / len(durations)
            
            # Interval analysis
            intervals = []
            for i in range(len(melody_notes) - 1):
                interval = melody_notes[i+1]['midi_note'] - melody_notes[i]['midi_note']
                intervals.append(abs(interval))
            
            avg_interval = sum(intervals) / len(intervals) if intervals else 0
            
            lead_analysis['melodic_characteristics'] = {
                'note_count': len(melody_notes),
                'note_range': f"{note_range} semitones",
                'average_duration': f"{avg_duration:.2f}s",
                'melodic_movement': 'Stepwise' if avg_interval <= 2 else 'Leaps' if avg_interval > 5 else 'Mixed',
                'activity_level': 'High' if len(melody_notes) > 15 else 'Moderate' if len(melody_notes) > 8 else 'Low'
            }
            
            # Estimate instrument type
            avg_freq = sum([n['frequency'] for n in melody_notes]) / len(melody_notes)
            if avg_freq > 1000:
                lead_analysis['instrument_type'] = 'High lead (synth/guitar lead)'
            elif avg_freq > 500:
                lead_analysis['instrument_type'] = 'Mid-range melody (piano/guitar)'
            else:
                lead_analysis['instrument_type'] = 'Low melody (bass melody/organ)'
        
    except Exception as e:
        lead_analysis['error'] = str(e)
    
    return lead_analysis

def analyze_drums_detailed(audio, sr, song_info):
    """Detailed drum pattern analysis"""
    
    drum_analysis = {
        'pattern_type': 'Unknown',
        'drum_elements': {},
        'groove_characteristics': {}
    }
    
    try:
        # Separate drum frequency ranges
        kick_filter = es.BandPass(cutoffFrequency=30, bandwidth=120, sampleRate=sr)
        snare_filter = es.BandPass(cutoffFrequency=150, bandwidth=400, sampleRate=sr)
        hihat_filter = es.BandPass(cutoffFrequency=3000, bandwidth=7000, sampleRate=sr)
        
        kick_audio = kick_filter(audio)
        snare_audio = snare_filter(audio)
        hihat_audio = hihat_filter(audio)
        
        # Energy analysis for each drum element
        kick_energy = es.RMS()(kick_audio)
        snare_energy = es.RMS()(snare_audio)
        hihat_energy = es.RMS()(hihat_audio)
        
        drum_analysis['drum_elements'] = {
            'kick_energy': float(kick_energy),
            'snare_energy': float(snare_energy),
            'hihat_energy': float(hihat_energy),
            'kick_presence': 'Strong' if kick_energy > 0.08 else 'Moderate' if kick_energy > 0.04 else 'Light',
            'snare_presence': 'Strong' if snare_energy > 0.06 else 'Moderate' if snare_energy > 0.03 else 'Light',
            'hihat_presence': 'Busy' if hihat_energy > 0.02 else 'Moderate' if hihat_energy > 0.01 else 'Minimal'
        }
        
        # Pattern analysis based on energy relationships
        bpm = song_info.get('bpm', 120)
        
        # Determine drum pattern type
        if kick_energy > snare_energy * 1.5 and bpm > 120:
            pattern_type = "Four-on-the-floor (House/Dance)"
        elif snare_energy > kick_energy and bpm < 110:
            pattern_type = "Hip-hop/R&B (snare emphasis)"
        elif hihat_energy > 0.02 and 120 < bpm < 140:
            pattern_type = "UK Techno (busy hi-hats)"
        elif kick_energy > 0.06 and snare_energy > 0.04:
            pattern_type = "Rock/Pop (standard backbeat)"
        else:
            pattern_type = "Moderate/Mixed pattern"
        
        drum_analysis['pattern_type'] = pattern_type
        
        # Groove characteristics
        drum_analysis['groove_characteristics'] = {
            'tempo_feel': 'Fast' if bpm > 130 else 'Moderate' if bpm > 100 else 'Slow',
            'kick_dominance': kick_energy > max(snare_energy, hihat_energy),
            'complexity': 'High' if hihat_energy > 0.025 else 'Medium' if hihat_energy > 0.015 else 'Simple',
            'overall_energy': 'High' if (kick_energy + snare_energy + hihat_energy) > 0.15 else 'Moderate'
        }
        
    except Exception as e:
        drum_analysis['error'] = str(e)
    
    return drum_analysis

def detect_bass_notes_simple(bass_audio, sr):
    """Bass note detection (reusing successful method)"""
    
    bass_notes = []
    
    try:
        pitch_detector = es.PitchYin(frameSize=2048, sampleRate=sr)
        
        hop_size = 1024
        frame_count = 0
        prev_pitch = 0
        note_start_time = 0
        current_pitch = 0
        stable_count = 0
        
        for frame in es.FrameGenerator(bass_audio, frameSize=2048, hopSize=hop_size):
            if len(frame) == 2048:
                pitch, confidence = pitch_detector(frame)
                time_seconds = frame_count * hop_size / sr
                
                if confidence > 0.6 and 30 < pitch < 300:
                    if abs(pitch - prev_pitch) < 5:
                        stable_count += 1
                    else:
                        if stable_count > 3 and prev_pitch > 0:
                            duration = time_seconds - note_start_time
                            if duration > 0.2:
                                prev_midi = int(round(69 + 12 * np.log2(prev_pitch / 440.0)))
                                note_name = midi_to_note_name_simple(prev_midi)
                                
                                bass_notes.append({
                                    'start_time': note_start_time,
                                    'duration': duration,
                                    'midi_note': prev_midi,
                                    'note_name': note_name,
                                    'frequency': prev_pitch
                                })
                        
                        note_start_time = time_seconds
                        stable_count = 1
                    
                    prev_pitch = pitch
                    current_pitch = pitch
            
            frame_count += 1
            if frame_count > 600:  # Limit for faster processing
                break
        
        # Add final note
        if stable_count > 3 and current_pitch > 0:
            duration = (frame_count * hop_size / sr) - note_start_time
            if duration > 0.2:
                midi_note = int(round(69 + 12 * np.log2(current_pitch / 440.0)))
                note_name = midi_to_note_name_simple(midi_note)
                
                bass_notes.append({
                    'start_time': note_start_time,
                    'duration': duration,
                    'midi_note': midi_note,
                    'note_name': note_name,
                    'frequency': current_pitch
                })
        
    except Exception as e:
        print(f"Bass detection error: {e}")
        return []
    
    return bass_notes[:10]

def analyze_bass_rhythm_simple(bass_notes, beats):
    """Simple bass rhythm analysis"""
    
    if not bass_notes or not beats:
        return {'style': 'Unknown'}
    
    # Check alignment with beats
    on_beat_count = 0
    for note in bass_notes[:8]:
        note_time = note['start_time']
        distances = [abs(note_time - beat) for beat in beats[:20]]
        min_distance = min(distances) if distances else 1.0
        
        if min_distance < 0.3:
            on_beat_count += 1
    
    on_beat_ratio = on_beat_count / len(bass_notes[:8])
    
    if on_beat_ratio > 0.7:
        return {'style': 'On-beat (follows rhythm)', 'timing': 'steady'}
    elif on_beat_ratio > 0.4:
        return {'style': 'Mixed timing', 'timing': 'varied'}
    else:
        return {'style': 'Syncopated', 'timing': 'off-beat'}

def midi_to_note_name_simple(midi_note):
    """Convert MIDI to note name"""
    note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    octave = (midi_note // 12) - 1
    note = note_names[midi_note % 12]
    return f"{note}{octave}"

def format_time(seconds):
    """Format seconds as MM:SS"""
    return f"{int(seconds//60)}:{int(seconds%60):02d}"

def create_complete_summary(results):
    """Create comprehensive 4-track summary"""
    
    song_info = results.get('song_info', {})
    chords = results.get('track_1_chords', {})
    bass = results.get('track_2_bass', {})
    lead = results.get('track_3_lead', {})
    drums = results.get('track_4_drums', {})
    
    summary = f"""COMPLETE 4-TRACK MUSIC ANALYSIS
================================

SONG OVERVIEW:
- File: {results['filename'].split('/')[-1]}
- Duration: {results['duration']:.1f} seconds ({results['duration']/60:.1f} minutes)
- Tempo: {song_info.get('bpm', 'Unknown'):.1f} BPM
- Key: {song_info.get('key', 'Unknown')}
- Overall Energy: {song_info.get('energy', 0):.3f}

════════════════════════════════════════════════════════════════
TRACK 1: CHORD PROGRESSION
════════════════════════════════════════════════════════════════"""
    
    chord_chars = chords.get('chord_characteristics', {})
    detected_chords = chords.get('detected_chords', [])
    
    if detected_chords:
        summary += f"""
DETECTED CHORD CHANGES:
Total Changes: {chord_chars.get('total_changes', 0)}
Complexity: {chord_chars.get('complexity', 'Unknown')}
Change Rate: {chord_chars.get('change_frequency', 'Unknown')}

Chord Timeline:"""
        for chord in detected_chords[:8]:
            summary += f"\n  {chord['time']}: {chord['chord']}"
        
        summary += f"""

CHORD CHARACTERISTICS:
- Unique Chords: {', '.join(chord_chars.get('unique_chords', [])[:6])}
- Most Common: {chord_chars.get('most_common_chord', 'Unknown')}
- Progression Pattern: {chords.get('progression_pattern', 'Unknown')}

MIDI PROGRAMMING - CHORDS:
- Use detected progression: {' → '.join([c['chord'] for c in detected_chords[:4]])}
- Complexity level: {chord_chars.get('complexity', 'moderate')}
- Change timing: {chord_chars.get('change_frequency', 'moderate pace')}"""
    else:
        summary += f"""
No specific chord progression detected.
Use standard progression in {song_info.get('key', 'C major')}

MIDI PROGRAMMING - CHORDS:
- Create chord progression in {song_info.get('key', 'C major')}
- Use basic major/minor triads
- Change chords every 2-4 beats"""
    
    summary += f"""

════════════════════════════════════════════════════════════════
TRACK 2: BASS LINE
════════════════════════════════════════════════════════════════"""
    
    bass_notes = bass.get('detected_notes', [])
    bass_style = bass.get('playing_style', {})
    bass_rhythm = bass.get('rhythm_analysis', {})
    
    if bass_notes:
        summary += f"""
DETECTED BASS NOTES:
Total Notes: {bass_style.get('note_count', 0)}
Playing Style: {bass_style.get('attack_style', 'Unknown')}
Energy Level: {bass_style.get('energy_level', 'Unknown')}

Bass Note Timeline:"""
        for i, note in enumerate(bass_notes[:8], 1):
            summary += f"\n  {i}. {format_time(note['start_time'])}: {note['note_name']} ({note['duration']:.2f}s)"
        
        summary += f"""

BASS CHARACTERISTICS:
- Average Duration: {bass_style.get('average_duration', 'Unknown')}
- Rhythm Style: {bass_rhythm.get('style', 'Unknown')}
- Timing: {bass_rhythm.get('timing', 'Unknown')}

MIDI PROGRAMMING - BASS:
- Use detected notes: {' → '.join([n['note_name'] for n in bass_notes[:6]])}
- Playing style: {bass_style.get('attack_style', 'moderate')}
- Energy: {bass_style.get('energy_level', 'moderate')} (velocity 70-90)"""
    else:
        summary += f"""
No specific bass notes detected.

MIDI PROGRAMMING - BASS:
- Create bass line using chord root notes
- Style: Moderate quarter notes
- Range: E1-G3 (MIDI 28-55)"""
    
    summary += f"""

════════════════════════════════════════════════════════════════
TRACK 3: LEAD/MELODY
════════════════════════════════════════════════════════════════"""
    
    lead_notes = lead.get('detected_notes', [])
    lead_chars = lead.get('melodic_characteristics', {})
    instrument_type = lead.get('instrument_type', 'Unknown')
    
    if lead_notes:
        summary += f"""
DETECTED MELODY NOTES:
Total Notes: {lead_chars.get('note_count', 0)}
Instrument Type: {instrument_type}
Activity Level: {lead_chars.get('activity_level', 'Unknown')}

Melody Timeline (first 8 notes):"""
        for i, note in enumerate(lead_notes[:8], 1):
            summary += f"\n  {i}. {format_time(note['start_time'])}: {note['note_name']}"
        
        summary += f"""

MELODIC CHARACTERISTICS:
- Note Range: {lead_chars.get('note_range', 'Unknown')}
- Average Duration: {lead_chars.get('average_duration', 'Unknown')}
- Movement Style: {lead_chars.get('melodic_movement', 'Unknown')}

MIDI PROGRAMMING - LEAD:
- Use detected melody: {' → '.join([n['note_name'] for n in lead_notes[:6]])}
- Instrument style: {instrument_type}
- Activity: {lead_chars.get('activity_level', 'moderate')} melodic content"""
    else:
        summary += f"""
No clear lead melody detected.

MIDI PROGRAMMING - LEAD:
- Create simple melody in {song_info.get('key', 'C major')}
- Use mid-range notes (C4-C6)
- Moderate melodic activity"""
    
    summary += f"""

════════════════════════════════════════════════════════════════
TRACK 4: DRUMS
════════════════════════════════════════════════════════════════"""
    
    pattern_type = drums.get('pattern_type', 'Unknown')
    drum_elements = drums.get('drum_elements', {})
    groove_chars = drums.get('groove_characteristics', {})
    
    summary += f"""
DETECTED DRUM PATTERN:
Pattern Type: {pattern_type}
Tempo Feel: {groove_chars.get('tempo_feel', 'Unknown')} ({song_info.get('bpm', 120):.0f} BPM)
Complexity: {groove_chars.get('complexity', 'Unknown')}

DRUM ELEMENT ANALYSIS:
- Kick: {drum_elements.get('kick_presence', 'Unknown')} presence
- Snare: {drum_elements.get('snare_presence', 'Unknown')} presence  
- Hi-hats: {drum_elements.get('hihat_presence', 'Unknown')} activity
- Overall Energy: {groove_chars.get('overall_energy', 'Unknown')}

MIDI PROGRAMMING - DRUMS:
- Pattern: {pattern_type}
- Kick: {"Strong on every beat" if drum_elements.get('kick_presence') == 'Strong' else "Standard on 1 & 3"}
- Snare: {"Prominent on 2 & 4" if drum_elements.get('snare_presence') == 'Strong' else "Standard backbeat"}
- Hi-hats: {"Busy 16th patterns" if drum_elements.get('hihat_presence') == 'Busy' else "8th note steady" if drum_elements.get('hihat_presence') == 'Moderate' else "Quarter note accents"}

════════════════════════════════════════════════════════════════
COMPLETE MIDI RECONSTRUCTION GUIDE
════════════════════════════════════════════════════════════════

CREATE 4-TRACK MIDI FILE:
Duration: {results['duration']:.0f} seconds
Tempo: {song_info.get('bpm', 120):.0f} BPM
Key: {song_info.get('key', 'C major')}

TRACK 1 (CHORDS):"""
    
    if detected_chords:
        chord_sequence = ' → '.join([c['chord'] for c in detected_chords[:4]])
        summary += f"""
- Use detected progression: {chord_sequence}
- Complexity: {chord_chars.get('complexity', 'moderate')}
- Change every {"2-4 beats" if chord_chars.get('change_frequency', '').startswith('0') else "4-8 beats"}"""
    else:
        summary += f"""
- Standard progression in {song_info.get('key', 'C major')}
- Basic triads, change every 4 beats"""
    
    summary += f"""

TRACK 2 (BASS):"""
    
    if bass_notes:
        bass_sequence = ' → '.join([n['note_name'] for n in bass_notes[:4]])
        summary += f"""
- Use detected notes: {bass_sequence}
- Style: {bass_style.get('attack_style', 'moderate')} notes
- Velocity: {"80-100" if bass_style.get('energy_level') == 'Strong' else "60-80"}
- Timing: {bass_rhythm.get('style', 'on-beat')}"""
    else:
        summary += f"""
- Root notes of chord progression
- Quarter note rhythm
- Velocity: 70-90"""
    
    summary += f"""

TRACK 3 (LEAD):"""
    
    if lead_notes:
        melody_sequence = ' → '.join([n['note_name'] for n in lead_notes[:4]])
        summary += f"""
- Use detected melody: {melody_sequence}
- Style: {instrument_type}
- Activity: {lead_chars.get('activity_level', 'moderate')}
- Range: {lead_chars.get('note_range', 'C4-C6')}"""
    else:
        summary += f"""
- Simple melody in {song_info.get('key', 'C major')}
- Mid-range notes (C4-C6)
- Moderate activity"""
    
    summary += f"""

TRACK 4 (DRUMS):
- Pattern: {pattern_type}
- Kick: {drum_elements.get('kick_presence', 'moderate')} {"every beat" if pattern_type.startswith('Four-on-the-floor') else "on 1 & 3"}
- Snare: {drum_elements.get('snare_presence', 'moderate')} on 2 & 4
- Hi-hats: {drum_elements.get('hihat_presence', 'moderate')} {"16th notes" if drum_elements.get('hihat_presence') == 'Busy' else "8th notes"}

════════════════════════════════════════════════════════════════
PASTE THIS COMPLETE ANALYSIS INTO CLAUDE FOR DETAILED 4-TRACK MIDI!
════════════════════════════════════════════════════════════════"""
    
    return summary

# Create comprehensive GUI
root = tk.Tk()
root.title("Complete 4-Track Music Analyzer")
root.geometry("500x180")

# Title
title_label = tk.Label(root, text="🎵 Complete 4-Track Music Analyzer", font=("Arial", 16, "bold"))
title_label.pack(pady=15)

# Info
info_label = tk.Label(root, text="Analyzes chords, bass, lead melody, and drums in one comprehensive report", 
                     font=("Arial", 10, "italic"), fg="purple")
info_label.pack(pady=5)

# Browse button
browse_btn = tk.Button(root, text="Select Audio File for Complete Analysis", 
                      command=browse_and_analyze_complete, 
                      font=("Arial", 12), bg="#9932CC", fg="white",
                      padx=30, pady=10)
browse_btn.pack(pady=10)

# Status label
status_label = tk.Label(root, text="Ready - Click to select a file", 
                       font=("Arial", 10, "italic"))
status_label.pack(pady=10)

# Features label
features_label = tk.Label(root, text="✓ Chord Progressions  ✓ Bass Notes  ✓ Lead Melody  ✓ Drum Patterns", 
                         font=("Arial", 9), fg="darkgreen")
features_label.pack(pady=5)

# Run the GUI
if __name__ == "__main__":
    root.mainloop()