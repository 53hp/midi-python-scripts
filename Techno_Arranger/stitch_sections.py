"""Join all the listening clips for a song into ONE type-1 MIDI file,
one after another with a 1-bar gap, so you can audition every section in
Ableton. Each track stays its own track. Notes are copied untouched."""
import sys, os, re, glob, mido

folder = sys.argv[1]
song = os.path.basename(os.path.normpath(folder))
clips = glob.glob(os.path.join(folder, f"{song}__S*_bars*.mid"))
clips.sort(key=lambda p: int(re.search(r"__S(\d+)_", p).group(1)))

first = mido.MidiFile(clips[0])
tpb = first.ticks_per_beat
bar = tpb * 4
tempo = next(m.tempo for m in first.tracks[0] if m.type == "set_tempo")
names = [t.name for t in first.tracks[1:]]
events = [[] for _ in names]
markers = []
pos = 0
guide = []
for path in clips:
    m = mido.MidiFile(path)
    label = re.search(r"__(S\d+_bars[\d-]+)", path).group(1)
    markers.append((pos, label))
    length = 0
    for i, trk in enumerate(m.tracks[1:]):
        now = 0
        for msg in trk:
            now += msg.time
            if msg.type in ("note_on", "note_off"):
                events[i].append((pos + now, 0 if msg.type == "note_off" else 1, msg.copy(time=0)))
        length = max(length, now)
    n_bars = -(-length // bar)
    guide.append(f"bar {pos // bar + 1:3d}: {label}  ({n_bars} bars)")
    pos += (n_bars + 1) * bar          # 1 empty bar between sections

out = mido.MidiFile(type=1, ticks_per_beat=tpb)
meta = mido.MidiTrack()
meta.append(mido.MetaMessage("track_name", name=f"{song} sections", time=0))
meta.append(mido.MetaMessage("set_tempo", tempo=tempo, time=0))
meta.append(mido.MetaMessage("time_signature", numerator=4, denominator=4, time=0))
now = 0
for t, label in markers:
    meta.append(mido.MetaMessage("marker", text=label, time=t - now)); now = t
out.tracks.append(meta)
for name, ev in zip(names, events):
    trk = mido.MidiTrack()
    trk.append(mido.MetaMessage("track_name", name=name, time=0))
    ev.sort(key=lambda x: (x[0], x[1]))
    now = 0
    for t, _, msg in ev:
        msg.time = t - now; now = t; trk.append(msg)
    out.tracks.append(trk)
dest = os.path.join(folder, f"{song}__ALL_SECTIONS.mid")
out.save(dest)
print("\n".join(guide)); print("saved", dest, "type", out.type, "tracks", len(out.tracks))
