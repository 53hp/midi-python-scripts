"""
enrich_chordonomicon.py
-----------------------
Scans every cell in chordonomicon_v2.csv looking for raw Spotify IDs.
For each ID found, it asks Spotify:
  1. Is this a track?  → fills in song name
  2. Is this an artist? → fills in artist name
Whichever one actually returns a result wins. Results are cached so
the same ID is never looked up twice.

OUTPUT:  chordonomicon_v2_enriched.csv  (same folder as original)
BACKUP:  chordonomicon_v2_backup.csv    (created once, never overwritten)

INSTALL (run once in Terminal):
    pip install requests pandas
"""

import requests
import pandas as pd
import base64
import time
import os
import re
import shutil
import json

# ─────────────────────────────────────────────────────────────
#  CREDENTIALS & PATH
# ─────────────────────────────────────────────────────────────
import spotify_keys  # keys live in spotify_keys.py (not on GitHub)
SPOTIFY_CLIENT_ID     = spotify_keys.SPOTIFY_CLIENT_ID
SPOTIFY_CLIENT_SECRET = spotify_keys.SPOTIFY_CLIENT_SECRET

CSV_PATH = "/Users/danoconnor/Desktop/MIDI Library/Python/Song_Generators/chordonomicon_v2.csv"

# Cache file — saves progress so you can stop and resume
CACHE_PATH = "/Users/danoconnor/Desktop/MIDI Library/Python/Song_Generators/spotify_id_cache.json"
# ─────────────────────────────────────────────────────────────

SPOTIFY_ID_RE = re.compile(r'^[A-Za-z0-9]{22}$')

def looks_like_id(val):
    if pd.isna(val):
        return False
    return bool(SPOTIFY_ID_RE.match(str(val).strip()))

def is_blank(val):
    return pd.isna(val) or str(val).strip() == ""

# ── Token ─────────────────────────────────────────────────────

def get_token():
    print("Getting Spotify access token...")
    creds = base64.b64encode(
        f"{SPOTIFY_CLIENT_ID}:{SPOTIFY_CLIENT_SECRET}".encode()
    ).decode()
    r = requests.post(
        "https://accounts.spotify.com/api/token",
        headers={"Authorization": f"Basic {creds}"},
        data={"grant_type": "client_credentials"}
    )
    if r.status_code != 200:
        raise Exception(f"Auth failed: {r.status_code} {r.text}")
    print("  Token acquired.\n")
    return r.json()["access_token"]

# ── Spotify lookups ───────────────────────────────────────────

def spotify_get(url, token, params=None):
    """GET with automatic rate-limit retry."""
    while True:
        r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, params=params)
        if r.status_code == 429:
            wait = int(r.headers.get("Retry-After", 5))
            print(f"  Rate limited — waiting {wait}s...")
            time.sleep(wait)
            continue
        return r

def lookup_as_track(ids, token):
    """
    Batch lookup up to 50 IDs as tracks.
    Returns dict: { id: {"type": "track", "name": ..., "artist": ...} }
    """
    results = {}
    r = spotify_get(
        "https://api.spotify.com/v1/tracks",
        token,
        params={"ids": ",".join(ids)}
    )
    if r.status_code != 200:
        return results
    for track in r.json().get("tracks", []):
        if track:
            results[track["id"]] = {
                "type":   "track",
                "name":   track["name"],
                "artist": ", ".join(a["name"] for a in track["artists"])
            }
    return results

def lookup_as_artist(ids, token):
    """
    Batch lookup up to 50 IDs as artists.
    Returns dict: { id: {"type": "artist", "name": ...} }
    """
    results = {}
    r = spotify_get(
        "https://api.spotify.com/v1/artists",
        token,
        params={"ids": ",".join(ids)}
    )
    if r.status_code != 200:
        return results
    for artist in r.json().get("artists", []):
        if artist:
            results[artist["id"]] = {
                "type": "artist",
                "name": artist["name"]
            }
    return results

# ── Cache helpers ─────────────────────────────────────────────

def load_cache():
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, "r") as f:
            return json.load(f)
    return {}

def save_cache(cache):
    with open(CACHE_PATH, "w") as f:
        json.dump(cache, f, indent=2)

# ── Main ──────────────────────────────────────────────────────

def resolve_ids(unknown_ids, token, cache):
    """
    For each unknown ID:
      - Try batch track lookup first
      - Any not found as tracks → try batch artist lookup
      - Mark anything found in neither as "unknown"
    Updates cache in place.
    """
    # Filter out already-cached IDs
    to_resolve = [i for i in unknown_ids if i not in cache]
    if not to_resolve:
        return

    print(f"  Resolving {len(to_resolve)} new IDs...")

    # Step 1: try all as tracks (batch 50)
    not_tracks = []
    for start in range(0, len(to_resolve), 50):
        chunk = to_resolve[start:start + 50]
        found = lookup_as_track(chunk, token)
        cache.update(found)
        for id_ in chunk:
            if id_ not in found:
                not_tracks.append(id_)
        time.sleep(0.1)

    # Step 2: try remaining as artists (batch 50)
    for start in range(0, len(not_tracks), 50):
        chunk = not_tracks[start:start + 50]
        found = lookup_as_artist(chunk, token)
        cache.update(found)
        for id_ in chunk:
            if id_ not in found:
                cache[id_] = {"type": "unknown", "name": None}
        time.sleep(0.1)

    save_cache(cache)


def main():
    # ── Load ──────────────────────────────────────────────────
    if not os.path.exists(CSV_PATH):
        print(f"ERROR: CSV not found:\n  {CSV_PATH}")
        return

    print(f"Loading: {CSV_PATH}")
    df = pd.read_csv(CSV_PATH, low_memory=False)
    print(f"  {len(df):,} rows, {len(df.columns)} columns\n")

    print("Columns:")
    for c in df.columns:
        print(f"  {c}")
    print()

    # ── Backup ────────────────────────────────────────────────
    backup = CSV_PATH.replace(".csv", "_backup.csv")
    if not os.path.exists(backup):
        shutil.copy2(CSV_PATH, backup)
        print(f"Backup created: {backup}\n")

    # ── Load cache ────────────────────────────────────────────
    cache = load_cache()
    print(f"Cache loaded: {len(cache)} IDs already resolved\n")

    # ── Find all Spotify IDs in the whole dataframe ───────────
    print("Scanning for Spotify IDs...")
    all_ids = set()
    for col in df.columns:
        ids_in_col = df[col].apply(lambda v: str(v).strip() if looks_like_id(v) else None).dropna()
        all_ids.update(ids_in_col)

    print(f"  Found {len(all_ids)} unique IDs across all columns\n")

    # ── Token ─────────────────────────────────────────────────
    token = get_token()

    # ── Resolve all IDs ───────────────────────────────────────
    resolve_ids(list(all_ids), token, cache)

    # Count results
    tracks  = sum(1 for v in cache.values() if v["type"] == "track")
    artists = sum(1 for v in cache.values() if v["type"] == "artist")
    unknown = sum(1 for v in cache.values() if v["type"] == "unknown")
    print(f"\nResolution summary:")
    print(f"  Tracks identified : {tracks}")
    print(f"  Artists identified: {artists}")
    print(f"  Unresolved        : {unknown}\n")

    # ── Write resolved values back into the dataframe ─────────
    print("Writing resolved names back into dataframe...")
    changed = 0

    for col in df.columns:
        for idx, val in df[col].items():
            if not looks_like_id(val):
                continue
            id_ = str(val).strip()
            result = cache.get(id_)
            if not result or result["type"] == "unknown":
                continue

            if result["type"] == "track":
                df.at[idx, col] = result["name"]
                # Also try to fill an adjacent artist column if it's blank
                # Look for a nearby column that is blank or also an ID
                col_idx = df.columns.get_loc(col)
                for adj in [col_idx - 1, col_idx + 1]:
                    if 0 <= adj < len(df.columns):
                        adj_col = df.columns[adj]
                        adj_val = df.at[idx, adj_col]
                        if is_blank(adj_val) or looks_like_id(adj_val):
                            adj_result = cache.get(str(adj_val).strip()) if looks_like_id(adj_val) else None
                            # Only fill if adjacent cell is blank or unresolved
                            if is_blank(adj_val):
                                df.at[idx, adj_col] = result["artist"]
                changed += 1

            elif result["type"] == "artist":
                df.at[idx, col] = result["name"]
                changed += 1

    print(f"  {changed} cells updated\n")

    # ── Save ──────────────────────────────────────────────────
    out = CSV_PATH.replace(".csv", "_enriched.csv")
    df.to_csv(out, index=False)
    print(f"Enriched CSV saved:\n  {out}")
    print("\nDone!")


if __name__ == "__main__":
    main()
