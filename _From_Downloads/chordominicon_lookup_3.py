"""
Chordominicon V2 - Spotify ID Lookup Tool
==========================================
Finds the record and dumps every single field. No filtering, no categories.

HOW TO USE:
  1. Paste your Spotify track ID between the quotes on SPOTIFY_ID below
  2. Run:  python chordominicon_lookup.py
  OR leave SPOTIFY_ID empty and paste the ID when prompted.
"""

# ══════════════════════════════════════════════════════════════
#  PASTE YOUR SPOTIFY ID HERE  ↓↓↓
# ══════════════════════════════════════════════════════════════

SPOTIFY_ID = "2ekjTXgjxbWwBX5lTAj4DU"   # <-- PUT THE ID BETWEEN THESE QUOTES
                  # Example:  SPOTIFY_ID = "4uLU6hMCjMI75M1A2tKUQC"

# ══════════════════════════════════════════════════════════════
#  FILE PATH  (do not change)
# ══════════════════════════════════════════════════════════════

CHORDOMINICON_FILE = "/Users/danoconnor/Desktop/MIDI Library/Python/chordonomicon_v2.csv"

# ══════════════════════════════════════════════════════════════


import sys
import os
import csv
import re


def clean_spotify_id(raw_id):
    raw_id = raw_id.strip()
    match = re.search(r"spotify\.com/track/([A-Za-z0-9]+)", raw_id)
    if match:
        return match.group(1)
    match = re.search(r"spotify:track:([A-Za-z0-9]+)", raw_id)
    if match:
        return match.group(1)
    return raw_id


def load_csv(filepath):
    records = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(dict(row))
    return records


def find_record(records, spotify_id):
    target = spotify_id.strip().lower()
    id_fields = [
        "spotify_song_id", "spotify_track_id", "track_id",
        "id", "song_id", "spotify_id",
    ]
    for record in records:
        for field in id_fields:
            val = record.get(field, "")
            if val and val.strip().lower() == target:
                return record
    return None


def main():
    if not os.path.isfile(CHORDOMINICON_FILE):
        print(f"\n❌  File not found: {CHORDOMINICON_FILE}")
        sys.exit(1)

    print(f"\n📂  {CHORDOMINICON_FILE}")
    print("    Loading... ", end="", flush=True)
    records = load_csv(CHORDOMINICON_FILE)
    print(f"{len(records):,} records loaded.")

    raw_id = SPOTIFY_ID.strip()
    if not raw_id and len(sys.argv) > 1:
        raw_id = " ".join(sys.argv[1:]).strip()
    if not raw_id:
        print()
        print("  Paste Spotify track ID or URL and press Enter:")
        raw_id = input("  → ").strip()
    if not raw_id:
        print("No ID provided. Exiting.")
        sys.exit(0)

    spotify_id = clean_spotify_id(raw_id)
    print(f"\n🔍  Looking up: {spotify_id}\n")

    record = find_record(records, spotify_id)

    if record is None:
        print(f"❌  No record found for: {spotify_id}")
        print()
        print("   • Right-click song in Spotify → Share → Copy Song Link")
        print("   • The ID is the string after /track/ in the URL")
        print()
        if records:
            print(f"   Columns in your file: {', '.join(records[0].keys())}")
        sys.exit(1)

    # ── Dump everything ──
    print("═" * 60)
    print("  ALL FIELDS FOR THIS RECORD")
    print("═" * 60)
    print()

    for key, val in record.items():
        val = str(val).strip()
        if val:
            print(f"{key}:")
            print(f"  {val}")
            print()

    print("═" * 60)
    print(f"  {len([v for v in record.values() if str(v).strip()])} fields shown")
    print("═" * 60)
    print()


if __name__ == "__main__":
    main()
