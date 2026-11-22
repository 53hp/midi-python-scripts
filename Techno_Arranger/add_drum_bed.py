"""
add_drum_bed.py  -  lay one of your favourite drum loops under a song as a
constant "bed" that never stops, without the two drum parts fighting.

The rule that stops the clashing: every drum VOICE (kick, snare, hats) has
exactly ONE owner at a time. If the bed plays the hats, the song's own hats
are muted, and the song keeps its kick and snare. Or the other way round.

  python3 add_drum_bed.py song.mid bed.mid --bed-plays hats
  python3 add_drum_bed.py song.mid bed.mid --bed-plays kick,snare

The bed goes on its own track called "Drum Bed" (MIDI channel 10), so in
Ableton you can mute/solo it or give it a different kit. Bed notes keep their
original velocities and feel; they are only tiled (repeated) to fill the song.
Song drums keep everything except the voices the bed now owns.
Melodic tracks are not touched at all.
"""
import argparse
import os
import mido

VOICES = {
    "kick":  {35, 36},
    "snare": {37, 38, 39, 40},      # snare, side stick, clap
    "hats":  {42, 44, 46},          # closed, pedal, open hat
}
DRUM_CH = 9                          # MIDI channel 10, counted from 0


def absolute(track):
    """List of (tick, msg) with absolute times."""
    now, out = 0, []
    for msg in track:
        now += msg.time
        out.append((now, msg))
    return out


def rebuild(name, events):
    """events = list of (tick, order, msg) -> MidiTrack with delta times."""
    trk = mido.MidiTrack()
    trk.append(mido.MetaMessage("track_name", name=name, time=0))
    events.sort(key=lambda e: (e[0], e[1]))
    now = 0
    for t, _, msg in events:
        trk.append(msg.copy(time=t - now))
        now = t
    return trk


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("song")
    ap.add_argument("bed")
    ap.add_argument("--bed-plays", default="hats",
                    help="comma list of voices the bed owns: kick,snare,hats")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    owned = set()
    for v in a.bed_plays.split(","):
        owned |= VOICES[v.strip()]

    song = mido.MidiFile(a.song)
    bed = mido.MidiFile(a.bed)
    tpb = song.ticks_per_beat
    scale = tpb / bed.ticks_per_beat

    # ---- bed: collect the chosen voices, scale to the song's resolution
    bed_notes = []                       # (start, end, note, velocity)
    open_ = {}
    for trk in bed.tracks:
        for t, msg in absolute(trk):
            if msg.type not in ("note_on", "note_off") or msg.note not in owned:
                continue
            t = round(t * scale)
            if msg.type == "note_on" and msg.velocity > 0:
                open_[msg.note] = (t, msg.velocity)
            elif msg.note in open_:
                s, v = open_.pop(msg.note)
                bed_notes.append((s, max(t, s + 1), msg.note, v))
    bar = tpb * 4
    bed_len = -(-max(e for _, e, _, _ in bed_notes) // bar) * bar  # whole bars

    # ---- song length
    song_end = max(t for trk in song.tracks for t, _ in absolute(trk))
    song_end = -(-song_end // bar) * bar

    # ---- tile the bed across the whole song
    bed_events = []
    for rep in range(0, song_end, bed_len):
        for s, e, n, v in bed_notes:
            if rep + s >= song_end:
                continue
            bed_events.append((rep + s, 1, mido.Message("note_on", channel=DRUM_CH, note=n, velocity=v)))
            bed_events.append((min(rep + e, song_end), 0, mido.Message("note_off", channel=DRUM_CH, note=n, velocity=0)))

    # ---- copy song, removing the owned voices from its drum track
    out = mido.MidiFile(type=1, ticks_per_beat=tpb)
    removed = 0
    for trk in song.tracks:
        is_drums = any(getattr(m, "channel", None) == DRUM_CH for m in trk)
        if not is_drums:
            out.tracks.append(trk)
            continue
        kept = []
        for t, msg in absolute(trk):
            if msg.type in ("note_on", "note_off") and msg.note in owned:
                removed += msg.type == "note_on" and msg.velocity > 0
                continue
            if msg.type == "end_of_track" or (msg.is_meta and msg.type == "track_name"):
                continue
            kept.append((t, 0 if msg.type == "note_off" else 1, msg))
        out.tracks.append(rebuild(trk.name or "Drums", kept))
    out.tracks.append(rebuild("Drum Bed", bed_events))

    base = os.path.splitext(a.song)[0]
    tag = a.bed_plays.replace(",", "+")
    dest = a.out or f"{base}__bed_{tag}.mid"
    out.save(dest)
    print(f"bed plays {tag}: {len(bed_events)//2} bed notes tiled every {bed_len//bar} bars, "
          f"{removed} song drum hits handed over to the bed -> {dest}")


if __name__ == "__main__":
    main()
