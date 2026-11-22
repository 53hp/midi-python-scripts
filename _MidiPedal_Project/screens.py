#!/usr/bin/env python3
"""Drive the UI headlessly and print what the OLED would show.

    python3 tools/screens.py demo-songs
"""

import json
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from midipedal import inputs                      # noqa: E402
from midipedal.app import App                     # noqa: E402
from midipedal.config import Config               # noqa: E402


SHOTS = []


def shot(app, label):
    app.ui.render(app.canvas)
    app.device.display(app.canvas.image)
    SHOTS.append((label, app.canvas.image.copy()))
    print("\n  %s" % label)
    print("\n".join("  " + line for line in app.device.render().split("\n")))


def main():
    songs = sys.argv[1] if len(sys.argv) > 1 else "demo-songs"
    cfg_path = os.path.join(tempfile.mkdtemp(), "config.json")
    with open(cfg_path, "w") as fh:
        json.dump({"songs_dir": os.path.abspath(songs), "web_enabled": False}, fh)

    index = os.path.join(os.path.abspath(songs), ".midipedal-index.json")
    if "--fresh" in sys.argv and os.path.exists(index):
        os.remove(index)                # start from defaults for clean captures

    app = App(Config(cfg_path), simulate=True)
    ui = app.ui

    shot(app, "1. NOW PLAYING (stopped)")

    app.player.play()
    time.sleep(1.2)
    shot(app, "2. NOW PLAYING (playing, 1.2 s in)")

    ui.handle(inputs.ENC1_PRESS, 0)
    shot(app, "3. ROOT MENU (press left knob)")

    ui.handle(inputs.ENC1_PRESS, 0)               # -> Library
    shot(app, "4. LIBRARY (setlist order, ▸ = loaded)")

    ui.handle(inputs.ENC1, 3)
    shot(app, "5. LIBRARY scrolled down 3")

    ui.handle(inputs.ENC1_PRESS, 0)               # load highlighted song
    time.sleep(0.4)
    shot(app, "6. NOW PLAYING after loading the highlighted song")

    ui.handle(inputs.ENC1_PRESS, 0)               # menu
    ui.handle(inputs.ENC1, 1)                     # -> Song settings
    ui.handle(inputs.ENC1_PRESS, 0)
    shot(app, "7. SONG SETTINGS")

    ui.handle(inputs.ENC2, 4)                     # change routing mode
    shot(app, "8. SONG SETTINGS after turning right knob (routing changed)")

    ui.handle(inputs.ENC1, 1)                     # cursor down to Transpose
    ui.handle(inputs.ENC2, -5)
    shot(app, "9. Transpose -5 semitones")

    ui.go("settings")
    shot(app, "10. SETTINGS")

    ui.go("info")
    shot(app, "11. SYSTEM INFO")

    ui.ask("Shut down?", lambda: None)
    shot(app, "12. CONFIRM dialog")

    app.player.stop()
    app.player.shutdown()
    app.controls.stop()

    print("\n  MIDI traffic captured on the simulated ports:")
    log = app.ports[0].log
    counts = {}
    for _t, name, data in log:
        counts[name] = counts.get(name, 0) + len(data)
    print("   ", ", ".join("OUT %s: %d bytes" % (k, v) for k, v in sorted(counts.items())))
    notes = [d for _t, n, d in log if len(d) == 3 and d[0] & 0xF0 == 0x90 and d[2]]
    print("    note-ons: %d   first few: %s"
          % (len(notes), " ".join(d.hex() for d in notes[:6])))

    out = os.environ.get("SCREENS_PNG")
    if out:
        print("\n  wrote %s" % contact_sheet(SHOTS, out))




def contact_sheet(shots, path, zoom=3, cols=2, pad=14):
    """Compose the captured frames into one PNG so the layout can be eyeballed."""
    from PIL import Image, ImageDraw
    w, h = 128 * zoom, 64 * zoom
    label_h = 20
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + pad * 2), rows * (h + label_h + pad * 2)),
                      (18, 20, 26))
    d = ImageDraw.Draw(sheet)
    for i, (label, img) in enumerate(shots):
        cx, cy = i % cols, i // cols
        x = cx * (w + pad * 2) + pad
        y = cy * (h + label_h + pad * 2) + pad
        d.text((x, y), label, fill=(150, 156, 180))
        panel = img.convert("L").resize((w, h), Image.NEAREST).convert("RGB")
        tinted = Image.new("RGB", (w, h), (0, 0, 0))
        px, tp = panel.load(), tinted.load()
        for yy in range(h):
            for xx in range(w):
                tp[xx, yy] = (90, 209, 160) if px[xx, yy][0] > 127 else (8, 12, 14)
        sheet.paste(tinted, (x, y + label_h))
        d.rectangle((x - 1, y + label_h - 1, x + w, y + label_h + h), outline=(60, 66, 88))
    sheet.save(path)
    return path

if __name__ == "__main__":
    main()
