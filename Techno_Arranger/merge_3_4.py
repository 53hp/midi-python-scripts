"""
merge_3_4.py  -  turn a 5-track file into 4 tracks:
    track 1, track 2, (track 3 + track 4 merged), drums

Rules for the merged track:
  1. Ceiling: any note ABOVE the ceiling (default G3 = MIDI 67, the way
     Ableton names notes) is removed, from both track 3 and track 4.
     Notes are removed, never moved. Pitches stay read-only.
  2. Track 3 has priority. After the ceiling is applied:
       - a track 4 note that STARTS while a track 3 note is playing is dropped
       - a track 4 note that is still ringing when a track 3 note starts is
         cut short at that point
     So wherever track 3 plays, you hear only track 3. Track 4 fills the gaps.
  3. The merged track plays on track 3's MIDI channel.

Track 2 is made MONOPHONIC with LOW-NOTE PRIORITY (like a mono bass synth):
  - if track 2 plays a chord, only the lowest note of it is kept
  - if a lower note starts while a higher one rings, the higher one is cut
  - if a higher note starts while a lower one rings, the higher one is dropped
  If track 2 has no chords, nothing changes. Turn off with --no-mono2.
  AFTER that, any track 2 note above C3 (MIDI 60, Ableton naming) is moved
  down an octave (repeatedly, until it is C3 or lower) so no high stragglers
  end up in the bass. C3 itself stays. Change with --bass-top.

BASS DETECTION: some files don't put the bass on track 2 (e.g. You Should Be
Dancing has it 3rd). By default the melodic track that sits LOWEST (10th-percentile pitch)
is treated as "track 2" (the bass); the other three keep their order as tracks
1, 3 and 4. Turn off with --no-auto-bass to use plain file order.

OUTPUT CHANNELS are always set to: track 1 = ch1, bass = ch2, merged 3+4 = ch3,
drums = ch10, so no two tracks share a channel on the Disting NT.

"Track 3" and "track 4" mean the 3rd and 4th melodic (non-drum) tracks, in order,
after the bass has been picked out. Velocities and timing are untouched.

  python3 merge_3_4.py song.mid [--ceiling 67]   ->  song__4track.mid
"""
import argparse
import os
import mido

DRUM_CH = 9


def notes_of(track):
    now, open_, out = 0, {}, []
    for msg in track:
        now += msg.time
        if msg.type == "note_on" and msg.velocity > 0:
            open_.setdefault(msg.note, []).append((now, msg.velocity))
        elif msg.type in ("note_on", "note_off") and open_.get(msg.note):
            s, v = open_[msg.note].pop(0)
            out.append([s, now, msg.note, v])
    return sorted(out)


def channel_of(track):
    return next((m.channel for m in track if m.type == "note_on"), 0)


def build(name, channel, notes):
    ev = []
    for s, e, n, v in notes:
        ev.append((s, 1, mido.Message("note_on", channel=channel, note=n, velocity=v)))
        ev.append((e, 0, mido.Message("note_off", channel=channel, note=n, velocity=0)))
    ev.sort(key=lambda x: (x[0], x[1]))
    trk = mido.MidiTrack()
    trk.append(mido.MetaMessage("track_name", name=name, time=0))
    now = 0
    for t, _, msg in ev:
        msg.time = t - now
        now = t
        trk.append(msg)
    return trk


def mono_low(notes):
    """Keep only the lowest sounding note at any moment. Returns (notes, removed, cut)."""
    notes = sorted(notes, key=lambda n: (n[0], n[2]))   # by start, lowest first
    kept, removed, cut = [], 0, 0
    for s, e, n, v in notes:
        ringing = [k for k in kept if k[0] <= s < k[1]]
        if any(k[2] <= n for k in ringing):
            removed += 1                                 # a lower/equal note owns it
            continue
        for k in ringing:                                # new note is lower: cut higher
            k[1] = s
            cut += 1
        kept.append([s, e, n, v])
    kept = [k for k in kept if k[1] > k[0]]
    return kept, removed, cut


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("song")
    ap.add_argument("--ceiling", type=int, default=67,
                    help="highest note kept (67 = G3 in Ableton, 55 = G3 in the C4=60 system)")
    ap.add_argument("--bass-top", type=int, default=60,
                    help="track 2 notes above this drop an octave (60 = C3 in Ableton)")
    ap.add_argument("--no-auto-bass", action="store_true",
                    help="use file order: 2nd melodic track is the bass")
    ap.add_argument("--no-mono2", action="store_true", help="leave track 2 chords alone")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    m = mido.MidiFile(a.song)
    note_tracks = [t for t in m.tracks if any(x.type == "note_on" for x in t)]
    melodic = [t for t in note_tracks if channel_of(t) != DRUM_CH]
    if len(melodic) < 4:
        raise SystemExit(f"need 4 melodic tracks, found {len(melodic)}")
    melodic = melodic[:4]
    if not a.no_auto_bass:
        def low(t):                      # 10th-percentile pitch: how low the part sits
            ps = sorted(n[2] for n in notes_of(t))
            return ps[len(ps) // 10]
        bass = min(melodic, key=low)
        rest = [t for t in melodic if t is not bass]
        melodic = [rest[0], bass, rest[1], rest[2]]
    t1, t2, t3, t4 = melodic
    order_msg = "bass = original melodic track #" + str(
        [t for t in m.tracks if any(x.type == "note_on" for x in t) and channel_of(t) != DRUM_CH].index(t2) + 1)

    mono_msg = "track 2 left as is"
    if not a.no_mono2:
        n2, r2, c2 = mono_low(notes_of(t2))
        moved = 0
        for nt in n2:
            if nt[2] > a.bass_top:
                moved += 1
                while nt[2] > a.bass_top:
                    nt[2] -= 12
        mono_msg = (f"track 2 mono (low note): {r2} chord notes removed, {c2} cut short, "
                    f"{moved} high notes dropped an octave")

    n3 = notes_of(t3)
    n4 = notes_of(t4)
    before = len(n3) + len(n4)
    n3 = [n for n in n3 if n[2] <= a.ceiling]
    n4 = [n for n in n4 if n[2] <= a.ceiling]
    over = before - len(n3) - len(n4)

    # track 3 priority
    kept4, dropped, trimmed = [], 0, 0
    for s, e, n, v in n4:
        if any(s3 <= s < e3 for s3, e3, _, _ in n3):
            dropped += 1
            continue
        cut = min((s3 for s3, _, _, _ in n3 if s < s3 < e), default=e)
        if cut < e:
            trimmed += 1
        kept4.append([s, cut, n, v])

    merged = n3 + kept4
    # never let the same pitch overlap itself on one channel
    merged.sort()
    last_end = {}
    clean = []
    for s, e, n, v in merged:
        if n in last_end and last_end[n][0] > s:
            last_end[n][1][1] = s          # cut the earlier copy short
        item = [s, e, n, v]
        clean.append(item)
        last_end[n] = (e, item)
    clean = [x for x in clean if x[1] > x[0]]

    out = mido.MidiFile(type=1, ticks_per_beat=m.ticks_per_beat)
    for t in m.tracks:                       # tempo / marker tracks first
        if not any(x.type == "note_on" for x in t):
            out.tracks.append(t)
    out.tracks.append(build(t1.name or "Track 1", 0, notes_of(t1)))
    out.tracks.append(build(t2.name or "Bass", 1, n2 if not a.no_mono2 else notes_of(t2)))
    name = f"{t3.name or 'Track 3'} + {t4.name or 'Track 4'}".strip()
    out.tracks.append(build(name, 2, clean))
    for t in m.tracks:                       # drums, untouched
        if any(x.type == "note_on" for x in t) and channel_of(t) == DRUM_CH:
            out.tracks.append(t)

    dest = a.out or os.path.splitext(a.song)[0] + "__4track.mid"
    out.save(dest)
    print(f"ceiling {a.ceiling}: {over} notes above it removed | track 4: {dropped} notes dropped "
          f"under track 3, {trimmed} cut short | merged track {len(clean)} notes\n{order_msg} | {mono_msg} -> {dest}")


if __name__ == "__main__":
    main()
