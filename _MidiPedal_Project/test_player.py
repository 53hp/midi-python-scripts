"""Round-trip tests: synthesise a MIDI file, parse it, play it, check timing.

Run with:  python3 -m tests.test_player     (from software/)
"""

from __future__ import annotations

import os
import struct
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from midipedal import ports, router, smf                      # noqa: E402
from midipedal.player import Player, build_schedule           # noqa: E402

FAILURES = []


def check(label, condition, detail=""):
    mark = "ok  " if condition else "FAIL"
    if not condition:
        FAILURES.append(label)
    print("  %s %s%s" % (mark, label, ("  -- " + detail) if detail else ""))


# --------------------------------------------------------------------------
# Minimal SMF writer (test fixture only)
# --------------------------------------------------------------------------

def varlen(n):
    out = bytearray([n & 0x7F])
    n >>= 7
    while n:
        out.insert(0, (n & 0x7F) | 0x80)
        n >>= 7
    return bytes(out)


def track(events):
    body = bytearray()
    for delta, payload in events:
        body += varlen(delta) + payload
    body += varlen(0) + b"\xff\x2f\x00"
    return b"MTrk" + struct.pack(">I", len(body)) + bytes(body)


def write_test_file(path, ppq=480):
    tempo = 500000  # 120 bpm
    t0 = track([
        (0, b"\xff\x03" + bytes([5]) + b"Tempo"),
        (0, b"\xff\x51\x03" + tempo.to_bytes(3, "big")),
        (0, b"\xff\x58\x04\x04\x02\x18\x08"),
        (ppq * 4, b"\xff\x51\x03" + (250000).to_bytes(3, "big")),  # 240 bpm at bar 2
    ])
    # Channel 1: quarter notes C4 E4 G4 C5 ; Channel 10: kick on every beat
    ev1 = [(0, b"\xc0\x30")]
    for i, note in enumerate((60, 64, 67, 72)):
        ev1.append((0 if i == 0 else 0, bytes([0x90, note, 100])))
        ev1.append((ppq - 10, bytes([0x80, note, 0])))
        ev1.append((10, b""))  # placeholder removed below
    ev1 = [(d, p) for d, p in ev1 if p]
    t1 = track([(0, b"\xff\x03\x04Lead")] + ev1)

    ev2 = []
    for i in range(8):
        ev2.append((0 if i == 0 else ppq - 20, bytes([0x99, 36, 110])))
        ev2.append((20, bytes([0x89, 36, 0])))
    t2 = track([(0, b"\xff\x03\x05Drums")] + ev2)

    header = b"MThd" + struct.pack(">IHHH", 6, 1, 3, ppq)
    with open(path, "wb") as fh:
        fh.write(header + t0 + t1 + t2)


# --------------------------------------------------------------------------

def main():
    tmp = tempfile.mkdtemp(prefix="midipedal-test-")
    path = os.path.join(tmp, "Test Song.mid")
    write_test_file(path)

    print("\n[1] parsing")
    mf = smf.load(path)
    check("format 1", mf.format == 1, "got %d" % mf.format)
    check("3 tracks", mf.tracks == 3, "got %d" % mf.tracks)
    check("ppq 480", mf.division == 480)
    check("initial tempo 120bpm", abs(mf.initial_bpm - 120.0) < 0.01,
          "%.2f" % mf.initial_bpm)
    check("tempo map has 2 entries", len(mf.tempo_map) == 2, str(mf.tempo_map))
    check("track names read", mf.track_names.get(1) == "Lead", str(mf.track_names))
    check("channels 0 and 9 used", mf.used_channels == [0, 9], str(mf.used_channels))
    check("time signature 4/4", mf.time_signature == (4, 4))

    # Bar 1 = 4 beats at 120bpm = 2.0 s.  Then 240 bpm -> 0.25 s/beat.
    two_bars = mf.ticks_to_seconds(480 * 8)
    check("tempo change honoured", abs(two_bars - 3.0) < 0.001, "%.4f s" % two_bars)

    print("\n[2] routing")
    r = router.Routing(mode=router.MODE_SPLIT, split_channel=8)
    check("ch1 -> A", r.mask_for(0, 0) == router.MASK_A)
    check("ch10 -> B", r.mask_for(9, 0) == router.MASK_B)
    r2 = router.Routing(mode=router.MODE_MIRROR)
    check("mirror -> A+B", r2.mask_for(3, 0) == router.MASK_A | router.MASK_B)

    print("\n[3] schedule")
    sched = build_schedule(mf, r, transpose=0, send_clock=True)
    clocks = [i for i in sched.items if i.is_clock]
    notes = [i for i in sched.items if not i.is_clock]
    check("clock ticks generated", len(clocks) > 100, "%d" % len(clocks))
    check("clock spacing 24ppqn", clocks[1].tick - clocks[0].tick == 20,
          "%d ticks" % (clocks[1].tick - clocks[0].tick))
    lead = [i for i in notes if i.data[0] & 0x0F == 0]
    drums = [i for i in notes if i.data[0] & 0x0F == 9]
    check("lead routed to A", all(i.mask == router.MASK_A for i in lead))
    check("drums routed to B", all(i.mask == router.MASK_B for i in drums))
    check("sorted by time", all(sched.items[i].time <= sched.items[i + 1].time
                                for i in range(len(sched.items) - 1)))

    print("\n[4] transpose (drums exempt)")
    up = build_schedule(mf, r, transpose=5)
    lead_notes = sorted({i.data[1] for i in up.items
                         if not i.is_clock and i.data[0] & 0xF0 in (0x80, 0x90)
                         and i.data[0] & 0x0F == 0})
    drum_notes = sorted({i.data[1] for i in up.items
                         if not i.is_clock and i.data[0] & 0x0F == 9})
    check("lead +5 semitones", lead_notes == [65, 69, 72, 77], str(lead_notes))
    check("drums unchanged", drum_notes == [36], str(drum_notes))

    print("\n[5] live playback timing (simulated ports)")
    ps = ports.open_ports(["", ""], simulate=True)
    p = Player(ps, realtime=False)
    p.load(sched, "Test Song")
    done = {"flag": False}
    p.on_finish = lambda: done.__setitem__("flag", True)

    wall0 = time.perf_counter()
    p.play()
    deadline = wall0 + 12.0
    while not done["flag"] and time.perf_counter() < deadline:
        time.sleep(0.02)
    elapsed = time.perf_counter() - wall0
    p.shutdown()

    check("song finished", done["flag"], "%.2f s elapsed" % elapsed)
    # Bar 1 is 4 beats at 120 bpm (2.000 s); the tempo meta at tick 1920
    # doubles it, so the last drum note-off at tick 3380 lands at 2.760 s.
    check("duration == 2.760 s", abs(sched.duration - 2.7604) < 0.005,
          "%.3f s" % sched.duration)
    check("wall time tracks song time", abs(elapsed - sched.duration) < 0.15,
          "wall %.3f vs song %.3f" % (elapsed, sched.duration))

    # Compare each emitted note against its scheduled time.
    # Simulated ports share one interleaved trace, so filter to port A.
    log = ps[0].log
    emitted = [(t, d) for t, name, d in log
               if name == "A" and len(d) >= 2 and d[0] & 0xF0 == 0x90]
    expected = [i for i in sched.items if not i.is_clock and i.data[0] & 0xF0 == 0x90
                and i.mask == router.MASK_A]
    check("all lead note-ons sent", len(emitted) == len(expected),
          "%d sent / %d expected" % (len(emitted), len(expected)))
    if emitted and len(emitted) == len(expected):
        base = emitted[0][0] - expected[0].time
        errs = [abs((t - base) - e.time) * 1000.0 for (t, _), e in zip(emitted, expected)]
        worst = max(errs)
        check("worst note jitter < 5 ms", worst < 5.0, "%.2f ms" % worst)
        print("      jitter: max %.2f ms, mean %.2f ms over %d notes"
              % (worst, sum(errs) / len(errs), len(errs)))

    clock_stamps = [t for t, name, d in log if name == "A" and d == b"\xf8"]
    check("clock stream sent to A", len(clock_stamps) > 100, "%d ticks" % len(clock_stamps))

    print("\n[6] seek + chase")
    ps2 = ports.open_ports(["", ""], simulate=True)
    p2 = Player(ps2, realtime=False)
    p2.load(sched, "Test Song")
    p2.play()
    time.sleep(0.3)
    p2.seek(1.5)
    time.sleep(0.3)
    pos = p2.position()
    check("position advanced past seek", 1.4 < pos < 2.1, "%.2f s" % pos)
    prog = [d for _, _, d in ps2[0].log if len(d) == 2 and d[0] & 0xF0 == 0xC0]
    check("program change chased", any(d == b"\xc0\x30" for d in prog), str(prog[-3:]))
    spp = [d for _, _, d in ps2[0].log if d and d[0] == 0xF2]
    check("song position pointer sent", len(spp) >= 1, str(spp))
    p2.shutdown()

    print("\n[7] pause / resume holds notes")
    ps3 = ports.open_ports(["", ""], simulate=True)
    p3 = Player(ps3, realtime=False)
    p3.load(sched, "Test Song")
    p3.play()
    time.sleep(0.2)          # mid-way through the first held note
    p3.pause()
    offs = [d for _, _, d in ps3[0].log if len(d) >= 3 and d[0] & 0xF0 == 0x80]
    check("held note silenced on pause", len(offs) >= 1, "%d note-offs" % len(offs))
    before = len(ps3[0].log)
    time.sleep(0.3)
    check("nothing sent while paused", len(ps3[0].log) == before,
          "%d new" % (len(ps3[0].log) - before))
    p3.play()
    time.sleep(0.1)
    ons = [d for _, _, d in ps3[0].log[before:] if len(d) >= 3 and d[0] & 0xF0 == 0x90]
    check("note re-struck on resume", len(ons) >= 1, "%d note-ons" % len(ons))
    p3.shutdown()

    print("\n" + ("-" * 58))
    if FAILURES:
        print("FAILED: %d check(s): %s" % (len(FAILURES), ", ".join(FAILURES)))
        return 1
    print("All checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
