#!/usr/bin/env python3
"""
MIDI Library Reorganizer
========================
Reorganizes the Midi Files folder into a clean, stage-based structure:

  _Scripts/              - Python scripts
  _Workbench/            - Active song files (loose .mid from root)
  _Generated/            - Eurorack/script-generated files (sq*, sp*, for*, etc.)
  1_Originals/
      Type1_ByArtist/    - Artist-organized Type 1 library (was: Type1/)
      Type0/             - Raw Type 0 source files
      Unsorted/          - Bulk collections merged
  2_Processed_5Tracks/
      From_Type1/        - 5-track filtered Type 1 (was: Type1_Top5/)
      From_Type0/        - Type 0 converted to Type 1, 5 tracks (was: Type0_Converted/)
  3_BPM_Sorted/          - BPM-organized pipeline results (was: Type 1/ with space)
  Favorites/             - Merged favorites

SAFETY:
  - This script MOVES files, it does NOT delete anything.
  - Run in DRY_RUN = True mode first to preview all moves without changing anything.
  - Set DRY_RUN = False to actually execute the moves.
"""

import os
import shutil
from pathlib import Path

# ─── CONFIGURATION ────────────────────────────────────────────────────────────

# Set to True to preview moves without making any changes
DRY_RUN = False

# Root of your Midi Files folder (auto-detected as the folder this script lives in's parent)
ROOT = Path(__file__).parent.parent

# Known generated file prefixes (Eurorack/script output)
GENERATED_PREFIXES = ("sq", "sp", "for", "spr", "edited generated")

# ─── HELPERS ──────────────────────────────────────────────────────────────────

move_count = 0
skip_count = 0
error_count = 0

def move(src: Path, dst: Path):
    """Move a file or directory, creating destination parent dirs as needed."""
    global move_count, skip_count, error_count

    if not src.exists():
        print(f"  [SKIP] Source not found: {src.relative_to(ROOT)}")
        skip_count += 1
        return

    if dst.exists():
        print(f"  [SKIP] Destination already exists: {dst.relative_to(ROOT)}")
        skip_count += 1
        return

    print(f"  {'[DRY RUN] ' if DRY_RUN else ''}MOVE: {src.relative_to(ROOT)}")
    print(f"         → {dst.relative_to(ROOT)}")

    if not DRY_RUN:
        try:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
            move_count += 1
        except Exception as e:
            print(f"  [ERROR] {e}")
            error_count += 1
    else:
        move_count += 1


def move_dir_contents(src_dir: Path, dst_dir: Path):
    """Move all items inside src_dir into dst_dir (not the folder itself)."""
    if not src_dir.exists():
        print(f"  [SKIP] Source folder not found: {src_dir.relative_to(ROOT)}")
        return

    for item in src_dir.iterdir():
        move(item, dst_dir / item.name)


def ensure(path: Path):
    """Create a directory if it doesn't exist (unless dry run)."""
    if not DRY_RUN:
        path.mkdir(parents=True, exist_ok=True)

# ─── MAIN ─────────────────────────────────────────────────────────────────────

def main():
    print("=" * 70)
    print("MIDI LIBRARY REORGANIZER")
    print(f"Root: {ROOT}")
    print(f"Mode: {'DRY RUN (no files will be moved)' if DRY_RUN else 'LIVE (files will be moved!)'}")
    print("=" * 70)

    # ── Define destination folders ──────────────────────────────────────────
    scripts_dir         = ROOT / "_Scripts"
    workbench_dir       = ROOT / "_Workbench"
    generated_dir       = ROOT / "_Generated"
    originals_dir       = ROOT / "1_Originals"
    orig_artist_dir     = originals_dir / "Type1_ByArtist"
    orig_type0_dir      = originals_dir / "Type0"
    orig_unsorted_dir   = originals_dir / "Unsorted"
    processed_dir       = ROOT / "2_Processed_5Tracks"
    proc_type1_dir      = processed_dir / "From_Type1"
    proc_type0_dir      = processed_dir / "From_Type0"
    bpm_dir             = ROOT / "3_BPM_Sorted"
    favorites_dir       = ROOT / "Favorites"

    # ── 1. Move Python scripts to _Scripts/ ─────────────────────────────────
    print("\n[1/8] Moving Python scripts to _Scripts/")
    for f in ROOT.glob("*.py"):
        if f.name != Path(__file__).name:  # Don't move this script itself yet
            move(f, scripts_dir / f.name)

    # ── 2. Sort loose .mid files in root ────────────────────────────────────
    print("\n[2/8] Sorting loose .mid files from root")
    for f in ROOT.glob("*.mid"):
        name_lower = f.name.lower()
        is_generated = any(name_lower.startswith(p) for p in GENERATED_PREFIXES)
        if is_generated:
            move(f, generated_dir / f.name)
        else:
            move(f, workbench_dir / f.name)

    # ── 3. Move Type1/ (by-artist) to 1_Originals/Type1_ByArtist/ ──────────
    print("\n[3/8] Moving Type1/ (by artist) → 1_Originals/Type1_ByArtist/")
    type1_src = ROOT / "Type1"
    if type1_src.exists():
        move(type1_src, orig_artist_dir)

    # ── 4. Move Type0/ to 1_Originals/Type0/ ────────────────────────────────
    print("\n[4/8] Moving Type0/ → 1_Originals/Type0/")
    type0_src = ROOT / "Type0"
    if type0_src.exists():
        move(type0_src, orig_type0_dir)

    # ── 5. Consolidate bulk collections into 1_Originals/Unsorted/ ──────────
    print("\n[5/8] Consolidating bulk collections → 1_Originals/Unsorted/")
    bulk_folders = ["Much More Midi", "Even More Midi", "More Midi Files"]
    for folder_name in bulk_folders:
        src = ROOT / folder_name
        if src.exists():
            # Move entire folder as a subfolder of Unsorted (preserves any substructure)
            move(src, orig_unsorted_dir / folder_name)

    # ── 6. Move Type1_Top5/ to 2_Processed_5Tracks/From_Type1/ ─────────────
    print("\n[6/8] Moving Type1_Top5/ → 2_Processed_5Tracks/From_Type1/")
    top5_src = ROOT / "Type1_Top5"
    if top5_src.exists():
        move(top5_src, proc_type1_dir)

    # ── 7. Move Type0_Converted/ to 2_Processed_5Tracks/From_Type0/ ─────────
    print("\n[7/8] Moving Type0_Converted/ → 2_Processed_5Tracks/From_Type0/")
    conv_src = ROOT / "Type0_Converted"
    if conv_src.exists():
        move(conv_src, proc_type0_dir)

    # ── 8. Move "Type 1" (with space, BPM-sorted) to 3_BPM_Sorted/ ──────────
    print("\n[8/8] Moving 'Type 1/' (BPM-sorted) → 3_BPM_Sorted/")
    bpm_src = ROOT / "Type 1"
    if bpm_src.exists():
        # Move contents (not the folder itself) into 3_BPM_Sorted/
        # so the BPM subfolders land directly inside 3_BPM_Sorted/
        move_dir_contents(bpm_src, bpm_dir)

    # ── Merge root Favorites with any existing Favorites ────────────────────
    # (Favorites/ at root stays as-is; any Favorites inside Type 1/ were moved above)

    # ── Summary ─────────────────────────────────────────────────────────────
    print("\n" + "=" * 70)
    print("SUMMARY")
    print(f"  Moves planned/executed : {move_count}")
    print(f"  Skipped (already exist): {skip_count}")
    print(f"  Errors                 : {error_count}")
    if DRY_RUN:
        print("\n  *** DRY RUN COMPLETE — no files were moved ***")
        print("  To actually reorganize, set DRY_RUN = False at the top of this script.")
    else:
        print("\n  ✅ Reorganization complete!")
    print("=" * 70)

    # ── Move this script itself to _Scripts/ at the very end ────────────────
    if not DRY_RUN:
        this_script = Path(__file__)
        dst = scripts_dir / this_script.name
        if not dst.exists():
            scripts_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(this_script), str(dst))
            print(f"\nMoved this script to: {dst.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
