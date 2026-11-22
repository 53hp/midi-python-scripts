import tkinter as tk
from tkinter import filedialog, messagebox
import essentia
import essentia.standard as es
import numpy as np

def check_essentia_functions():
    """Check which Essentia functions are available"""
    available_functions = []
    test_functions = [
        'MonoLoader', 'RhythmExtractor2013', 'Spectrum', 'SpectralCentroid', 
        'RMS', 'OnsetDetector', 'KeyExtractor', 'ChordsDetector',
        'LowPass', 'BandPass', 'SpectralRollOff'
    ]
    
    for func_name in test_functions:
        try:
            func = getattr(es, func_name)
            available_functions.append(func_name)
        except AttributeError:
            pass
    
    return available_functions

def browse_and_analyze():
    """Browse for file and run analysis"""
    
    # File selection dialog
    file_path = filedialog.askopenfilename(
        title="Select Audio File for MIDI Analysis",
        filetypes=[("Audio files", "*.mp3 *.wav"), ("All files", "*.*")]
    )
    
    if not file_path:
        return
    
    try:
        # Show analyzing message
        status_label.config(text="Analyzing... Please wait...")
        root.update()
        
        # Check available functions first
        available = check_essentia_functions()
        
        # Run minimal analysis
        results = analyze_basic(file_path, available)
        summary = create_basic_summary(results)
        
        # Save results automatically
        output_file = file_path.replace('.mp3', '_analysis.txt').replace('.wav', '_analysis.txt')
        with open(output_file, 'w') as f:
            f.write(summary)
        
        # Show completion message
        messagebox.showinfo("Analysis Complete!", 
                           f"Analysis saved to:\n{output_file}\n\nYou can now paste this into Claude to generate MIDI!")
        status_label.config(text="Ready - Click to select another file")
        
    except Exception as e:
        messagebox.showerror("Error", f"Analysis failed:\n{str(e)}")
        status_label.config(text="Ready - Click to select a file")

def analyze_basic(filename, available_functions):
    """Enhanced analysis using available functions"""
    
    # Load audio
    loader = es.MonoLoader(filename=filename)
    audio = loader()
    sample_rate = 44100
    duration = len(audio) / sample_rate
    
    results = {
        'duration': duration,
        'available_functions': available_functions,
        'bpm': 'Unknown',
        'energy': 'Unknown',
        'key': 'Unknown',
        'bass_energy': 'Unknown',
        'analysis_type': 'enhanced'
    }
    
    # Rhythm analysis
    if 'RhythmExtractor2013' in available_functions:
        try:
            rhythm_extractor = es.RhythmExtractor2013()
            bpm, beats, beats_confidence, _, _ = rhythm_extractor(audio)
            results['bpm'] = float(bpm)
            results['beat_count'] = len(beats)
            results['beat_confidence'] = float(beats_confidence)
            results['beats'] = beats[:20]  # First 20 beats for timing
        except Exception as e:
            results['bpm'] = f'Error: {str(e)}'
    
    # Key detection
    if 'KeyExtractor' in available_functions:
        try:
            key_extractor = es.KeyExtractor()
            key, scale, strength = key_extractor(audio)
            results['key'] = f"{key} {scale}"
            results['key_confidence'] = float(strength)
        except Exception as e:
            results['key'] = f'Error: {str(e)}'
    
    # Energy analysis
    if 'RMS' in available_functions:
        try:
            energy = es.RMS()(audio)
            results['energy'] = f"{float(energy):.3f}"
            
            # Analyze energy over time for dynamics
            frame_energies = []
            for frame in es.FrameGenerator(audio, frameSize=2048, hopSize=1024):
                if len(frame) == 2048:
                    frame_energy = es.RMS()(frame)
                    frame_energies.append(float(frame_energy))
                if len(frame_energies) > 200:  # Limit processing
                    break
            
            if frame_energies:
                results['avg_energy'] = np.mean(frame_energies)
                results['energy_variation'] = np.std(frame_energies)
                results['max_energy'] = np.max(frame_energies)
                
        except Exception as e:
            results['energy'] = f'Error: {str(e)}'
    
    # Bass analysis using BandPass
    if 'BandPass' in available_functions and 'RMS' in available_functions:
        try:
            # Filter for bass frequencies (20-200 Hz)
            bass_filter = es.BandPass(cutoffFrequency=20, bandwidth=180, sampleRate=sample_rate)
            bass_audio = bass_filter(audio)
            bass_energy = es.RMS()(bass_audio)
            results['bass_energy'] = float(bass_energy)
            
            # Classify bass presence
            if bass_energy > 0.05:
                results['bass_presence'] = "Strong bass line"
            elif bass_energy > 0.02:
                results['bass_presence'] = "Moderate bass"
            else:
                results['bass_presence'] = "Light bass"
                
        except Exception as e:
            results['bass_energy'] = f'Error: {str(e)}'
    
    # High frequency analysis for melody/brightness
    if 'LowPass' in available_functions and 'RMS' in available_functions:
        try:
            # Get high frequencies by subtracting low-pass from original
            lowpass_filter = es.LowPass(cutoffFrequency=2000, sampleRate=sample_rate)
            low_audio = lowpass_filter(audio)
            low_energy = es.RMS()(low_audio)
            
            total_energy = es.RMS()(audio)
            high_energy_ratio = (float(total_energy) - float(low_energy)) / float(total_energy) if total_energy > 0 else 0
            
            results['high_freq_ratio'] = high_energy_ratio
            
            if high_energy_ratio > 0.3:
                results['brightness'] = "Bright (lots of high frequencies)"
            elif high_energy_ratio > 0.15:
                results['brightness'] = "Moderate brightness"
            else:
                results['brightness'] = "Dark/Warm (mostly low frequencies)"
                
        except Exception as e:
            results['brightness'] = f'Error: {str(e)}'
    
    return results

def create_basic_summary(results):
    """Create enhanced summary"""
    
    # Determine genre/style from BPM
    bpm = results.get('bpm', 0)
    if isinstance(bpm, (int, float)):
        if bpm > 140:
            genre_style = "Electronic/Dance"
            drum_style = "Four-on-the-floor with hi-hats"
        elif bpm > 120:
            genre_style = "Pop/Rock"
            drum_style = "Standard rock beat"
        elif bpm > 90:
            genre_style = "Mid-tempo/Ballad"
            drum_style = "Moderate groove"
        else:
            genre_style = "Slow/Jazz"
            drum_style = "Laid-back rhythm"
    else:
        genre_style = "Unknown"
        drum_style = "Standard pattern"
    
    # Get energy characteristics
    energy_level = results.get('avg_energy', 0)
    if isinstance(energy_level, (int, float)):
        if energy_level > 0.1:
            energy_desc = "High energy"
            chord_style = "Driving chord progression"
        elif energy_level > 0.05:
            energy_desc = "Moderate energy"
            chord_style = "Steady chord changes"
        else:
            energy_desc = "Low energy"
            chord_style = "Sustained chord pads"
    else:
        energy_desc = "Unknown energy"
        chord_style = "Standard progression"
    
    summary = f"""ENHANCED MIDI ANALYSIS RESULTS
==============================

FILE INFO:
- Duration: {results['duration']:.1f} seconds ({results['duration']/60:.1f} minutes)
- Estimated Genre: {genre_style}
- Energy Level: {energy_desc}

MUSICAL ANALYSIS:
- Tempo: {results['bpm']:.1f} BPM
- Key: {results.get('key', 'Unknown')}
- Bass Presence: {results.get('bass_presence', 'Unknown')}
- Brightness: {results.get('brightness', 'Unknown')}
- Energy Range: {results.get('energy_variation', 0):.3f} (dynamics)

DETAILED MIDI TRACK PLAN:

TRACK 1 - CHORDS:
- Key: {results.get('key', 'C Major')}
- Style: {chord_style}
- Tempo: {results['bpm']:.0f} BPM
- Pattern: {"Sustained pads" if energy_level < 0.05 else "Rhythmic chords" if energy_level > 0.1 else "Standard progression"}
- Suggestion: {"Use 7th and 9th chords for richness" if genre_style == "Jazz" else "Power chords and triads" if "Rock" in genre_style else "Standard major/minor triads"}

TRACK 2 - BASS:
- Presence Level: {results.get('bass_presence', 'Moderate')}
- Playing Style: {"Walking bass" if bpm < 100 else "Staccato bass hits" if bpm > 130 else "Steady quarter notes"}
- MIDI Range: 28-48 (E1 to C3)
- Pattern: {"Syncopated with chord changes" if bpm > 120 else "Root notes on strong beats"}

TRACK 3 - MELODY/LEAD:
- Character: {results.get('brightness', 'Moderate')}
- MIDI Range: 60-84 (C4 to C6)
- Style: {"Bright synth lead" if "Electronic" in genre_style else "Guitar melody" if "Rock" in genre_style else "Piano melody"}
- Activity: {"Busy melodic lines" if energy_level > 0.08 else "Sparse, sustained notes" if energy_level < 0.04 else "Moderate melodic activity"}

TRACK 4 - DRUMS:
- Style: {drum_style}
- Tempo: {results['bpm']:.0f} BPM
- Kick Pattern: {"Every beat" if bpm > 130 else "Beats 1 and 3" if bpm > 100 else "Sparse kick"}
- Snare: {"Beats 2 and 4" if bpm > 90 else "Beat 3 mainly"}
- Hi-hats: {"16th note patterns" if bpm > 120 else "8th note steady" if bpm > 90 else "Quarter note accents"}

ADVANCED CLAUDE INSTRUCTIONS:
Create a {results['duration']:.0f}-second, 4-track MIDI file in {results.get('key', 'C Major')} at {results['bpm']:.0f} BPM.

Style: {genre_style} with {energy_desc.lower()}
Structure: {"Build energy over time" if results.get('energy_variation', 0) > 0.02 else "Maintain consistent energy"}

Track 1 (Chords): {chord_style.lower()} in {results.get('key', 'C Major')}
Track 2 (Bass): {results.get('bass_presence', 'moderate bass').lower()} with {"active" if isinstance(results.get('bass_energy', 0), (int, float)) and results.get('bass_energy', 0) > 0.03 else "steady"} pattern
Track 3 (Melody): {"bright and active" if results.get('brightness') and "Bright" in str(results.get('brightness')) else "warm and moderate"} melodic content
Track 4 (Drums): {drum_style.lower()} maintaining {results['bpm']:.0f} BPM groove

PASTE THIS ENHANCED ANALYSIS INTO CLAUDE FOR DETAILED MIDI GENERATION!
"""
    
    return summary

# Create simple GUI
root = tk.Tk()
root.title("Music to MIDI Analyzer (Basic)")
root.geometry("400x150")

# Title
title_label = tk.Label(root, text="Music to MIDI Analyzer", font=("Arial", 16, "bold"))
title_label.pack(pady=20)

# Browse button
browse_btn = tk.Button(root, text="Select Audio File to Analyze", 
                      command=browse_and_analyze, 
                      font=("Arial", 12), bg="#4CAF50", fg="white",
                      padx=30, pady=10)
browse_btn.pack(pady=10)

# Status label
status_label = tk.Label(root, text="Ready - Click to select a file", 
                       font=("Arial", 10, "italic"))
status_label.pack(pady=10)

# Run the GUI
if __name__ == "__main__":
    root.mainloop()