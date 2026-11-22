#!/usr/bin/env python3
"""
MIDI Smart Rename & Duplicate Analyzer
=======================================
Scans .mid files, reads the actual MIDI data, and renames each file to
include what's really inside it:

  bluemonday.mid             →  bluemonday_Type1_16trk.mid
  sqrp6.mid  (E, G#, B)     →  sqrp6_Type0_1trk_EGsB.mid
  spp3.mid   (C,F,G,A,A#)   →  spp3_Type0_1trk_CFGAAs.mid

Suffix format:  _Type{0|1|2}_{N}trk[_NOTES]
  - Type  : MIDI file type (0, 1, or 2)
  - N     : number of tracks
  - NOTES : actual note letters used, e.g. CEG or AsCsF
            only added when ≤ 6 unique pitch classes are found
            (your chord/scale-forced files use 3-5; normal songs use 10-12)

Note name key:  C  Cs  D  Ds  E  F  Fs  G  Gs  A  As  B
                (s = sharp,  e.g. Cs = C#,  Gs = G#)

DUPLICATE HANDLING:
  Files sharing the same base name are shown side-by-side with their
  full MIDI profile so you can decide what to keep. Nothing is deleted.

USAGE:
  - Set SCAN_FOLDER to limit scope (defaults to whole library)
  - DRY_RUN = False  →  renames happen immediately
  - DRY_RUN = True   →  preview only, nothing changes

REQUIRES:  pip install mido --break-system-packages
"""

import re
import sys
from pathlib import Path
from collections import defaultdict

try:
    import mido
except ImportError:
    print("ERROR: mido not installed.  Run:  pip install mido --break-system-packages")
    sys.exit(1)

# ─── CONFIGURATION ────────────────────────────────────────────────────────────

DRY_RUN = False      # False = rename for real,  True = preview only

ROOT        = Path(__file__).parent.parent
SCAN_FOLDER = ROOT   # change to e.g. ROOT / "2_Processed_5Tracks" to limit scope

# Files with this many unique pitch classes or fewer get the note-name suffix.
# Your generated/chord-forced files use 3-5; full songs use 10-12.
NOTE_TAG_THRESHOLD = 6

# Folders to skip entirely
SKIP_DIRS = {"_Scripts"}

# ─── NOTE NAMING ──────────────────────────────────────────────────────────────

# Pitch class 0–11 → short name  (s = sharp)
NOTE_NAMES = {
    0:  "C",
    1:  "Cs",
    2:  "D",
    3:  "Ds",
    4:  "E",
    5:  "F",
    6:  "Fs",
    7:  "G",
    8:  "Gs",
    9:  "A",
    10: "As",
    11: "B",
}

def pitch_classes_to_tag(pitch_classes: set) -> str:
    """Turn a set of pitch class ints into a compact note string, e.g. 'CEGs'."""
    return "".join(NOTE_NAMES[pc] for pc in sorted(pitch_classes))

# ─── SUFFIX PATTERN ───────────────────────────────────────────────────────────

# Strips any suffix this script may have added on a previous run.
# Matches both old format (_Type1_16trk_EGsB) and new short format (_116EGsB)
SUFFIX_PATTERN = re.compile(
    r'(_Type[012]_\d+trk(_[A-Gs]+)?|_[012]\d+([A-G]s?)*)$'
)

# ─── MIDI ANALYSIS ────────────────────────────────────────────────────────────

def analyze_midi(path: Path) -> dict | None:
    """
    Returns dict with: midi_type, track_count, pitch_classes (set), note_tag (str|None)
    Returns dict with 'error' key on failure.
    """
    try:
        mid = mido.MidiFile(path)
        pitch_classes = set()
        for track in mid.tracks:
            for msg in track:
                if msg.type == "note_on" and msg.velocity > 0:
                    pitch_classes.add(msg.note % 12)

        use_note_tag = 0 < len(pitch_classes) <= NOTE_TAG_THRESHOLD
        return {
            "midi_type":     mid.type,
            "track_count":   len(mid.tracks),
            "pitch_classes": pitch_classes,
            "note_tag":      pitch_classes_to_tag(pitch_classes) if use_note_tag else None,
        }
    except Exception as exc:
        return {"error": str(exc)}


def build_new_stem(original_stem: str, info: dict) -> str:
    """Return the new filename stem with type / track / note-tag appended.
    Format:  name_116       (type 1, 16 tracks)
             name_01EGsB    (type 0, 1 track, notes E G# B)
    """
    clean = SUFFIX_PATTERN.sub("", original_stem)
    suffix = f"_{info['midi_type']}{info['track_count']}"
    if info.get("note_tag"):
        suffix += info["note_tag"]
    return clean + suffix


# ─── MAIN ─────────────────────────────────────────────────────────────────────

def main():
    print("=" * 72)
    print("MIDI SMART RENAME & DUPLICATE ANALYZER")
    print(f"Scanning : {SCAN_FOLDER}")
    print(f"Mode     : {'DRY RUN — nothing will be renamed' if DRY_RUN else 'LIVE — files will be renamed'}")
    print(f"Note tag threshold: ≤ {NOTE_TAG_THRESHOLD} pitch classes")
    print("=" * 72)

    # ── Collect ─────────────────────────────────────────────────────────────
    all_midi = [
        p for p in SCAN_FOLDER.rglob("*.mid")
        if not any(skip in p.parts for skip in SKIP_DIRS)
    ]
    total = len(all_midi)
    print(f"\nFound {total:,} .mid files — analyzing (this may take a few minutes)...\n")

    rename_plan  = []   # (src, dst, info)
    already_ok   = []
    errors       = []

    for i, path in enumerate(all_midi, 1):
        # Progress every 250 files
        if i % 250 == 0 or i == total:
            pct = i / total * 100
            print(f"  [{i:,}/{total:,}  {pct:.1f}%]  last: {path.name[:50]}", end="\r")

        info = analyze_midi(path)
        if not info or "error" in info:
            errors.append((path, info.get("error", "parse failed") if info else "parse failed"))
            continue

        new_stem = build_new_stem(path.stem, info)
        new_path = path.with_name(new_stem + path.suffix)

        if new_path == path:
            already_ok.append(path)
        else:
            rename_plan.append((path, new_path, info))

    print(f"\n  Done analyzing {total:,} files.{' ' * 40}")

    # ── Rename plan summary ─────────────────────────────────────────────────
    print(f"\n{'─'*72}")
    print(f"RENAME PLAN  |  {len(rename_plan):,} to rename  |  "
          f"{len(already_ok):,} already correct  |  {len(errors):,} errors")
    print(f"{'─'*72}")

    # Show up to 300 examples grouped by folder
    by_folder = defaultdict(list)
    for src, dst, info in rename_plan:
        by_folder[src.parent].append((src, dst, info))

    shown = 0
    for folder in sorted(by_folder):
        rel = folder.relative_to(ROOT)
        print(f"\n  📁 {rel}/")
        for src, dst, info in by_folder[folder]:
            tag_note = f"  ← notes: {info['note_tag']}" if info.get("note_tag") else ""
            print(f"    {src.name}")
            print(f"      → {dst.name}{tag_note}")
            shown += 1
            if shown >= 300:
                break
        if shown >= 300:
            print(f"\n  ... and {len(rename_plan) - shown:,} more (first 300 shown)")
            break

    # ── Duplicate analysis ──────────────────────────────────────────────────
    print(f"\n{'─'*72}")
    print("DUPLICATE ANALYSIS  (same base name, different MIDI profiles)")
    print(f"{'─'*72}")

    base_groups: dict[str, list] = defaultdict(list)
    for src, dst, info in rename_plan:
        base = SUFFIX_PATTERN.sub("", dst.stem)
        base_groups[base].append((dst, info, src))
    for path in already_ok:
        base = SUFFIX_PATTERN.sub("", path.stem)
        info = analyze_midi(path)
        if info and "error" not in info:
            base_groups[base].append((path, info, path))

    dupes_found = true_dupes = 0
    for base, entries in sorted(base_groups.items()):
        if len(entries) < 2:
            continue
        dupes_found += 1
        names = [e[0].name for e in entries]
        is_true = len(names) != len(set(names))
        if is_true:
            true_dupes += 1
        flag = "  ⚠️  TRUE DUPLICATE" if is_true else "  ✅ different profiles"
        print(f"\n  {base}{flag}")
        for new_path, info, orig in entries:
            note_info = f", notes: {info['note_tag']}" if info.get("note_tag") else ""
            print(f"    • {new_path.name}")
            print(f"      @ {orig.relative_to(ROOT)}")
            print(f"      Type {info['midi_type']}, {info['track_count']} tracks"
                  f", {len(info['pitch_classes'])} pitch classes{note_info}")

    if dupes_found == 0:
        print("\n  No shared base names found.")
    else:
        print(f"\n  {dupes_found} base names have multiple versions, "
              f"{true_dupes} are true duplicates (identical profile).")

    # ── Errors ──────────────────────────────────────────────────────────────
    if errors:
        print(f"\n{'─'*72}")
        print(f"PARSE ERRORS ({len(errors)})")
        for path, err in errors[:20]:
            print(f"  {path.relative_to(ROOT)}:  {err}")
        if len(errors) > 20:
            print(f"  ... and {len(errors)-20} more")

    # ── Execute ─────────────────────────────────────────────────────────────
    if not DRY_RUN and rename_plan:
        print(f"\n{'─'*72}")
        print(f"RENAMING {len(rename_plan):,} FILES...")
        renamed = rename_errors = 0
        for i, (src, dst, _) in enumerate(rename_plan, 1):
            if i % 500 == 0 or i == len(rename_plan):
                print(f"  {i:,}/{len(rename_plan):,}", end="\r")
            try:
                if dst.exists():
                    continue          # skip if target already there
                src.rename(dst)
                renamed += 1
            except Exception as exc:
                print(f"\n  [ERROR] {src.name}: {exc}")
                rename_errors += 1
        print(f"\n  Done — {renamed:,} renamed, {rename_errors} errors.")

    # ── Footer ──────────────────────────────────────────────────────────────
    print(f"\n{'='*72}")
    if DRY_RUN:
        print("DRY RUN COMPLETE — set DRY_RUN = False to rename for real.")
    else:
        print("COMPLETE.")
    print(f"{'='*72}\n")


if __name__ == "__main__":
    main()
