# 🔊 Audio & Wavetable

Tools for creating wavetables for synthesisers, and for converting audio/video/image files between formats. Several of these are directly useful for loading custom waveforms into Eurorack wavetable oscillators.

---

## Scripts

| File | Description |
|------|-------------|
| `Wavetable_Creator.py` | Reads a folder of WAV files and combines them into a single wavetable — useful for loading into wavetable oscillators like Plaits, Tides, or any oscillator that accepts `.wav` wavetables. Supports up to 64 source waves. |
| `Wavetable_Flexible_Builder.py` | More flexible wavetable builder — allows custom ordering, normalisation settings, and output sample counts. Good for fine-tuning your wavetable before loading into hardware. |
| `Wavetable_Keyframe_Interp.py` | Creates smooth wavetable transitions between "keyframe" WAV files using interpolation — the wavetable morphs smoothly from one waveform to another, which sounds great when scanned with a modulation source. |
| `WAV_Convert_Mono.py` | Converts stereo WAV files to mono. Many Eurorack wavetable oscillators only accept mono WAV files — run your files through this first if needed. |
| `Image_Convert_300DPI.py` | Converts images to 300 DPI (high resolution) — useful for preparing waveform images or diagrams for printing or documentation. |
| `Video_Convert_HAP.py` | Converts video files to HAP format — a GPU-friendly codec often used in live visual performance software (Resolume, VDMX, etc.). |

---

## How to Run

```bash
python Wavetable_Creator.py
```

Edit the `folder_path` variable at the top to point at your WAV files folder, then run. Output is a combined wavetable `.wav` file.

---

## Dependencies

```bash
pip install numpy soundfile Pillow moviepy
```

---

## Tips

- **For Eurorack wavetable oscillators:** most hardware expects **single-cycle WAV files at 2048 or 4096 samples, 16-bit or 32-bit float, mono**. Use `WAV_Convert_Mono.py` first if your source files are stereo.
- `Wavetable_Keyframe_Interp.py` is the most musically interesting — create 4–8 keyframe waveforms and let the script fill in 60 intermediate frames for a smooth morph. Load the result into an oscillator and modulate the wavetable position with an LFO or envelope.
- **HAP video**: if you do visuals alongside your Eurorack set, HAP codec allows real-time video playback without GPU strain — the converter here simplifies the ffmpeg commands needed.
