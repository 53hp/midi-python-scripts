# 🔍 Analysis

Tools for analysing audio files (MP3, WAV) — extracting BPM, bass frequencies, and overall song structure. Useful for understanding what makes a track tick before you try to recreate it in MIDI.

---

## Scripts

| File | Description |
|------|-------------|
| `MP3_Bass_Analyzer.py` | **Has a GUI window.** Opens a file picker — select any MP3 or WAV file and it analyses the bass content: dominant bass notes, frequency range, and rhythmic pattern. Saves a text report alongside the audio file. |
| `MP3_Song_Analyzer_Complete.py` | Full song analysis — extracts BPM, key, loudness, spectral features, and more from an MP3. Produces a comprehensive text report. |
| `Song_Audio_Analyzer.py` | Simplified audio analyser — focused on overall song characteristics, good starting point for understanding a track's structure. |

---

## How to Run

**GUI version:**
```bash
python MP3_Bass_Analyzer.py
```
A window opens — click Browse to select your audio file.

**Command-line versions:** edit the file path variable at the top of the script, then:
```bash
python MP3_Song_Analyzer_Complete.py
```

---

## Dependencies

```bash
pip install essentia numpy
```

> ⚠️ **Essentia** can be tricky to install. On Mac and Linux it works best. On Windows, check the [official installation guide](https://essentia.upf.edu/installing.html). An alternative is to use the `librosa` library (not included here but very popular) if essentia gives you trouble.

---

## Tips

- Run `MP3_Bass_Analyzer.py` on a song, then use the detected bass notes to seed one of the Genre Generators with matching keys — great for making MIDI that fits a reference track.
- BPM detection works best on music with a clear beat. Ambient or classical music may give inconsistent results.
