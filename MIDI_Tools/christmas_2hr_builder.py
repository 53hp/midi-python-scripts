"""
christmas_2hr_builder.py

Joins the Christmas songs from 01_Working_5Track_ByBand into one long
5-track MIDI file for the Disting NT.

Per song, the tracks are re-ordered:
  Channel 1 = busiest non-drum track (most notes)
  Channel 2 = second busiest non-drum track
  Channel 3+ = the rest of the non-drum tracks, busiest first
  Drum tracks (MIDI channel 10 in the source) always go last.

Original tempo maps are restored from 03_Archive_Originals (the 5-track
crunch stripped them; tick resolution matches, so the map lines up).
Everything is then slowed by one factor so the total runs TARGET_MINUTES.

Output: Type 1, 5 tracks, 96 TPQN, notes only (CC, program change, pitch
bend stripped), tempo map on track 1. Also writes ~30 minute parts in
case the full file is too big for the player.

Run with: /usr/bin/python3 christmas_2hr_builder.py
"""

import os
import tarfile
import io
import mido

LIB = os.path.expanduser("~/Desktop/MIDI Library")
SRC = os.path.join(LIB, "01_Working_5Track_ByBand")
ARCHIVE = os.path.join(
    LIB, "03_Archive_Originals",
    "Original MIDI Database (2199 bands, 17256 songs, full multitrack).tar.gz")
OUT_DIR = os.path.join(LIB, "04_My_Own_MIDI", "Disting_NT", "Christmas_2hr")

TARGET_MINUTES = 120
OUT_TPB = 96
GAP_SECONDS = 4          # silence between songs (before slow-down)
PART_MINUTES = 30

# (5-track file, archive original or None, fallback BPM if no original)
# Order: gentle opening, livelier middle, gentle close.
SONGS = [
    ("Enya/No Holly For Miss Quinn_15.mid", "Enya/No Holly For Miss Quinn.mid", None),
    ("Chip Davis/The Holly And The Ivy_15.mid", "Chip Davis/The Holly And The Ivy.mid", None),
    ("Nat King Cole/Christmas Song_15.mid", "Nat King Cole/Christmas Song.mid", None),
    ("Claude Debussy/Children's Corner - IV. The Snow is Dancing_11.mid", "Claude Debussy/Children's Corner - IV. The Snow is Dancing.mid", None),
    ("Berlin Irving/White Christmas_15.mid", "Berlin Irving/White Christmas.mid", None),
    ("Renee Rosnes/It Came Upon a Midnight Clear   Away in a Manger_14.mid", "Renee Rosnes/It Came Upon a Midnight Clear   Away in a Manger.mid", None),
    ("Mariah Carey/Miss You Most (At Christmas Time)_15.mid", "Mariah Carey/Miss You Most (At Christmas Time).mid", None),
    ("Shakatak/The Christmas Song_15.mid", "Shakatak/The Christmas Song.mid", None),
    ("Elvis Presley/Blue Christmas_15.mid", "Elvis Presley/Blue Christmas.mid", None),
    ("Eagles/Please Come Home for Christmas_15.mid", "Eagles/Please Come Home for Christmas.mid", None),
    ("Grant & Forsyth/White Christmas_15.mid", "Grant & Forsyth/White Christmas.mid", None),
    ("Bryan Adams/Christmas Time_15.mid", "Bryan Adams/Christmas Time.mid", None),
    ("Neil Diamond/Happy Christmas_15.mid", "Neil Diamond/Happy Christmas.mid", None),
    ("_Workbench_and_Favorites/2_Processed_5Tracks__Last Christmas (Karaoke)_15.mid", None, 107),
    ("Emerson, Lake & Palmer/I Believe in Father Christmas_15.mid", "Emerson, Lake & Palmer/I Believe in Father Christmas.mid", None),
    ("Band Aid/Do They Know It's Christmas_15.mid", "Band Aid/Do They Know It's Christmas.mid", None),
    ("Mariah Carey/All I Want for Christmas Is You_15.mid", "Mariah Carey/All I Want for Christmas Is You.mid", None),
    ("Jose Feliciano/Feliz Navidad.2_15.mid", "Jose Feliciano/Feliz Navidad.2.mid", None),
    ("Haggard. Merle/Rudolph the Red-Nosed Reindeer_15.mid", "Haggard. Merle/Rudolph the Red-Nosed Reindeer.mid", None),
    ("Rogers Kenny/Medley: Winter Wonderland_15.mid", "Rogers Kenny/Medley: Winter Wonderland.mid", None),
    ("Pat Boone/We Wish You a Merry Christmas_15.mid", "Pat Boone/We Wish You a Merry Christmas.mid", None),
    ("Grant & Forsyth/It's Gonna Be a Cold, Cold Christmas (Without You)_15.mid", "Grant & Forsyth/It's Gonna Be a Cold, Cold Christmas (Without You).mid", None),
    ("Crosby Bing/White Christmas.1_15.mid", "Crosby Bing/White Christmas.1.mid", None),
    ("Gounod Charles/Ave Maria_12.mid", "Gounod Charles/Ave Maria.mid", None),
    ("Cash Johnny/Silent Night_15.mid", "Cash Johnny/Silent Night.mid", None),
    ("Mariah Carey/Silent Night.1_15.mid", "Mariah Carey/Silent Night.1.mid", None),
]


def load_originals():
    """Pull the tempo maps of the needed originals straight out of the tar."""
    wanted = {"clean_midi/" + o for _, o, _ in SONGS if o}
    maps = {}
    with tarfile.open(ARCHIVE, "r:gz") as tar:
        for member in tar:
            if member.name in wanted:
                data = tar.extractfile(member).read()
                mid = mido.MidiFile(file=io.BytesIO(data))
                tick, tm = 0, []
                for msg in mido.merge_tracks(mid.tracks):
                    tick += msg.time
                    if msg.type == "set_tempo":
                        tm.append((tick, msg.tempo))
                maps[member.name[len("clean_midi/"):]] = (mid.ticks_per_beat, tm)
    return maps


def song_events(path, tempo_map):
    """Return (tracks, tempos, length_ticks) at OUT_TPB.
    tracks: list of 5 lists of (tick, type, note, velocity), ordered by rank."""
    mid = mido.MidiFile(path)
    scale = OUT_TPB / mid.ticks_per_beat
    parts = []
    for trk in mid.tracks:
        tick, ev, is_drum = 0, [], False
        for msg in trk:
            tick += msg.time
            if msg.type not in ("note_on", "note_off"):
                continue
            if msg.channel == 9:
                is_drum = True
            on = msg.type == "note_on" and msg.velocity > 0
            ev.append((round(tick * scale), "note_on" if on else "note_off",
                       msg.note, msg.velocity if on else 0))
        n = sum(1 for e in ev if e[1] == "note_on")
        if n:
            parts.append((is_drum, n, ev))
    # drop exact duplicate parts so two channels don't carry the same line
    seen, uniq = set(), []
    for p in parts:
        key = tuple(p[2])
        if key not in seen:
            seen.add(key)
            uniq.append(p)
    melodic = sorted([p for p in uniq if not p[0]], key=lambda p: -p[1])
    drums = sorted([p for p in uniq if p[0]], key=lambda p: -p[1])
    ordered = (melodic + drums)[:5]
    tracks = [p[2] for p in ordered] + [[] for _ in range(5 - len(ordered))]
    length = max((e[0] for t in tracks for e in t), default=0)
    tempos = [(round(t * scale), tp) for t, tp in tempo_map] or [(0, 500000)]
    # tempo changes after the last note would leak into the next song
    tempos = [tempos[0]] + [x for x in tempos[1:] if x[0] < length]
    if tempos[0][0] != 0:
        tempos.insert(0, (0, tempos[0][1]))
    roles = ["drums" if p[0] else "melodic" for p in ordered]
    return tracks, tempos, length, roles


def seconds(tempos, start, end):
    """Seconds between two ticks under a tempo map (OUT_TPB)."""
    total, cur = 0.0, tempos[0][1]
    pos = start
    for t, tp in tempos:
        if t <= start:
            cur = tp
            continue
        if t >= end:
            break
        total += (t - pos) * cur / 1e6 / OUT_TPB
        pos, cur = t, tp
    return total + (end - pos) * cur / 1e6 / OUT_TPB


def build(songs, factor):
    """Lay songs end to end. factor > 1 slows everything down."""
    tracks = [[] for _ in range(5)]
    tempo_ev = []
    offset = 0
    gap_ticks = OUT_TPB * 4          # 4 beats of silence...
    gap_tempo = int(GAP_SECONDS / 4 * 1e6 * factor)   # ...lasting GAP_SECONDS
    for s in songs:
        for i, t in enumerate(s["tracks"]):
            tracks[i].extend((offset + e[0],) + e[1:] for e in t)
        tempo_ev.extend((offset + t, int(tp * factor)) for t, tp in s["tempos"])
        end = offset + s["length"] + OUT_TPB  # let last notes ring a beat
        tempo_ev.append((end, gap_tempo))
        offset = end + gap_ticks
    mid = mido.MidiFile(type=1, ticks_per_beat=OUT_TPB)
    for i in range(5):
        trk = mido.MidiTrack()
        trk.append(mido.MetaMessage("track_name", name=f"Ch{i + 1}", time=0))
        ev = [(t, 0 if ty == "note_off" else 2, mido.Message(ty, channel=i, note=n, velocity=v))
              for t, ty, n, v in tracks[i]]
        if i == 0:
            ev += [(t, 1, mido.MetaMessage("set_tempo", tempo=tp)) for t, tp in tempo_ev]
        ev.sort(key=lambda x: (x[0], x[1]))
        last = 0
        for t, _, msg in ev:
            trk.append(msg.copy(time=t - last))
            last = t
        trk.append(mido.MetaMessage("end_of_track", time=offset - last if offset > last else 0))
        mid.tracks.append(trk)
    return mid


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    maps = load_originals()
    songs = []
    for rel, orig, fallback in SONGS:
        tm = []
        if orig:
            tpb_o, tm = maps[orig]
        elif fallback:
            tm = [(0, mido.bpm2tempo(fallback))]
        tr, tempos, length, roles = song_events(os.path.join(SRC, rel), tm)
        secs = seconds(tempos, 0, length + OUT_TPB)  # + ring-out beat
        name = os.path.basename(rel).rsplit("_", 1)[0].replace("2_Processed_5Tracks__", "")
        songs.append(dict(name=name, tracks=tr, tempos=tempos, length=length,
                          secs=secs, roles=roles))

    raw = sum(s["secs"] + GAP_SECONDS for s in songs)
    factor = TARGET_MINUTES * 60 / raw
    full = build(songs, factor)
    full_path = os.path.join(OUT_DIR, "Christmas_Soothing_2hr_5ch.mid")
    full.save(full_path)

    # ~30 minute parts
    parts, cur, acc = [], [], 0
    for s in songs:
        cur.append(s)
        acc += (s["secs"] + GAP_SECONDS) * factor
        if acc >= PART_MINUTES * 60 - 60:
            parts.append(cur)
            cur, acc = [], 0
    if cur:
        parts.append(cur)
    for i, p in enumerate(parts, 1):
        build(p, factor).save(os.path.join(OUT_DIR, f"Christmas_Soothing_Part{i}_5ch.mid"))

    # tracklist
    lines = [f"Slow-down factor: {factor:.3f} (each song plays at "
             f"{100 / factor:.0f}% of its original tempo)", ""]
    t = 0
    for s in songs:
        bpm = mido.tempo2bpm(s["tempos"][0][1]) / factor
        lines.append(f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}  "
                     f"{s['name']}  ({bpm:.0f} BPM start)  ch1-5 = {', '.join(s['roles'])}")
        t += (s["secs"] + GAP_SECONDS) * factor
    lines.append(f"\nTotal: {int(t // 3600)}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}")
    with open(os.path.join(OUT_DIR, "Tracklist.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("\nfull file:", full_path, os.path.getsize(full_path), "bytes;",
          "length check", round(mido.MidiFile(full_path).length / 60, 1), "min")
    for i in range(1, len(parts) + 1):
        p = os.path.join(OUT_DIR, f"Christmas_Soothing_Part{i}_5ch.mid")
        print(os.path.basename(p), os.path.getsize(p), "bytes",
              round(mido.MidiFile(p).length / 60, 1), "min")


if __name__ == "__main__":
    main()
