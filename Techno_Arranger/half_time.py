"""half_time.py - stretch a song's note timing (default x2) so a slow song's
loops keep their original, laid-back pace over a fast techno drum bed.
Only WHEN notes play changes. Pitches and velocities are untouched.

  python3 half_time.py song.mid [factor]   ->  song__halftime.mid
"""
import sys, os, mido

src = sys.argv[1]
factor = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
m = mido.MidiFile(src)
out = mido.MidiFile(type=m.type, ticks_per_beat=m.ticks_per_beat)
for trk in m.tracks:
    new = mido.MidiTrack()
    for msg in trk:
        new.append(msg.copy(time=round(msg.time * factor)))
    out.tracks.append(new)
dest = os.path.splitext(src)[0] + "__halftime.mid"
out.save(dest)
print("saved", dest)
