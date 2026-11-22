import tkinter as tk
from tkinter import filedialog, messagebox
import essentia
import essentia.standard as es
import numpy as np
from collections import Counter

def browse_and_analyze_bass():
    """Browse for file and run bass analysis"""
    
    file_path = filedialog.askopenfilename(
        title="Select Audio File for Bass Analysis",
        filetypes=[("Audio files", "*.mp3 *.wav"), ("All files", "*.*")]
    )
    
    if not file_path:
        return
    
    try:
        status_label.config(text="Analyzing bass line...")
        root.update()
        
        results = analyze_bass_simple(file_path)
        summary = create_bass_summary(results)
        
        # Save results
        output_file = file_path.replace('.mp3', '_bass_analysis.txt').replace('.wav', '_bass_analysis.txt')
        with open(output_file, 'w') as f:
            f.write(summary)
        
        messagebox.showinfo("Bass Analysis Complete!", 
                           f"Bass analysis saved to:\n{output_file}")
        status_label.config(text="Ready - Click to analyze another file")
        
    except Exception as e:
        messagebox.showerror("Error", f"Bass analysis failed:\n{str(e)}")
        status_label.config(text="Ready - Click to select a file")

def analyze_bass_simple(filename):
    """Simple but effective bass analysis"""
    
    # Load audio
    loader = es.MonoLoader(filename=filename)
    audio = loader()
    sample_rate = 44100
    duration = len(audio) / sample_rate
    
    results = {
        'duration': duration,
        'bass_notes': [],
        'bass_characteristics': {},
        'filename': filename
    }
    
    # Basic song analysis
    try:
        rhythm_extractor = es.RhythmExtractor2013()
        bpm, beats, beats_confidence, _, _ = rhythm_extractor(audio)
        results['bpm'] = float(bpm)
        results['beats'] = beats.tolist()
        results['beat_confidence'] = float(beats_confidence)
    except:
        results['bpm'] = 120
        results['beats'] = []
        results['beat_confidence'] = 0.5
    
    try:
        key_extractor = es.KeyExtractor()
        key, scale, strength = key_extractor(audio)
        results['key'] = f"{key} {scale}"
        results['key_confidence'] = float(strength)
    except:
        results['key'] = "C minor"
        results['key_confidence'] = 0.5
    
    # Bass isolation
    status_label.config(text="Isolating bass frequencies...")
    root.update()
    
    try:
        bass_filter = es.BandPass(cutoffFrequency=30, bandwidth=220, sampleRate=sample_rate)
        bass_audio = bass_filter(audio)
        
        # Basic bass energy analysis
        bass_energy = es.RMS()(bass_audio)
        results['bass_energy'] = float(bass_energy)
        
        if bass_energy > 0.08:
            bass_presence = "Very strong bass"
        elif bass_energy > 0.05:
            bass_presence = "Strong bass line"
        elif bass_energy > 0.02:
            bass_presence = "Moderate bass"
        else:
            bass_presence = "Light bass"
        
        results['bass_presence'] = bass_presence
        
    except Exception as e:
        results['bass_presence'] = "Bass analysis failed"
        results['bass_energy'] = 0
        bass_audio = audio  # Fallback
    
    # Simple pitch detection
    status_label.config(text="Detecting bass notes...")
    root.update()
    
    bass_notes = detect_bass_notes_simple(bass_audio, sample_rate)
    results['bass_notes'] = bass_notes
    
    # Analyze playing characteristics
    if bass_notes:
        results['bass_characteristics'] = analyze_bass_characteristics(bass_notes, results['beats'])
    else:
        results['bass_characteristics'] = {
            'style': 'No clear bass notes detected',
            'rhythm': 'Unknown',
            'range': 'Unknown'
        }
    
    return results

def detect_bass_notes_simple(bass_audio, sr):
    """Simple bass note detection using Essentia only"""
    
    bass_notes = []
    
    try:
        # Use Essentia's pitch detection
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
                
                # Only consider confident bass pitches
                if confidence > 0.6 and 30 < pitch < 300:
                    # Simple pitch to MIDI conversion
                    midi_note = int(round(69 + 12 * np.log2(pitch / 440.0)))
                    
                    # Check for stable pitch (same note for multiple frames)
                    if abs(pitch - prev_pitch) < 5:  # Similar pitch
                        stable_count += 1
                    else:
                        # Different pitch detected
                        if stable_count > 3 and prev_pitch > 0:  # Had stable previous note
                            # Save previous note
                            duration = time_seconds - note_start_time
                            if duration > 0.2:  # Minimum duration
                                prev_midi = int(round(69 + 12 * np.log2(prev_pitch / 440.0)))
                                note_name = midi_to_note_name_simple(prev_midi)
                                
                                bass_notes.append({
                                    'start_time': note_start_time,
                                    'duration': duration,
                                    'midi_note': prev_midi,
                                    'note_name': note_name,
                                    'frequency': prev_pitch
                                })
                        
                        # Start tracking new note
                        note_start_time = time_seconds
                        stable_count = 1
                    
                    prev_pitch = pitch
                    current_pitch = pitch
            
            frame_count += 1
            if frame_count > 800:  # Limit processing to ~20 seconds
                break
        
        # Add final note if stable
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
        print(f"Bass note detection error: {e}")
        return []
    
    return bass_notes[:15]  # Return first 15 detected notes

def midi_to_note_name_simple(midi_note):
    """Simple MIDI to note name conversion"""
    note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    octave = (midi_note // 12) - 1
    note = note_names[midi_note % 12]
    return f"{note}{octave}"

def analyze_bass_characteristics(bass_notes, beats):
    """Analyze bass playing characteristics"""
    
    characteristics = {}
    
    # Note duration analysis
    durations = [note['duration'] for note in bass_notes]
    avg_duration = sum(durations) / len(durations)
    
    if avg_duration > 1.5:
        characteristics['attack_style'] = "Sustained/Held notes"
    elif avg_duration < 0.5:
        characteristics['attack_style'] = "Short/Staccato notes"
    else:
        characteristics['attack_style'] = "Medium length notes"
    
    # Note range analysis
    midi_notes = [note['midi_note'] for note in bass_notes]
    if midi_notes:
        min_note = min(midi_notes)
        max_note = max(midi_notes)
        note_range = max_note - min_note
        
        characteristics['note_range'] = f"{midi_to_note_name_simple(min_note)} to {midi_to_note_name_simple(max_note)} ({note_range} semitones)"
        
        # Most common note
        note_counter = Counter([note['note_name'] for note in bass_notes])
        most_common = note_counter.most_common(1)[0][0]
        characteristics['most_common_note'] = most_common
    
    # Rhythm analysis (simplified)
    if beats and len(beats) > 4:
        beat_times = beats[:20]  # Use first 20 beats
        bass_times = [note['start_time'] for note in bass_notes[:10]]  # First 10 bass notes
        
        # Simple on-beat analysis
        on_beat_count = 0
        for bass_time in bass_times:
            # Find closest beat
            distances = [abs(bass_time - beat) for beat in beat_times]
            min_distance = min(distances) if distances else 1.0
            
            if min_distance < 0.2:  # Within 0.2 seconds of a beat
                on_beat_count += 1
        
        if len(bass_times) > 0:
            on_beat_ratio = on_beat_count / len(bass_times)
            if on_beat_ratio > 0.7:
                characteristics['rhythm_style'] = "Strongly follows beat pattern"
            elif on_beat_ratio > 0.4:
                characteristics['rhythm_style'] = "Mixed on/off beat timing"
            else:
                characteristics['rhythm_style'] = "Syncopated/off-beat emphasis"
        else:
            characteristics['rhythm_style'] = "Unable to determine"
    else:
        characteristics['rhythm_style'] = "No beat reference available"
    
    # Overall playing style
    note_count = len(bass_notes)
    if note_count > 10:
        characteristics['overall_style'] = "Active bass line with frequent note changes"
    elif note_count > 5:
        characteristics['overall_style'] = "Moderate bass activity"
    else:
        characteristics['overall_style'] = "Simple/minimal bass pattern"
    
    return characteristics

def create_bass_summary(results):
    """Create bass analysis summary"""
    
    bass_notes = results.get('bass_notes', [])
    characteristics = results.get('bass_characteristics', {})
    
    summary = f"""BASS LINE ANALYSIS REPORT
========================

FILE INFO:
- Duration: {results['duration']:.1f} seconds ({results['duration']/60:.1f} minutes)
- Tempo: {results.get('bpm', 'Unknown'):.1f} BPM
- Key: {results.get('key', 'Unknown')}
- Bass Energy Level: {results.get('bass_energy', 0):.3f}
- Bass Presence: {results.get('bass_presence', 'Unknown')}

DETECTED BASS NOTES:
=================="""
    
    if bass_notes:
        summary += f"\nTotal Bass Notes Detected: {len(bass_notes)}\n\n"
        summary += "Bass Note Timeline:\n"
        for i, note in enumerate(bass_notes, 1):
            minutes = int(note['start_time'] // 60)
            seconds = int(note['start_time'] % 60)
            summary += f"  {i:2d}. {minutes:02d}:{seconds:02d} - {note['note_name']} ({note['duration']:.2f}s)\n"
        
        # Note statistics
        note_names = [n['note_name'] for n in bass_notes]
        unique_notes = list(set(note_names))
        
        summary += f"\nBass Statistics:\n"
        summary += f"- Unique notes: {len(unique_notes)}\n"
        summary += f"- Notes used: {', '.join(unique_notes)}\n"
        summary += f"- Average note length: {sum([n['duration'] for n in bass_notes]) / len(bass_notes):.2f} seconds\n"
        
    else:
        summary += "\nNo clear bass notes detected in the analyzed portion.\n"
        summary += "This could mean:\n"
        summary += "- Bass is very quiet in the mix\n"
        summary += "- Bass is heavily processed/distorted\n"
        summary += "- No prominent bass instrument present\n"
    
    summary += f"""

PLAYING STYLE ANALYSIS:
====================="""
    
    if characteristics:
        summary += f"""
- Attack Style: {characteristics.get('attack_style', 'Unknown')}
- Note Range: {characteristics.get('note_range', 'Unknown')}
- Most Common Note: {characteristics.get('most_common_note', 'Unknown')}
- Rhythm Style: {characteristics.get('rhythm_style', 'Unknown')}
- Overall Character: {characteristics.get('overall_style', 'Unknown')}"""
    else:
        summary += "\nNo playing style analysis available"
    
    summary += f"""

MIDI PROGRAMMING RECOMMENDATIONS:
==============================="""
    
    if bass_notes:
        summary += f"""
Based on detected bass line:

TRACK SETUP:
- MIDI Channel: 2 (Bass)
- Note Range: {characteristics.get('note_range', 'E1-G3 (28-55)')}
- Most Used Note: {characteristics.get('most_common_note', 'Root note')}

PLAYING STYLE:
- Note Length: {characteristics.get('attack_style', 'Medium length notes')}
- Rhythm: {characteristics.get('rhythm_style', 'Follows chord changes')}
- Character: {characteristics.get('overall_style', 'Standard bass line')}

DETECTED NOTE SEQUENCE:
Use these actual detected notes in your MIDI:
{' → '.join([n['note_name'] for n in bass_notes[:8]])}{'...' if len(bass_notes) > 8 else ''}

VELOCITY SETTINGS:
- Use {"80-100 (strong)" if results.get('bass_energy', 0) > 0.06 else "60-80 (moderate)" if results.get('bass_energy', 0) > 0.03 else "50-70 (subtle)"} velocity
- {"Accent first beat of each bar" if characteristics.get('rhythm_style', '').startswith('Strongly') else "Vary velocity slightly for human feel"}"""
    else:
        summary += f"""
No specific bass notes detected. Recommendations for MIDI bass:

GENERAL BASS TRACK:
- Create bass line in {results.get('key', 'C minor')}
- Use root notes of chord progression
- {results.get('bass_presence', 'Moderate bass')} playing style
- Tempo: {results.get('bpm', 120):.0f} BPM"""
    
    summary += f"""

PASTE THIS BASS ANALYSIS INTO CLAUDE FOR DETAILED MIDI BASS PROGRAMMING!
"""
    
    return summary

# Create simple GUI
root = tk.Tk()
root.title("Bass Line Analyzer (Simple & Robust)")
root.geometry("450x150")

# Title
title_label = tk.Label(root, text="Bass Line Analyzer", font=("Arial", 16, "bold"))
title_label.pack(pady=15)

# Info
info_label = tk.Label(root, text="Detects bass notes and playing characteristics", 
                     font=("Arial", 10, "italic"), fg="darkblue")
info_label.pack(pady=5)

# Browse button
browse_btn = tk.Button(root, text="Select Audio File for Bass Analysis", 
                      command=browse_and_analyze_bass, 
                      font=("Arial", 12), bg="#4682B4", fg="white",
                      padx=30, pady=10)
browse_btn.pack(pady=10)

# Status label
status_label = tk.Label(root, text="Ready - Click to select a file", 
                       font=("Arial", 10, "italic"))
status_label.pack(pady=10)

# Run the GUI
if __name__ == "__main__":
    root.mainloop()