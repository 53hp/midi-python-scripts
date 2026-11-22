#!/usr/bin/env python3
"""Entry point.

On the pedal this is launched by systemd with no arguments.  For development:

    python3 run.py --simulate --songs ./demo-songs --echo-midi
"""

from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from midipedal.app import App               # noqa: E402
from midipedal.config import Config, DEFAULT_PATH   # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="MIDI file player pedal")
    ap.add_argument("--config", default=DEFAULT_PATH, help="path to config.json")
    ap.add_argument("--songs", help="override songs directory")
    ap.add_argument("--simulate", action="store_true",
                    help="no hardware: fake MIDI ports and a terminal display")
    ap.add_argument("--terminal", action="store_true",
                    help="draw the OLED in the terminal but use real MIDI ports")
    ap.add_argument("--echo-midi", action="store_true",
                    help="print every byte sent (simulated ports only)")
    ap.add_argument("--no-web", action="store_true", help="disable the web UI")
    ap.add_argument("--web-port", type=int, help="override the web UI port")
    args = ap.parse_args(argv)

    cfg = Config(args.config)
    if args.songs:
        cfg["songs_dir"] = os.path.abspath(args.songs)
    if args.no_web:
        cfg["web_enabled"] = False
    if args.web_port:
        cfg["web_port"] = args.web_port

    app = App(cfg, simulate=args.simulate, terminal_display=args.terminal,
              echo_midi=args.echo_midi)
    print("midipedal %s -- %d song(s) in %s"
          % (__import__("midipedal").__version__, len(app.library.songs),
             cfg["songs_dir"]))
    try:
        app.run()
    except KeyboardInterrupt:
        app.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
