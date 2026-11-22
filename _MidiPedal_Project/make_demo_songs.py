#!/usr/bin/env python3
"""Generate a handful of playable .mid files for testing the pedal."""

import os
import struct
import sys


def varlen(n):
    if n < 0:
        raise ValueError("negative delta time: %d" % n)
    out = bytearray([n & 0x7F])
    n >>= 7
    while n:
        out.insert(0, (n & 0x7F) | 0x80)
        n >>= 7
    return bytes(out)


def mtrk(events):
    body = bytearray()
    for delta, payload in events:
        body += varlen(delta) + payload
    body += varlen(0) + b"\xff\x2f\x00"
    return b"MTrk" + struct.pack(">I", len(body)) + bytes(body)


def name_ev(text):
    raw = text.encode("latin-1")[:127]
    return (0, b"\xff\x03" + bytes([len(raw)]) + raw)


def write(path, tracks, ppq=480):
    header = b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), ppq)
    with open(path, "wb") as fh:
        fh.write(header + b"".join(mtrk(t) for t in tracks))


def conductor(bpm, bars=8, ppq=480):
    us = int(60_000_000 / bpm)
    return [name_ev("Conductor"),
            (0, b"\xff\x51\x03" + us.to_bytes(3, "big")),
            (0, b"\xff\x58\x04\x04\x02\x18\x08"),
            (ppq * 4 * bars, b"\xff\x01\x03end")]


def melody(channel, notes, ppq=480, program=0, vel=96, gate=0.9):
    """notes: list of (midi_note, beats).  Rests use note=None."""
    ev = [name_ev("Ch%d" % (channel + 1)), (0, bytes([0xC0 | channel, program]))]
    pending = 0
    for note, beats in notes:
        length = int(ppq * beats)
        if note is None:
            pending += length
            continue
        on = int(length * gate)
        ev.append((pending, bytes([0x90 | channel, note, vel])))
        ev.append((on, bytes([0x80 | channel, note, 0])))
        pending = length - on
    return ev


def drums(pattern, bars, ppq=480):
    """pattern: dict of drum-note -> list of 16th positions within a bar.

    Hits on different drums land on the same tick constantly, so build an
    absolute (tick, payload) list first and only then difference it -- doing it
    inline produces negative deltas the moment two drums coincide.
    """
    step = ppq // 4
    absolute = []
    for bar in range(bars):
        for note, positions in pattern.items():
            for p in positions:
                on = bar * 16 * step + p * step
                absolute.append((on, 1, bytes([0x99, note, 100])))
                absolute.append((on + step // 2, 0, bytes([0x89, note, 0])))
    absolute.sort(key=lambda x: (x[0], x[1]))     # note-offs before note-ons
    ev = [name_ev("Drums")]
    last = 0
    for tick, _prio, payload in absolute:
        ev.append((tick - last, payload))
        last = tick
    return ev


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    ppq = 480
    Q, H, E = 1.0, 2.0, 0.5

    # 1 -- simple two-part piece, bass on ch 1, lead on ch 2, drums on ch 10
    bass = melody(0, [(36, Q), (36, Q), (43, Q), (41, Q)] * 8, program=33, vel=100)
    lead = melody(1, [(72, E), (74, E), (76, Q), (79, H),
                      (77, E), (76, E), (74, Q), (72, H)] * 4, program=80)
    kit = drums({36: [0, 8], 38: [4, 12], 42: [0, 2, 4, 6, 8, 10, 12, 14]}, 8)
    write(os.path.join(outdir, "Neon Corridor.mid"),
          [conductor(112, 8), bass, lead, kit], ppq)

    # 2 -- wide channel spread, exercises the split router
    tracks = [conductor(128, 8)]
    for ch in range(12):
        root = 40 + ch * 3
        tracks.append(melody(ch, [(root, H), (root + 7, H)] * 8,
                             program=ch * 8, vel=80))
    write(os.path.join(outdir, "Twelve Channels.mid"), tracks, ppq)

    # 3 -- tempo ramp, checks the tempo map
    us = lambda b: int(60_000_000 / b)
    ramp = [name_ev("Ramp"), (0, b"\xff\x51\x03" + us(80).to_bytes(3, "big"))]
    for i, bpm in enumerate((100, 120, 140, 160)):
        ramp.append((ppq * 4, b"\xff\x51\x03" + us(bpm).to_bytes(3, "big")))
    write(os.path.join(outdir, "Accelerando.mid"),
          [ramp, melody(0, [(60 + (i % 12), Q) for i in range(20)], program=4)], ppq)

    # 4 -- short one-bar loop
    write(os.path.join(outdir, "One Bar Loop.mid"),
          [conductor(140, 1),
           drums({36: [0, 6, 10], 38: [4, 12], 46: [14]}, 1),
           melody(0, [(45, Q), (None, Q), (45, E), (52, E), (None, Q)], program=38)],
          ppq)

    # 5 -- long-ish arpeggio for scrub/seek testing
    arp = []
    for i in range(256):
        arp.append((60 + [0, 4, 7, 12, 7, 4][i % 6], 0.25))
    write(os.path.join(outdir, "Arpeggio Study.mid"),
          [conductor(96, 16), melody(0, arp, program=11)], ppq)

    print("wrote 5 demo songs to %s" % outdir)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "demo-songs")
