"""
Chordominicon V2 - Spotify ID Lookup Tool
==========================================
Paste a Spotify track ID and this script will find the matching
record in your Chordominicon V2 file and display everything in it.

Usage:
    python chordominicon_lookup.py

Then enter the Spotify ID when prompted.
Or pass it as an argument:
    python chordominicon_lookup.py 4uLU6hMCjMI75M1A2tKUQC
"""

import sys
import os
import json
import csv
import re

# ──────────────────────────────────────────────
# CONFIGURATION — change this to your file path
# ──────────────────────────────────────────────
CHORDOMINICON_FILE = r"C:\Chordominicon\chordominicon_v2.csv"  # <-- SET YOUR PATH HERE

# Supported file formats: .csv, .json, .jsonl, .tsv, .txt
# The script will auto-detect the format from the extension.
# ──────────────────────────────────────────────


def find_file(configured_path):
    """Try the configured path, then common fallback locations."""
    candidates = [
        configured_path,
        os.path.join(os.path.expanduser("~"), "Downloads", "chordominicon_v2.csv"),
        os.path.join(os.path.expanduser("~"), "Documents", "chordominicon_v2.csv"),
        os.path.join(os.path.expanduser("~"), "Desktop", "chordominicon_v2.csv"),
        "chordominicon_v2.csv",  # same folder as script
        "chordominicon_v2.json",
        "chordominicon_v2.jsonl",
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def load_records_csv(filepath):
    """Load all records from a CSV or TSV file."""
    records = []
    delimiter = "\t" if filepath.endswith(".tsv") else ","
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter=delimiter)
        for row in reader:
            records.append(dict(row))
    return records


def load_records_json(filepath):
    """Load records from a JSON array file."""
    with open(filepath, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        # Maybe it's wrapped: {"songs": [...]}
        for v in data.values():
            if isinstance(v, list):
                return v
    return [data]


def load_records_jsonl(filepath):
    """Load records from a JSON Lines file (one JSON object per line)."""
    records = []
    with open(filepath, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return records


def load_records(filepath):
    """Auto-detect format and load all records."""
    ext = os.path.splitext(filepath)[1].lower()
    if ext in (".csv", ".tsv", ".txt"):
        return load_records_csv(filepath)
    elif ext == ".jsonl":
        return load_records_jsonl(filepath)
    elif ext == ".json":
        return load_records_json(filepath)
    else:
        # Try CSV first, then JSONL
        try:
            return load_records_csv(filepath)
        except Exception:
            return load_records_jsonl(filepath)


def clean_spotify_id(raw_id):
    """Strip URLs, whitespace, and extract bare Spotify track ID."""
    raw_id = raw_id.strip()
    # Handle full Spotify URLs
    # e.g. https://open.spotify.com/track/4uLU6hMCjMI75M1A2tKUQC
    match = re.search(r"spotify\.com/track/([A-Za-z0-9]+)", raw_id)
    if match:
        return match.group(1)
    # Handle spotify:track:ID URI format
    match = re.search(r"spotify:track:([A-Za-z0-9]+)", raw_id)
    if match:
        return match.group(1)
    # Assume it's already a bare ID
    return raw_id


def find_record(records, spotify_id):
    """Search all records for the Spotify ID across known field names."""
    spotify_id_clean = spotify_id.strip().lower()
    field_names = [
        "spotify_song_id", "spotify_track_id", "track_id",
        "id", "song_id", "spotify_id"
    ]
    for record in records:
        for field in field_names:
            val = record.get(field, "")
            if val and val.strip().lower() == spotify_id_clean:
                return record, field
    return None, None


def format_chord_preview(chords_str, max_len=300):
    """Show a readable preview of the chords field."""
    if not chords_str:
        return "(empty)"
    chords_str = chords_str.strip()
    if len(chords_str) <= max_len:
        return chords_str
    return chords_str[:max_len] + f"... [{len(chords_str) - max_len} more chars]"


def extract_sections(chords_str):
    """Pull out section tags from the chords field."""
    if not chords_str:
        return []
    tags = re.findall(r"<[^>]+>", chords_str)
    return list(dict.fromkeys(tags))  # deduplicated, order preserved


def print_record(record, matched_field):
    """Pretty-print everything found in the record."""
    print()
    print("=" * 60)
    print("  CHORDOMINICON V2 — RECORD FOUND")
    print("=" * 60)

    # ── Priority fields (show first if present) ──
    priority = [
        "spotify_song_id", "spotify_track_id", "track_id",
        "artist_id", "spotify_artist_id",
        "main_genre", "rock_genre", "sub_genre", "genres",
        "decade", "release_date",
    ]

    shown = set()

    print("\n── IDENTIFIERS & METADATA ──")
    for key in priority:
        val = record.get(key)
        if val and str(val).strip():
            tag = " ← matched here" if key == matched_field else ""
            print(f"  {key:<22}: {val}{tag}")
            shown.add(key)

    # ── Chords field — special treatment ──
    chords = record.get("chords", "")
    if chords and chords.strip():
        shown.add("chords")
        sections = extract_sections(chords)
        print("\n── CHORDS ──")
        print(f"  Total length : {len(chords)} characters")
        if sections:
            print(f"  Sections found: {', '.join(sections)}")
        else:
            print("  Sections found: (none — treat as single loop)")
        print(f"\n  Full chord string:")
        print(f"  {format_chord_preview(chords, max_len=500)}")

    # ── Any remaining fields not yet shown ──
    remaining = {k: v for k, v in record.items()
                 if k not in shown and k != "chords" and str(v).strip()}
    if remaining:
        print("\n── OTHER FIELDS ──")
        for key, val in remaining.items():
            print(f"  {key:<22}: {val}")

    print()
    print("=" * 60)
    print("  Ready to paste into Remix Generator ↑")
    print("=" * 60)
    print()


def print_record_raw(record):
    """Also dump raw dict for copy-paste into the remix generator."""
    print("\n── RAW RECORD (copy-paste ready) ──")
    for k, v in record.items():
        print(f"{k}: {v}")
    print()


def main():
    # ── Get the file ──
    filepath = find_file(CHORDOMINICON_FILE)
    if not filepath:
        print("\n❌  Could not find Chordominicon V2 file.")
        print(f"   Looked for: {CHORDOMINICON_FILE}")
        print("   Also checked Downloads, Documents, Desktop, and current folder.")
        print("\n   → Edit CHORDOMINICON_FILE at the top of this script to set your path.")
        sys.exit(1)

    print(f"\n📂  File: {filepath}")
    print("   Loading records...", end="", flush=True)

    try:
        records = load_records(filepath)
    except Exception as e:
        print(f"\n❌  Failed to load file: {e}")
        sys.exit(1)

    print(f" {len(records):,} records loaded.")

    # ── Get the Spotify ID ──
    if len(sys.argv) > 1:
        raw_input = " ".join(sys.argv[1:])
    else:
        print()
        raw_input = input("🎵  Paste Spotify track ID (or URL): ").strip()

    if not raw_input:
        print("No ID entered. Exiting.")
        sys.exit(0)

    spotify_id = clean_spotify_id(raw_input)
    print(f"\n🔍  Searching for: {spotify_id}")

    # ── Search ──
    record, matched_field = find_record(records, spotify_id)

    if record is None:
        print(f"\n❌  No record found for Spotify ID: {spotify_id}")
        print("   Check that:")
        print("   1. The ID is correct (copy from Spotify → Share → Copy Song Link)")
        print("   2. Your Chordominicon V2 file contains this track")
        print("   3. The field name in your file matches a known ID field")
        print(f"\n   Known ID fields searched: spotify_song_id, spotify_track_id,")
        print(f"   track_id, id, song_id, spotify_id")
        sys.exit(1)

    # ── Display ──
    print_record(record, matched_field)

    # Ask if they want raw dump too
    try:
        show_raw = input("Show raw record for copy-paste? (y/n): ").strip().lower()
        if show_raw == "y":
            print_record_raw(record)
    except (EOFError, KeyboardInterrupt):
        pass


if __name__ == "__main__":
    main()
