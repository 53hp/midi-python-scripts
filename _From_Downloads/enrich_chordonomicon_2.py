"""
enrich_chordonomicon.py
-----------------------
Reads chordonomicon_v2.csv and fills in missing artist/track names
by looking up spotify_song_id and spotify_artist_id columns via
the Spotify API.

Only scans the two Spotify ID columns — not the whole dataframe.
Prints progress every 1,000 IDs so you can see it working.
Saves cache every 5,000 IDs so you can stop/resume safely.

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

CSV_PATH   = "/Users/danoconnor/Desktop/MIDI Library/Python/chordonomicon_v2.csv"
CACHE_PATH = "/Users/danoconnor/Desktop/MIDI Library/Python/spotify_id_cache.json"

# These are the exact column names we saw in the CSV
SONG_ID_COL   = "spotify_song_id"
ARTIST_ID_COL = "spotify_artist_id"

# Columns to write resolved names into
# If these don't exist they will be created
SONG_NAME_COL   = "song_name"
ARTIST_NAME_COL = "artist_name"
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

def lookup_tracks(ids, token):
    """Batch lookup up to 50 IDs as tracks."""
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

def lookup_artists(ids, token):
    """Batch lookup up to 50 IDs as artists."""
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

# ── Cache ─────────────────────────────────────────────────────

def load_cache():
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, "r") as f:
            return json.load(f)
    return {}

def save_cache(cache):
    with open(CACHE_PATH, "w") as f:
        json.dump(cache, f, indent=2)

# ── Resolve ───────────────────────────────────────────────────

def resolve_ids(id_list, id_type, token, cache):
    """
    Resolve a list of IDs.
    id_type: "track" or "artist" — tells us which endpoint to try first.
    Falls back to the other endpoint if the first doesn't find it.
    Updates cache in place, saves every 5,000.
    """
    to_resolve = [i for i in id_list if i not in cache]
    total = len(to_resolve)

    if total == 0:
        print("  All IDs already cached — nothing to look up.")
        return

    print(f"  {total:,} IDs to resolve ({id_type}s first, then fallback)...")

    # Pass 1: try as the expected type
    if id_type == "track":
        primary_fn, fallback_fn = lookup_tracks, lookup_artists
        fallback_type = "artist"
    else:
        primary_fn, fallback_fn = lookup_artists, lookup_tracks
        fallback_type = "track"

    not_found = []
    for start in range(0, total, 50):
        chunk = to_resolve[start:start + 50]
        found = primary_fn(chunk, token)
        cache.update(found)
        for id_ in chunk:
            if id_ not in found:
                not_found.append(id_)
        time.sleep(0.1)

        done = start + len(chunk)
        # Progress every 1000
        if done % 1000 < 50 or done == total:
            resolved = sum(1 for v in cache.values() if v.get("type") == id_type)
            pct = int(done / total * 100)
            print(f"    Pass 1 | {done:,}/{total:,} ({pct}%) — "
                  f"{resolved:,} {id_type}s resolved so far")
        # Save every 5000
        if done % 5000 < 50 or done == total:
            save_cache(cache)

    # Pass 2: fallback for anything not found
    print(f"\n  Pass 2 fallback: {len(not_found):,} IDs trying as {fallback_type}...")
    fb_total = len(not_found)
    for start in range(0, fb_total, 50):
        chunk = not_found[start:start + 50]
        found = fallback_fn(chunk, token)
        cache.update(found)
        for id_ in chunk:
            if id_ not in found:
                cache[id_] = {"type": "unknown", "name": None}
        time.sleep(0.1)

        done = start + len(chunk)
        if done % 1000 < 50 or done == fb_total:
            pct = int(done / fb_total * 100)
            print(f"    Pass 2 | {done:,}/{fb_total:,} ({pct}%)")
        if done % 5000 < 50 or done == fb_total:
            save_cache(cache)

    save_cache(cache)

# ── Main ──────────────────────────────────────────────────────

def main():
    # ── Load ──────────────────────────────────────────────────
    if not os.path.exists(CSV_PATH):
        print(f"ERROR: CSV not found:\n  {CSV_PATH}")
        return

    print(f"Loading: {CSV_PATH}")
    df = pd.read_csv(CSV_PATH, low_memory=False)
    print(f"  {len(df):,} rows, {len(df.columns)} columns")
    print(f"  Columns: {list(df.columns)}\n")

    # Check our target columns exist
    for col in [SONG_ID_COL, ARTIST_ID_COL]:
        if col not in df.columns:
            print(f"ERROR: Column '{col}' not found in CSV.")
            print(f"Available columns: {list(df.columns)}")
            return

    # ── Backup ────────────────────────────────────────────────
    backup = CSV_PATH.replace(".csv", "_backup.csv")
    if not os.path.exists(backup):
        shutil.copy2(CSV_PATH, backup)
        print(f"Backup created: {backup}\n")
    else:
        print(f"Backup already exists, skipping.\n")

    # ── Add name columns if missing ───────────────────────────
    if SONG_NAME_COL not in df.columns:
        df[SONG_NAME_COL] = ""
    if ARTIST_NAME_COL not in df.columns:
        df[ARTIST_NAME_COL] = ""

    # ── Cache ─────────────────────────────────────────────────
    cache = load_cache()
    print(f"Cache loaded: {len(cache):,} IDs already resolved\n")

    # ── Token ─────────────────────────────────────────────────
    token = get_token()

    # ── Collect unique IDs from each column ───────────────────
    song_ids = list(set(
        str(v).strip() for v in df[SONG_ID_COL] if looks_like_id(v)
    ))
    artist_ids = list(set(
        str(v).strip() for v in df[ARTIST_ID_COL] if looks_like_id(v)
    ))

    print(f"Unique song IDs to resolve  : {len(song_ids):,}")
    print(f"Unique artist IDs to resolve: {len(artist_ids):,}\n")

    # ── Resolve song IDs ──────────────────────────────────────
    print("--- Resolving song IDs ---")
    resolve_ids(song_ids, "track", token, cache)

    # ── Resolve artist IDs ────────────────────────────────────
    print("\n--- Resolving artist IDs ---")
    resolve_ids(artist_ids, "artist", token, cache)

    # ── Summary ───────────────────────────────────────────────
    tracks  = sum(1 for v in cache.values() if v.get("type") == "track")
    artists = sum(1 for v in cache.values() if v.get("type") == "artist")
    unknown = sum(1 for v in cache.values() if v.get("type") == "unknown")
    print(f"\nResolution summary:")
    print(f"  Tracks resolved  : {tracks:,}")
    print(f"  Artists resolved : {artists:,}")
    print(f"  Unresolved       : {unknown:,}\n")

    # ── Write names back into dataframe ───────────────────────
    print("Writing names into dataframe...")
    song_filled   = 0
    artist_filled = 0

    for idx, row in df.iterrows():
        sid = str(row[SONG_ID_COL]).strip() if looks_like_id(row[SONG_ID_COL]) else None
        aid = str(row[ARTIST_ID_COL]).strip() if looks_like_id(row[ARTIST_ID_COL]) else None

        if sid and sid in cache and cache[sid]["type"] == "track":
            df.at[idx, SONG_NAME_COL] = cache[sid]["name"]
            # Fill artist name from track data if artist column is blank
            if is_blank(df.at[idx, ARTIST_NAME_COL]):
                df.at[idx, ARTIST_NAME_COL] = cache[sid].get("artist", "")
            song_filled += 1

        if aid and aid in cache and cache[aid]["type"] == "artist":
            df.at[idx, ARTIST_NAME_COL] = cache[aid]["name"]
            artist_filled += 1

        if idx % 50000 == 0 and idx > 0:
            print(f"  Written {idx:,} rows...")

    print(f"  Songs filled  : {song_filled:,}")
    print(f"  Artists filled: {artist_filled:,}\n")

    # ── Save ──────────────────────────────────────────────────
    out = CSV_PATH.replace(".csv", "_enriched.csv")
    df.to_csv(out, index=False)
    print(f"Enriched CSV saved:\n  {out}")
    print("\nAll done!")


if __name__ == "__main__":
    main()
