"""
enrich_chordonomicon.py
-----------------------
Processes 100 rows at a time from chordonomicon_v2.csv.
Each time you run it, it finds the next 100 rows that need
Spotify lookups, resolves them, and saves the enriched CSV.

Run it once, check the results, run it again for the next 100.

INSTALL (run once in Terminal):
    pip install requests pandas
"""

import requests
import pandas as pd
import base64
import time
import os
import json
import shutil

# ─────────────────────────────────────────────────────────────
#  SETTINGS
# ─────────────────────────────────────────────────────────────
import spotify_keys  # keys live in spotify_keys.py (not on GitHub)
SPOTIFY_CLIENT_ID     = spotify_keys.SPOTIFY_CLIENT_ID
SPOTIFY_CLIENT_SECRET = spotify_keys.SPOTIFY_CLIENT_SECRET

CSV_PATH      = "/Users/danoconnor/Desktop/MIDI Library/Python/chordonomicon_v2.csv"
ENRICHED_PATH = "/Users/danoconnor/Desktop/MIDI Library/Python/chordonomicon_v2_enriched.csv"
PROGRESS_PATH = "/Users/danoconnor/Desktop/MIDI Library/Python/enrich_progress.json"

BATCH_SIZE = 5000  # rows to process each run
# ─────────────────────────────────────────────────────────────

import re
SPOTIFY_ID_RE = re.compile(r'^[A-Za-z0-9]{22}$')

def is_spotify_id(val):
    if pd.isna(val): return False
    return bool(SPOTIFY_ID_RE.match(str(val).strip()))

def is_blank(val):
    return pd.isna(val) or str(val).strip() == ""

# ── Token ─────────────────────────────────────────────────────

def get_token():
    creds = base64.b64encode(
        f"{SPOTIFY_CLIENT_ID}:{SPOTIFY_CLIENT_SECRET}".encode()
    ).decode()
    r = requests.post(
        "https://accounts.spotify.com/api/token",
        headers={"Authorization": f"Basic {creds}"},
        data={"grant_type": "client_credentials"}
    )
    if r.status_code != 200:
        raise Exception(f"Spotify auth failed: {r.status_code} {r.text}")
    return r.json()["access_token"]

# ── Spotify lookup ────────────────────────────────────────────

def spotify_get(url, token, params=None):
    while True:
        r = requests.get(
            url,
            headers={"Authorization": f"Bearer {token}"},
            params=params
        )
        if r.status_code == 429:
            wait = int(r.headers.get("Retry-After", 5))
            print(f"  Rate limited — waiting {wait}s...")
            time.sleep(wait)
            continue
        return r

def lookup_track(track_id, token):
    r = spotify_get(f"https://api.spotify.com/v1/tracks/{track_id}", token)
    if r.status_code != 200:
        return None
    d = r.json()
    return {
        "song_name":   d["name"],
        "artist_name": ", ".join(a["name"] for a in d["artists"])
    }

def lookup_artist(artist_id, token):
    r = spotify_get(f"https://api.spotify.com/v1/artists/{artist_id}", token)
    if r.status_code != 200:
        return None
    return r.json()["name"]

# ── Progress ──────────────────────────────────────────────────

def load_progress():
    if os.path.exists(PROGRESS_PATH):
        with open(PROGRESS_PATH) as f:
            return json.load(f)
    return {"last_row": 0}

def save_progress(data):
    with open(PROGRESS_PATH, "w") as f:
        json.dump(data, f, indent=2)

# ── Main ──────────────────────────────────────────────────────

def main():
    # Load original CSV
    print(f"Loading CSV...")
    df_orig = pd.read_csv(CSV_PATH, low_memory=False)
    total_rows = len(df_orig)
    print(f"  {total_rows:,} total rows\n")

    # Load enriched CSV if it exists, otherwise start from original
    if os.path.exists(ENRICHED_PATH):
        df = pd.read_csv(ENRICHED_PATH, low_memory=False)
        print(f"Loaded existing enriched CSV ({len(df):,} rows)")
    else:
        df = df_orig.copy()
        # Add name columns if not present
        if "song_name" not in df.columns:
            df.insert(df.columns.get_loc("spotify_song_id") + 1, "song_name", "")
        if "artist_name" not in df.columns:
            df.insert(df.columns.get_loc("spotify_artist_id") + 1, "artist_name", "")
        print("Starting fresh enriched CSV")

    # Load progress
    progress = load_progress()
    start_row = progress["last_row"]
    print(f"Resuming from row {start_row:,}\n")

    if start_row >= total_rows:
        print("All rows already processed!")
        return

    # Get next batch of rows that have IDs to look up
    token = get_token()
    print(f"Spotify token acquired.\n")

    processed  = 0
    songs_found   = 0
    artists_found = 0
    current_row   = start_row

    print(f"Processing up to {BATCH_SIZE} rows starting at row {start_row}...\n")

    while processed < BATCH_SIZE and current_row < total_rows:
        row = df.iloc[current_row]

        song_id   = str(row.get("spotify_song_id", "")).strip()
        artist_id = str(row.get("spotify_artist_id", "")).strip()
        song_name_val   = row.get("song_name", "")
        artist_name_val = row.get("artist_name", "")

        did_something = False

        # Look up song if we have an ID and no name yet
        if is_spotify_id(song_id) and is_blank(song_name_val):
            result = lookup_track(song_id, token)
            if result:
                df.at[current_row, "song_name"]   = result["song_name"]
                df.at[current_row, "artist_name"]  = result["artist_name"]
                print(f"  Row {current_row:>6} | SONG   | {result['song_name']} — {result['artist_name']}")
                songs_found += 1
                did_something = True
            else:
                print(f"  Row {current_row:>6} | SONG   | ID not found on Spotify: {song_id}")
            time.sleep(0.1)

        # Look up artist if we have an ID and no name yet
        if is_spotify_id(artist_id) and is_blank(artist_name_val):
            name = lookup_artist(artist_id, token)
            if name:
                df.at[current_row, "artist_name"] = name
                print(f"  Row {current_row:>6} | ARTIST | {name}")
                artists_found += 1
                did_something = True
            else:
                print(f"  Row {current_row:>6} | ARTIST | ID not found on Spotify: {artist_id}")
            time.sleep(0.1)

        if did_something:
            processed += 1

        current_row += 1

    # Save enriched CSV
    df.to_csv(ENRICHED_PATH, index=False)
    save_progress({"last_row": current_row})

    print(f"\n--- Done ---")
    print(f"  Rows scanned    : {current_row - start_row}")
    print(f"  Songs found     : {songs_found}")
    print(f"  Artists found   : {artists_found}")
    print(f"  Progress saved  : row {current_row:,} of {total_rows:,}")
    print(f"  Enriched CSV    : {ENRICHED_PATH}")
    print(f"\nRun the script again to process the next {BATCH_SIZE} rows.")

if __name__ == "__main__":
    main()
