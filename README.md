# 🎛️ Python MIDI & Audio Scripts

A collection of Python scripts for generating and manipulating **MIDI files** — designed with Eurorack synthesisers, DAWs, and music production in mind. Scripts span ambient drones, house music, disco, post-punk, new wave, UK garage, and more.

These scripts were built for personal use but are shared here for anyone who wants to experiment with algorithmic MIDI generation — **no prior coding experience required to run them**.

---

## 🎵 What Do These Scripts Do?

Each script generates a `.mid` file (a MIDI file) that you can:

- Import into a **DAW** (Ableton Live, Logic Pro, FL Studio, Reaper, etc.)
- Feed into a **Eurorack MIDI-to-CV module** to drive synthesisers
- Use as a starting point for your own music

Most scripts produce multi-track MIDI with separate channels for drums, bass, chords, and melody — ready to route to different instruments.

---

## 🗂️ Repository Structure

| Folder | What's inside |
|--------|--------------|
| [`Ambient_Slow/`](Ambient_Slow/) | Slow, ambient/drone versions of songs — long pads, minimal rhythm |
| [`Analysis/`](Analysis/) | Tools for analysing MP3s: BPM, bass lines, frequency content |
| [`Animation_Visual/`](Animation_Visual/) | Manim animations and interactive maps (geology & mining themed) |
| [`Audio_Wavetable/`](Audio_Wavetable/) | Wavetable creators and audio conversion tools (WAV, HAP video, images) |
| [`Downloaders/`](Downloaders/) | YouTube, Instagram, and website download/scrape utilities |
| [`Genre_Generators/`](Genre_Generators/) | MIDI generators for specific genres: house, disco, punk, new wave, UK garage |
| [`MIDI_Tools/`](MIDI_Tools/) | Standalone MIDI utilities: arpeggiator, quantizer, drum combiner, sequencer |
| [`Other_Utils/`](Other_Utils/) | Miscellaneous utilities: Markdown→DOCX converter, PDF splitter, script organiser |
| [`Song_Generators/`](Song_Generators/) | Song-specific MIDI generators inspired by artists like New Order, Radiohead, The Cure, Hot Chip |

---

## 🚀 Getting Started (New to Python?)

### Step 1 — Install Python
Download and install Python 3.10 or newer from [python.org](https://www.python.org/downloads/).
During installation, **check the box that says "Add Python to PATH"**.

### Step 2 — Download this repository
Click the green **"Code"** button at the top of this page, then choose **"Download ZIP"**. Unzip it somewhere on your computer.

Or, if you have Git installed:
```bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPO-NAME.git
cd YOUR-REPO-NAME
```

### Step 3 — Install the required libraries
Open a terminal (Command Prompt on Windows, Terminal on Mac), navigate to the folder, and run:
```bash
pip install -r requirements.txt
```
> ⚠️ **Note:** Not every script uses every library. If a script fails saying a library is missing, just install that one: `pip install library-name`

### Step 4 — Run a script
Navigate to any subfolder and run a script with Python:
```bash
python House_BasicPattern.py
```
A `.mid` file will appear in the same folder (or a subfolder named `output`).

---

## 📦 Dependencies at a Glance

The most commonly used libraries are:

- **midiutil** — creates MIDI files
- **mido** — reads/edits existing MIDI files
- **numpy** — number crunching
- **tkinter** — GUI windows (built into Python, no install needed)

See [`requirements.txt`](requirements.txt) for the full list.

---

## 🎛️ Eurorack Tips

These scripts were built with Eurorack in mind. A few tips:

- Most multi-track scripts assign **channels 1–4** to separate MIDI outputs — route each to a different MIDI-to-CV module or polyphonic voice.
- **Channel 10** (MIDI drum channel) is used for drum/percussion tracks.
- CC (Control Change) automation is included in several scripts — useful for modulating filters, VCAs, or effect parameters in real time.
- Tempo (BPM) is usually set as a variable at the top of each script — easy to change before running.

---

## 🗒️ Notes

- Scripts ending in `_v2`, `_v3`, etc. are evolved versions with different arrangements, progressions, or textures.
- Scripts labelled `_DFA` are influenced by the **DFA Records** aesthetic (James Murphy / LCD Soundsystem label) — driving rhythm, deep bass, long builds.
- Several scripts include a **Tkinter GUI** — these open a window instead of running silently.

---

## 📄 License

These scripts are shared freely for personal and educational use. If you build something cool with them, credit is appreciated but not required.

---

*Made with Python 🐍, midiutil 🎹, and a lot of late nights with a Eurorack modular.*
