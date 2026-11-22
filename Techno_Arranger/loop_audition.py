"""
loop_audition.py  -  for songs that DON'T repeat (ballads, live-played songs)

loop_finder.py looks for parts that already repeat. Many slow songs never
repeat exactly: every bar is a little different. For those, the loop has to
be CHOSEN: you pick a phrase you like and the arranger repeats it.

This script makes that choice easy by ear. It cuts the song into phrases
(4 bars by default) and plays each phrase twice in a row, one after another.
Listen in Ableton and note which phrases loop smoothly and sound good.

  python3 loop_audition.py song.mid [--bars 4] [--repeats 2] [--bpm 128]

Pitches and velocities are copied untouched. Each phrase gets a marker, and
the bar list is printed so you can find each phrase in Ableton.
"""
import argparse
import os
import mido


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("song")
    ap.add_argument("--bars", type=int, default=4)
    ap.add_argument("--repeats", type=int, default=2)
    ap.add_argument("--bpm", type=float, default=128)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    m = mido.MidiFile(a.song)
    tpb = m.ticks_per_beat
    bar = tpb * 4
    plen = bar * a.bars

    # collect notes per track
    tracks = []
    for trk in m.tracks:
        now, open_, notes, ch = 0, {}, [], None
        for msg in trk:
            now += msg.time
            if msg.type == "note_on" and msg.velocity > 0:
                open_.setdefault((msg.channel, msg.note), []).append((now, msg.velocity))
                ch = msg.channel
            elif msg.type in ("note_on", "note_off"):
                lst = open_.get((msg.channel, msg.note))
                if lst:
                    s, v = lst.pop(0)
                    notes.append((s, now, msg.channel, msg.note, v))
        if notes:
            tracks.append((trk.name or f"ch{ch + 1}", notes))

    end = max(n[1] for _, ns in tracks for n in ns)
    n_phrases = -(-end // plen)

    events = [[] for _ in tracks]
    markers, guide = [], []
    pos = 0
    for p in range(n_phrases):
        lo, hi = p * plen, (p + 1) * plen
        label = f"P{p + 1}_bars{p * a.bars + 1}-{(p + 1) * a.bars}"
        markers.append((pos, label))
        guide.append(f"bar {pos // bar + 1:4d}: {label}")
        for r in range(a.repeats):
            off = pos + r * plen - lo
            for i, (_, notes) in enumerate(tracks):
                for s, e, ch, n, v in notes:
                    if lo <= s < hi:
                        events[i].append((s + off, 1, mido.Message("note_on", channel=ch, note=n, velocity=v)))
                        events[i].append((min(e, hi) + off, 0, mido.Message("note_off", channel=ch, note=n, velocity=0)))
        pos += plen * a.repeats

    out = mido.MidiFile(type=1, ticks_per_beat=tpb)
    meta = mido.MidiTrack()
    song = os.path.splitext(os.path.basename(a.song))[0]
    meta.append(mido.MetaMessage("track_name", name=f"{song} loop audition", time=0))
    meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(a.bpm), time=0))
    meta.append(mido.MetaMessage("time_signature", numerator=4, denominator=4, time=0))
    now = 0
    for t, lab in markers:
        meta.append(mido.MetaMessage("marker", text=lab, time=t - now))
        now = t
    out.tracks.append(meta)
    for (name, _), ev in zip(tracks, events):
        trk = mido.MidiTrack()
        trk.append(mido.MetaMessage("track_name", name=name, time=0))
        ev.sort(key=lambda x: (x[0], x[1]))
        now = 0
        for t, _, msg in ev:
            msg.time = t - now
            now = t
            trk.append(msg)
        out.tracks.append(trk)

    dest = a.out or os.path.splitext(a.song)[0] + "__LOOP_AUDITION.mid"
    out.save(dest)
    print("\n".join(guide))
    print(f"{n_phrases} phrases x{a.repeats}, {pos // bar} bars at {a.bpm} BPM -> {dest}")


if __name__ == "__main__":
    main()
