# 🌫️ Ambient / Slow

Ambient and slow-tempo reinterpretations of songs — stripped of driving rhythm and rebuilt as drones, pads, and slow atmospheric textures. Great for generative Eurorack patches or background ambience.

All scripts output a `.mid` file. BPMs typically range from **28–60 BPM**.

---

## Scripts

| File | Description |
|------|-------------|
| `BigCountry_InABigCountry_Ambient.py` | Ambient drift built from the chord movement of Big Country's *In a Big Country* — wide, anthemic pads at a glacial pace |
| `BrokenSocialScene_AllToAll_Ambient.py` | Lush ambient version of Broken Social Scene's *All to All* — layered harmonics and slow chord swells |
| `BrokenSocialScene_AllToAll_Ambient_v2.py` | Evolved version with altered voicings and extended sustain |
| `BronskiBeat_PerfectBeat_Ambient.py` | Takes the propulsive energy of Bronski Beat's *The Perfect Beat* and turns it into a slow, shimmering ambient piece |
| `DFA_AmbientDrone.py` | Original ambient drone in the DFA Records style — meditative, 32 BPM, four-track layered pads and bass drone. Runs for ~5 minutes |
| `Doves_Pounding_Ambient.py` | Ambient reinterpretation of Doves' *Pounding* — slow oscillating pads, minimal percussion drone |
| `EarthWindFire_BoogieWonderland_Ambient.py` | Reimagines *Boogie Wonderland* as a slow chord meditation — recognisable harmonic structure in a completely new atmosphere |
| `HotChip_ReadyForFloor_Ambient.py` | Ambient version of Hot Chip's *Ready for the Floor* — arpeggio figures stretched into long pad swells |
| `HotChip_ReadyForFloor_Ambient_v2.py` | Version 2 — revoiced chords and altered melody fragments |
| `Nineties_Techno_Ambient.py` | Strips the drive from classic 90s techno and reconstructs it as a slow, hypnotic ambient loop |
| `Radiohead_AllINeed_Ambient.py` | Ambient treatment of Radiohead's *All I Need* — the song's harmonic tension rendered as long, evolving drones |
| `TasteOfHoney_BoogieOogie_Ambient.py` | Slows *Boogie Oogie Oogie* down to an ambient crawl — disco chords transformed into floating sustained pads |
| `TheField_ILoveMusic_Ambient.py` | Inspired by The Field's hypnotic looping aesthetic applied to *I Love Music* — slow, meditative, repeating |
| `U2_WithOrWithoutYou_Ambient.py` | Ambient version of U2's *With or Without You* — the iconic rising chord loop stretched into a long-form drone piece |

---

## How to Run

```bash
python DFA_AmbientDrone.py
```

A `.mid` file will be created in the same directory. Import it into your DAW or Eurorack MIDI sequencer.

---

## Tips

- These work beautifully with long-attack synth patches, reverb, and delay.
- Try running the MIDI into a **Mutable Instruments Rings** or **Plaits** with a slow envelope for classic Eurorack ambient tones.
- The `DFA_AmbientDrone.py` script has adjustable `bpm`, `length_minutes`, and `root_note` parameters at the top — tweak them before running.
