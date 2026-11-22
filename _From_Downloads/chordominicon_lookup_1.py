"""
Chordominicon V2 - Spotify ID Lookup Tool
==========================================
Drop a Spotify track ID in the SPOTIFY_ID box below and run the script.
It will find the matching record and display everything in it.

HOW TO USE:
  1. Copy a Spotify track ID (or full Spotify URL)
  2. Paste it between the quotes next to SPOTIFY_ID below
  3. Run:  python chordominicon_lookup.py

  OR run without changing the script and type/paste the ID when prompted.
"""

# ══════════════════════════════════════════════════════════════
#  PASTE YOUR SPOTIFY ID HERE  ↓↓↓
# ══════════════════════════════════════════════════════════════

SPOTIFY_ID = "3aP1BuaScFyqfqST2KB3VN"   # <-- PUT THE ID BETWEEN THESE QUOTES
                  # Example:  SPOTIFY_ID = "4uLU6hMCjMI75M1A2tKUQC"
                  # Or a URL: SPOTIFY_ID = "https://open.spotify.com/track/4uLU6hMCjMI75M1A2tKUQC"

# ══════════════════════════════════════════════════════════════
#  YOUR CHORDOMINICON V2 FILE PATH  (already set — do not change)
# ══════════════════════════════════════════════════════════════

CHORDOMINICON_FILE = "/Users/danoconnor/Desktop/MIDI Library/Python/chordonomicon_v2.csv"

# ══════════════════════════════════════════════════════════════


import sys
import os
import csv
import re


def clean_spotify_id(raw_id):
    """Strip URLs and whitespace, return bare Spotify track ID."""
    raw_id = raw_id.strip()
    # Full URL: https://open.spotify.com/track/4uLU6hMCjMI75M1A2tKUQC?si=...
    match = re.search(r"spotify\.com/track/([A-Za-z0-9]+)", raw_id)
    if match:
        return match.group(1)
    # URI: spotify:track:4uLU6hMCjMI75M1A2tKUQC
    match = re.search(r"spotify:track:([A-Za-z0-9]+)", raw_id)
    if match:
        return match.group(1)
    # Already a bare ID
    return raw_id


def load_csv(filepath):
    """Load all rows from the CSV into a list of dicts."""
    records = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(dict(row))
    return records


def find_record(records, spotify_id):
    """Search every record for the Spotify ID across all known field names."""
    target = spotify_id.strip().lower()
    id_fields = [
        "spotify_song_id",
        "spotify_track_id",
        "track_id",
        "id",
        "song_id",
        "spotify_id",
    ]
    for record in records:
        for field in id_fields:
            val = record.get(field, "")
            if val and val.strip().lower() == target:
                return record, field
    return None, None


def extract_sections(chords_str):
    """Pull section tags out of the chords field."""
    tags = re.findall(r"<[^>]+>", chords_str or "")
    return list(dict.fromkeys(tags))


def chord_preview(chords_str, max_len=500):
    """Return a readable preview — truncate if very long."""
    if not chords_str:
        return "(empty)"
    chords_str = chords_str.strip()
    if len(chords_str) <= max_len:
        return chords_str
    return chords_str[:max_len] + f"\n  ... [{len(chords_str) - max_len} more characters]"


def print_record(record, matched_field):
    """Print everything found in the record in a clean layout."""
    print()
    print("╔" + "═" * 58 + "╗")
    print("║   CHORDOMINICON V2 — RECORD FOUND" + " " * 23 + "║")
    print("╚" + "═" * 58 + "╝")

    shown = set()

    # ── Identifiers ──
    id_fields = ["spotify_song_id", "spotify_track_id", "track_id",
                 "id", "song_id", "artist_id", "spotify_artist_id"]
    id_lines = []
    for key in id_fields:
        val = record.get(key, "").strip()
        if val:
            tag = "  ← matched on this field" if key == matched_field else ""
            id_lines.append(f"  {key:<22}: {val}{tag}")
            shown.add(key)

    if id_lines:
        print("\n── IDENTIFIERS ──")
        for line in id_lines:
            print(line)

    # ── Genre & Era ──
    meta_fields = ["main_genre", "rock_genre", "sub_genre", "genres",
                   "decade", "release_date"]
    meta_lines = []
    for key in meta_fields:
        val = record.get(key, "").strip()
        if val:
            meta_lines.append(f"  {key:<22}: {val}")
            shown.add(key)

    if meta_lines:
        print("\n── GENRE & ERA ──")
        for line in meta_lines:
            print(line)

    # ── Chords ──
    chords = record.get("chords", "").strip()
    shown.add("chords")
    print("\n── CHORDS ──")
    if chords:
        sections = extract_sections(chords)
        print(f"  Length         : {len(chords)} characters")
        if sections:
            print(f"  Sections found : {', '.join(sections)}")
        else:
            print("  Sections found : (none — treat as single loop)")
        print()
        print(f"  {chord_preview(chords)}")
    else:
        print("  (no chords field found in this record)")

    # ── Any remaining fields ──
    other = {k: v for k, v in record.items()
             if k not in shown and str(v).strip()}
    if other:
        print("\n── OTHER FIELDS ──")
        for k, v in other.items():
            print(f"  {k:<22}: {v}")

    print()
    print("─" * 60)
    print("  ✓  Copy everything above and paste into the Remix Generator")
    print("─" * 60)
    print()


def print_raw(record):
    """Dump every field as key: value for easy copy-paste."""
    print("\n── RAW DUMP (copy-paste ready) ──\n")
    for k, v in record.items():
        if str(v).strip():
            print(f"{k}: {v}")
    print()


def main():
    # ── Resolve the file ──
    if not os.path.isfile(CHORDOMINICON_FILE):
        print(f"\n❌  File not found: {CHORDOMINICON_FILE}")
        print("   Check the CHORDOMINICON_FILE path at the top of this script.")
        sys.exit(1)

    print(f"\n📂  File : {CHORDOMINICON_FILE}")
    print("   Loading... ", end="", flush=True)
    records = load_csv(CHORDOMINICON_FILE)
    print(f"{len(records):,} records loaded.")

    # ── Get the Spotify ID ──
    # Priority: hardcoded in script → command line argument → interactive prompt
    raw_id = SPOTIFY_ID.strip()

    if not raw_id and len(sys.argv) > 1:
        raw_id = " ".join(sys.argv[1:]).strip()

    if not raw_id:
        print()
        print("┌─────────────────────────────────────────────────────┐")
        print("│  Paste a Spotify track ID or URL and press Enter:   │")
        print("└─────────────────────────────────────────────────────┘")
        raw_id = input("  → ").strip()

    if not raw_id:
        print("No ID provided. Exiting.")
        sys.exit(0)

    spotify_id = clean_spotify_id(raw_id)
    print(f"\n🔍  Looking up : {spotify_id}")

    # ── Search ──
    record, matched_field = find_record(records, spotify_id)

    if record is None:
        print(f"\n❌  No record found for: {spotify_id}")
        print()
        print("   Things to check:")
        print("   1. Is the ID correct?")
        print("      → In Spotify: right-click song → Share → Copy Song Link")
        print("      → The ID is the part after /track/ in the URL")
        print("   2. Is that track in your Chordominicon V2 file?")
        print("   3. Does your CSV have a column called spotify_song_id?")
        print()
        if records:
            print(f"   Columns in your file: {', '.join(records[0].keys())}")
        sys.exit(1)

    # ── Display ──
    print_record(record, matched_field)

    # ── Offer raw dump ──
    try:
        answer = input("Show raw field dump for copy-paste? (y / n): ").strip().lower()
        if answer == "y":
            print_raw(record)
    except (EOFError, KeyboardInterrupt):
        pass


if __name__ == "__main__":
    main()
