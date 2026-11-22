"""
loop_finder.py  -  Step 1 of the Techno Arranger (read-only, no arranging)

What it does, in plain terms:
  1. Opens one of your 5-track MIDI files (melodic ch 1-4, drums ch 10).
  2. Chops every track into bars (4/4 assumed, since the 01_Working files had
     their time signature stripped).
  3. Gives every distinct bar a letter, per track. Bars that are the same (or
     nearly the same) get the same letter.
  4. Finds the repeating 1/2/4/8-bar loops on each track.
  5. Looks at all 5 tracks together and splits the song into SECTIONS
     (stretches where the same combination of loops is playing).
  6. Writes a text report, a picture of the bar map, and one short MIDI file
     per section so you can LISTEN and decide if it found the right parts.

Pitches are never changed. The exported section files are straight copies of
the notes in the original file, just cut out and moved to bar 1.

Usage:
  python3 loop_finder.py "path/to/song.mid"  [output_folder]  [--bpm 130]

Needs: pip install mido matplotlib
"""

import sys
import os
import argparse
from collections import Counter, defaultdict

import mido

# ---------------------------------------------------------------- settings
SIMILAR = 0.85        # how alike two bars must be to count as "the same" (0-1)
EXPORT_BARS = 8       # length of each exported listening clip


# ---------------------------------------------------------------- reading
def read_notes(midi):
    """Return a list of tracks. Each track = dict(name, channel, notes[]).
    Each note = (start_tick, end_tick, pitch, velocity)."""
    tracks = []
    for trk in midi.tracks:
        now = 0
        open_notes = defaultdict(list)
        notes = []
        channel = None
        name = trk.name or ""
        for msg in trk:
            now += msg.time
            if msg.type == "note_on" and msg.velocity > 0:
                open_notes[(msg.channel, msg.note)].append((now, msg.velocity))
                channel = msg.channel
            elif msg.type in ("note_off", "note_on"):
                key = (msg.channel, msg.note)
                if open_notes[key]:
                    start, vel = open_notes[key].pop(0)
                    notes.append((start, now, msg.note, vel))
        if notes:
            notes.sort()
            tracks.append({"name": name, "channel": channel, "notes": notes})
    return tracks


# ---------------------------------------------------------------- bar maps
def bar_fingerprints(notes, bar_len, n_bars, grid):
    """For each bar, a set of (onset_on_grid, pitch). Empty bar = empty set."""
    bars = [set() for _ in range(n_bars)]
    for start, end, pitch, vel in notes:
        b = start // bar_len
        if b < n_bars:
            onset = round((start - b * bar_len) / grid)
            bars[b].add((onset, pitch))
    return bars


def similarity(a, b):
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def label_bars(fps):
    """Give each bar a letter. Similar bars share a letter. '.' = silent bar."""
    reps = []          # representative fingerprint for each letter
    labels = []
    for fp in fps:
        if not fp:
            labels.append(".")
            continue
        best, best_sim = None, 0.0
        for i, rep in enumerate(reps):
            s = similarity(fp, rep)
            if s > best_sim:
                best, best_sim = i, s
        if best is not None and best_sim >= SIMILAR:
            labels.append(letter(best))
        else:
            reps.append(fp)
            labels.append(letter(len(reps) - 1))
    return labels


def letter(i):
    abc = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    return abc[i] if i < len(abc) else f"<{i}>"


# ---------------------------------------------------------------- loops
def find_loops(labels):
    """Find the repeating phrases on one track.
    Returns list of (length_in_bars, phrase, times_it_occurs, bar_starts)."""
    found = []
    for L in (1, 2, 4, 8):
        counts = defaultdict(list)
        for s in range(0, len(labels) - L + 1, L):
            phrase = tuple(labels[s:s + L])
            if all(x == "." for x in phrase):
                continue
            counts[phrase].append(s)
        for phrase, starts in counts.items():
            if len(starts) >= 2:
                found.append((L, phrase, len(starts), starts))
    # keep the most useful: longest phrases that still repeat a lot
    found.sort(key=lambda x: (-(x[0] * x[2]), -x[0]))
    return found


def compress(labels):
    """Turn A A A A B B into 'A x4  B x2' style text."""
    out = []
    prev, run = None, 0
    for lab in labels:
        if lab == prev:
            run += 1
        else:
            if prev is not None:
                out.append(f"{prev}x{run}" if run > 1 else prev)
            prev, run = lab, 1
    if prev is not None:
        out.append(f"{prev}x{run}" if run > 1 else prev)
    return " ".join(out)


# ---------------------------------------------------------------- sections
def find_sections(track_labels, n_bars, chunk=4):
    """A section = a run of 4-bar phrases where the same set of tracks is
    playing. Working in 4-bar phrases (not single bars) stops sparse parts,
    like a bass guitar with gaps, from chopping the song into tiny pieces."""
    def chunk_state(s):
        e = min(s + chunk, n_bars)
        return tuple(any(x != "." for x in tl[s:e]) for tl in track_labels)

    starts = list(range(0, n_bars, chunk))
    sections = []
    for s in starts:
        st = chunk_state(s)
        e = min(s + chunk, n_bars)
        if sections and sections[-1][2] == st:
            sections[-1][1] = e
        else:
            sections.append([s, e, st])
    # a lone 4-bar phrase sandwiched between two identical neighbours is a
    # blip (a dropout or a one-off lick): fold it in
    changed = True
    while changed:
        changed = False
        for i in range(1, len(sections) - 1):
            a, b, c = sections[i - 1], sections[i], sections[i + 1]
            if (b[1] - b[0]) <= chunk and a[2] == c[2]:
                a[1] = c[1]
                del sections[i:i + 2]
                changed = True
                break
    return [[s, e] for s, e, _ in sections]


def section_signature(track_labels, s, e):
    """Name each section by which tracks play and their main loop letter, so
    the same material coming back later gets the same S-number."""
    sig = []
    for tl in track_labels:
        c = Counter(x for x in tl[s:e] if x != ".")
        sig.append(c.most_common(1)[0][0] if c else ".")
    return tuple(sig)


# ---------------------------------------------------------------- export
def export_clip(tracks, midi, start_bar, n_bars, bar_len, bpm, path):
    """Copy the notes from start_bar..start_bar+n_bars into a new 5-track file,
    moved to bar 1. Pitches and velocities untouched."""
    out = mido.MidiFile(type=1, ticks_per_beat=midi.ticks_per_beat)
    meta = mido.MidiTrack()
    meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=0))
    meta.append(mido.MetaMessage("time_signature", numerator=4, denominator=4, time=0))
    out.tracks.append(meta)
    lo, hi = start_bar * bar_len, (start_bar + n_bars) * bar_len
    for t in tracks:
        trk = mido.MidiTrack()
        trk.append(mido.MetaMessage("track_name", name=t["name"], time=0))
        events = []
        for st, en, p, v in t["notes"]:
            if lo <= st < hi:
                events.append((st - lo, 1, mido.Message("note_on", channel=t["channel"], note=p, velocity=v)))
                events.append((min(en, hi) - lo, 0, mido.Message("note_off", channel=t["channel"], note=p, velocity=0)))
        events.sort(key=lambda x: (x[0], x[1]))
        now = 0
        for tick, _, msg in events:
            msg.time = tick - now
            now = tick
            trk.append(msg)
        out.tracks.append(trk)
    out.save(path)


# ---------------------------------------------------------------- picture
def draw_map(track_names, track_labels, sections, sec_names, path, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap

    n_bars = len(track_labels[0])
    palette = ["#4C78A8", "#F58518", "#54A24B", "#E45756", "#72B7B2", "#EECA3B",
               "#B279A2", "#FF9DA6", "#9D755D", "#BAB0AC", "#2F4B7C", "#A05195"]
    fig, ax = plt.subplots(figsize=(max(12, n_bars / 12), 3.2))
    for row, labs in enumerate(track_labels):
        uniq = [x for x in dict.fromkeys(labs) if x != "."]
        # colour the most-used letters; rarer ones grey
        freq = Counter(x for x in labs if x != ".")
        top = [x for x, _ in freq.most_common(len(palette))]
        for b, lab in enumerate(labs):
            if lab == ".":
                continue
            col = palette[top.index(lab)] if lab in top else "#cccccc"
            ax.add_patch(plt.Rectangle((b, row), 1, 0.9, color=col, lw=0))
    for (s, e), nm in zip(sections, sec_names):
        ax.axvline(s, color="black", lw=1)
        ax.text(s + 0.5, len(track_labels) + 0.1, nm, fontsize=8, va="bottom")
    ax.set_xlim(0, n_bars)
    ax.set_ylim(0, len(track_labels) + 1)
    ax.set_yticks([i + 0.45 for i in range(len(track_names))])
    ax.set_yticklabels(track_names, fontsize=8)
    ax.set_xticks(range(0, n_bars + 1, 16))
    ax.set_xticklabels([str(x + 1) for x in range(0, n_bars + 1, 16)], fontsize=7)
    ax.set_xlabel("bar  (same colour on a row = same loop, white = silent)")
    ax.set_title(title, fontsize=10)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("midi_file")
    ap.add_argument("out_dir", nargs="?", default=None)
    ap.add_argument("--bpm", type=float, default=None,
                    help="tempo for the exported clips (01_Working files have none)")
    args = ap.parse_args()

    midi = mido.MidiFile(args.midi_file)
    tpb = midi.ticks_per_beat
    bar_len = tpb * 4
    grid = tpb / 8                     # 32nd-note grid for comparing bars

    bpm = args.bpm
    if bpm is None:
        for trk in midi.tracks:
            for msg in trk:
                if msg.type == "set_tempo":
                    bpm = round(mido.tempo2bpm(msg.tempo), 2)
                    break
            if bpm:
                break
    bpm = bpm or 120

    tracks = read_notes(midi)
    last_tick = max(n[1] for t in tracks for n in t["notes"])
    n_bars = -(-last_tick // bar_len)

    song = os.path.splitext(os.path.basename(args.midi_file))[0]
    out_dir = args.out_dir or os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", song)
    os.makedirs(out_dir, exist_ok=True)

    track_names, track_labels = [], []
    for t in tracks:
        nm = f"ch{t['channel'] + 1} {t['name']}".strip()
        track_names.append(nm)
        track_labels.append(label_bars(bar_fingerprints(t["notes"], bar_len, n_bars, grid)))

    sections = find_sections(track_labels, n_bars)

    # name sections: same signature = same section letter (S1, S2 ...)
    sig_names, sec_names = {}, []
    for s, e in sections:
        sig = section_signature(track_labels, s, e)
        if sig not in sig_names:
            sig_names[sig] = f"S{len(sig_names) + 1}"
        sec_names.append(sig_names[sig])

    # ----- report
    lines = []
    lines.append(f"LOOP FINDER REPORT  -  {song}")
    lines.append(f"{len(tracks)} tracks, {n_bars} bars (4/4), {tpb} ticks/beat, clips exported at {bpm} BPM")
    lines.append("")
    lines.append("TRACKS  (velocity range tells you if there is any dynamics to work with)")
    for t, nm, labs in zip(tracks, track_names, track_labels):
        vels = [n[3] for n in t["notes"]]
        pitches = [n[2] for n in t["notes"]]
        first = next((i for i, x in enumerate(labs) if x != "."), None)
        distinct = len({x for x in labs if x != "."})
        lines.append(f"  {nm:28s} notes {len(t['notes']):5d}   pitch {min(pitches)}-{max(pitches)}   "
                     f"velocity {min(vels)}-{max(vels)}   enters bar {first + 1 if first is not None else '-'}   "
                     f"{distinct} distinct bars")
    lines.append("")
    lines.append("BAR MAP PER TRACK  (letter = bar pattern, xN = repeated N times, '.' = silent)")
    for nm, labs in zip(track_names, track_labels):
        lines.append(f"  {nm}:")
        lines.append(f"      {compress(labs)}")
    lines.append("")
    lines.append("BEST LOOPS PER TRACK  (length in bars, pattern, how often it occurs)")
    for nm, labs in zip(track_names, track_labels):
        lines.append(f"  {nm}:")
        loops = find_loops(labs)
        shown = 0
        for L, phrase, count, starts in loops:
            if shown >= 4:
                break
            lines.append(f"      {L}-bar  {' '.join(phrase):20s} x{count:3d}   first at bar {starts[0] + 1}")
            shown += 1
        if not loops:
            lines.append("      (no repeats found)")
    lines.append("")
    lines.append("SECTIONS  (all 5 tracks together; same S-number = same material returning)")
    for (s, e), nm in zip(sections, sec_names):
        playing = [track_names[i].split(" ", 1)[1] if " " in track_names[i] else track_names[i]
                   for i, tl in enumerate(track_labels) if any(x != "." for x in tl[s:e])]
        lines.append(f"  bars {s + 1:4d}-{e:4d}  ({e - s:3d} bars)  {nm:4s} playing: {', '.join(playing)}")
    lines.append("")
    lines.append("LISTENING CLIPS  (first 8 bars of each distinct section, notes copied untouched)")
    done = set()
    for (s, e), nm in zip(sections, sec_names):
        if nm in done:
            continue
        done.add(nm)
        n = min(EXPORT_BARS, e - s)
        fname = f"{song}__{nm}_bars{s + 1}-{s + n}.mid"
        export_clip(tracks, midi, s, n, bar_len, bpm, os.path.join(out_dir, fname))
        lines.append(f"  {fname}")

    report = "\n".join(lines)
    with open(os.path.join(out_dir, f"{song}__loop_report.txt"), "w") as f:
        f.write(report)
    draw_map(track_names, track_labels, sections, sec_names,
             os.path.join(out_dir, f"{song}__bar_map.png"), f"{song}  -  bar map")
    print(report)
    print(f"\nSaved to: {out_dir}")


if __name__ == "__main__":
    main()
