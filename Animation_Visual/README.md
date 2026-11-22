# 🎬 Animation & Visualisation

Scripts for creating animations and interactive maps. These draw on the author's geology/mining background — several scripts visualise geological concepts, aggregate processes, and mining data.

---

## Scripts

| File | Description |
|------|-------------|
| `Manim_CoastalGroin.py` | Animated visualisation of how a coastal groyne works — shows sediment transport, longshore drift, and how the groyne traps sand. Built with Manim. |
| `Manim_FrothFlotation.py` | Animation of the froth flotation process used in mining to separate valuable minerals from ore. Shows bubbles attaching to mineral particles and rising to the surface. |
| `Manim_SandComparison.py` | Visual comparison of different aggregate/sand particle shapes and sizes — useful for explaining gradation and angularity concepts. |
| `Manim_SolarSystem.py` | Animated solar system model — a fun Manim demo showing planetary orbits to scale. |
| `Map_MiningLocations.py` | Generates an interactive HTML map of mining locations using Folium. Opens in a web browser — pan and zoom to explore. |
| `Map_MiningResources.py` | Similar to above but focused on resource types — colour-coded markers showing different mineral and aggregate resource locations. |

---

## How to Run

**Manim animations** — these render a video file:
```bash
python -m manim Manim_CoastalGroin.py -pql
```
- `-p` = play after rendering
- `-q l` = low quality (fast), use `-q h` for high quality
- A `.mp4` file is saved to a `media/` subfolder

**Map scripts** — these generate an HTML file:
```bash
python Map_MiningLocations.py
```
Open the resulting `.html` file in any web browser.

---

## Dependencies

```bash
pip install manim folium geopy
```

> ⚠️ **Manim** has additional system dependencies (LaTeX, ffmpeg). See the [Manim installation guide](https://docs.manim.community/en/stable/installation.html) — it's worth the effort for the output quality.

---

## Tips

- The Manim geology animations are great for presentations or educational content — Manim produces broadcast-quality video output.
- The Folium maps output self-contained HTML files — no server needed, just open in a browser. They can also be embedded in websites.
- If you're new to Manim, `Manim_SolarSystem.py` is a good first script to run as it's a self-contained demo with no external data.
