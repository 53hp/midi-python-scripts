# 🛠️ MIDI Tools

General-purpose MIDI utilities — these aren't generators but tools that process and transform MIDI data. Useful at any point in your workflow.

---

## Scripts

| File | Description |
|------|-------------|
| `MIDI_Arpeggiator.py` | Takes an existing MIDI file as input and converts its notes into arpeggiated patterns. Notes are broken out into root → octave → fifth → octave sequences. Works across all tracks. |
| `MIDI_Arpeggio_Processor.py` | A more advanced arpeggio processor — applies humanisation and velocity variation to arpeggios for a more natural feel. |
| `MIDI_Combine_Drums.py` | Merges drum parts from multiple MIDI files into a single combined drum track. Useful when you have separate kick, snare, and hi-hat files you want to consolidate. |
| `MIDI_Dynamic_StyleSequencer.py` | A multi-style MIDI sequencer that generates patterns with dynamic variation — transitions between verse, chorus, and bridge-style sections automatically. |
| `MIDI_NoteQuantizer_GUI.py` | **Has a GUI window.** Opens a file picker, lets you choose a folder of MIDI files and pick 3 notes that define your scale, then quantises all notes to the nearest scale note across all octaves. Drums (channel 10) are left untouched. Saves processed files to a separate output folder. |
| `MIDI_Bass_Loop_Cropper.py` | Runs over a folder of MIDI files: strips all CC / aftertouch / SysEx (keeps notes, velocity, pitch bend), finds the bass part, crops the song to the downbeat where the bass comes in, and trims the end to a whole number of bass phrases so it loops cleanly (no stuck notes, End Of Track on the bar line, loopStart/loopEnd markers). Writes to `<folder>_bassloop`. Run: `python3 MIDI_Bass_Loop_Cropper.py "/path/to/folder"` (`--bass-channel 2` to pick the bass part yourself, `--mode pattern --repeats 2` for just the groove, `--help` for more). Loop lengths are always a multiple of 4 bars (`--bar-group`). |
| `CSV_to_MIDI_Chords.py` | Reads a CSV file containing note and timing data and converts it into a MIDI file with chord voicings. |
| `CSV_to_MIDI_Clustered.py` | Similar to above, but uses clustering algorithms (scikit-learn) to group notes intelligently before converting — useful for analysing and replaying dense datasets. |

---

## How to Run

**Scripts without a GUI** — run directly:
```bash
python MIDI_Arpeggiator.py
```
You may need to edit the input/output file paths inside the script before running. Look for variables named `input_file` or `input_midi` near the top.

**Scripts with a GUI** (`MIDI_NoteQuantizer_GUI.py`):
```bash
python MIDI_NoteQuantizer_GUI.py
```
A window will open — follow the on-screen instructions.

---

## Dependencies

```
pip install midiutil mido scikit-learn
```

---

## Tips

- The **Note Quantizer** is great for correcting notes that drifted outside your intended scale — especially handy after recording live MIDI from a Eurorack setup.
- The **Arpeggiator** works best on slow chord-based MIDI files (try feeding it output from the `Ambient_Slow` scripts).
- **CSV to MIDI** tools are useful if you're generating note data in a spreadsheet or from another program and want to hear it.
