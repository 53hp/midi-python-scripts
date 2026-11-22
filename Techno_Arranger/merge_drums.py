"""merge_drums.py - fold the "Drum Bed" track into the song's drum track so the
file is back to Dan's standard 5 tracks (melodic ch 1-4 + drums ch 10).
Both are already on channel 10, and the one-owner-per-voice rule means no
voice is doubled, so nothing clashes when they are combined.

  python3 merge_drums.py file.mid   ->  file__5track.mid
"""
import sys, os, mido

src = sys.argv[1]
m = mido.MidiFile(src)
def is_drum(t): return any(getattr(x, "channel", None) == 9 for x in t)
drums = [t for t in m.tracks if is_drum(t)]
others = [t for t in m.tracks if not is_drum(t)]
final = mido.MidiTrack()
final.append(mido.MetaMessage("track_name", name="Drums", time=0))
pending = 0
for x in mido.merge_tracks(drums):
    if x.is_meta:
        pending += x.time
        continue
    final.append(x.copy(time=x.time + pending)); pending = 0
out = mido.MidiFile(type=1, ticks_per_beat=m.ticks_per_beat)
for t in others: out.tracks.append(t)
out.tracks.append(final)
dest = os.path.splitext(src)[0] + "__5track.mid"
out.save(dest)
print([t.name for t in out.tracks], "->", dest)
