"""
chord_collector.py
Type an artist name, hit Search.
It finds their top Spotify match, looks them up in the
Chordonomicon, resolves song names, and saves to your collection.

INSTALL: pip install requests pandas
"""

import tkinter as tk
from tkinter import messagebox
import requests
import pandas as pd
import base64
import os
import re

# ── Settings ──────────────────────────────────────────────────
import spotify_keys  # keys live in spotify_keys.py (not on GitHub)
CLIENT_ID       = spotify_keys.SPOTIFY_CLIENT_ID
CLIENT_SECRET   = spotify_keys.SPOTIFY_CLIENT_SECRET
CSV_PATH        = "/Users/danoconnor/Desktop/MIDI Library/Python/chordonomicon_v2.csv"
COLLECTION_PATH = "/Users/danoconnor/Desktop/MIDI Library/Python/my_chord_collection.csv"
# ─────────────────────────────────────────────────────────────

ID_RE = re.compile(r'^[A-Za-z0-9]{22}$')

def get_token():
    creds = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()
    r = requests.post(
        "https://accounts.spotify.com/api/token",
        headers={"Authorization": f"Basic {creds}"},
        data={"grant_type": "client_credentials"}
    )
    return r.json()["access_token"]

def find_artist_id(name, token):
    """Find the top Spotify artist match for a name."""
    r = requests.get(
        "https://api.spotify.com/v1/search",
        headers={"Authorization": f"Bearer {token}"},
        params={"q": name, "type": "artist", "limit": 1}
    )
    items = r.json()["artists"]["items"]
    if not items:
        return None, None
    return items[0]["id"], items[0]["name"]

def resolve_song_names(song_ids, token):
    """Batch look up song names from Spotify."""
    song_map = {}
    valid = [s for s in song_ids if isinstance(s, str) and ID_RE.match(s.strip())]
    for i in range(0, len(valid), 50):
        chunk = valid[i:i+50]
        r = requests.get(
            "https://api.spotify.com/v1/tracks",
            headers={"Authorization": f"Bearer {token}"},
            params={"ids": ",".join(chunk)}
        )
        if r.status_code == 200:
            for t in r.json().get("tracks", []):
                if t:
                    song_map[t["id"]] = t["name"]
    return song_map

def search_and_display():
    name = entry.get().strip()
    if not name:
        return

    songs_box.delete(0, "end")
    status.config(text=f"Getting Spotify token...")
    root.update()

    try:
        token = get_token()

        status.config(text=f"Finding '{name}' on Spotify...")
        root.update()
        artist_id, artist_name = find_artist_id(name, token)

        if not artist_id:
            status.config(text=f"Artist '{name}' not found on Spotify.")
            return

        status.config(text=f"Found: {artist_name} — searching Chordonomicon...")
        root.update()

        df = pd.read_csv(CSV_PATH, low_memory=False)
        matches = df[df["spotify_artist_id"] == artist_id].copy()

        if matches.empty:
            status.config(text=f"No songs found for {artist_name} in Chordonomicon.")
            add_btn.config(state="disabled")
            return

        # Resolve song names
        status.config(text=f"Found {len(matches)} songs — looking up names...")
        root.update()
        song_ids = matches["spotify_song_id"].dropna().unique().tolist()
        song_map = resolve_song_names([str(s).strip() for s in song_ids], token)

        matches["artist_name"] = artist_name
        matches["song_name"] = matches["spotify_song_id"].apply(
            lambda x: song_map.get(str(x).strip(), "") if pd.notna(x) else ""
        )

        # Store for saving
        app_state["matches"] = matches
        app_state["artist_name"] = artist_name

        # Display
        songs_box.delete(0, "end")
        for _, row in matches.iterrows():
            song  = row.get("song_name") or row.get("spotify_song_id", "unknown")
            genre = row.get("main_genre", "")
            decade = str(row.get("decade", "")).replace(".0", "")
            songs_box.insert("end", f"  {song}   [{genre}] [{decade}]")

        status.config(text=f"{len(matches)} songs found for {artist_name}.")
        add_btn.config(state="normal")

    except Exception as e:
        status.config(text=f"Error: {e}")
        add_btn.config(state="disabled")

def add_to_collection():
    matches = app_state.get("matches")
    artist  = app_state.get("artist_name", "")
    if matches is None or matches.empty:
        return
    try:
        if os.path.exists(COLLECTION_PATH):
            existing = pd.read_csv(COLLECTION_PATH, low_memory=False)
            combined = pd.concat([existing, matches]).drop_duplicates()
        else:
            combined = matches
        combined.to_csv(COLLECTION_PATH, index=False)
        messagebox.showinfo("Saved!",
            f"Added {len(matches)} songs from {artist}.\n"
            f"Collection total: {len(combined)} songs.\n\n"
            f"{COLLECTION_PATH}")
        status.config(text=f"Collection: {len(combined)} songs saved.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ── GUI ───────────────────────────────────────────────────────

app_state = {"matches": None, "artist_name": ""}

root = tk.Tk()
root.title("Chord Collector")
root.geometry("620x520")
root.configure(bg="#1a1a2e")

tk.Label(root, text="Chord Collector", font=("Georgia", 20, "bold"),
         fg="#e94560", bg="#1a1a2e").pack(pady=12)

tk.Label(root, text="Type an artist name and hit Search",
         font=("Georgia", 9, "italic"), fg="#888", bg="#1a1a2e").pack()

# Search row
frame = tk.Frame(root, bg="#1a1a2e")
frame.pack(fill="x", padx=20, pady=10)

entry = tk.Entry(frame, font=("Courier", 13), bg="#16213e", fg="white",
                 insertbackground="white", relief="flat", bd=4)
entry.pack(side="left", fill="x", expand=True, ipady=7)

tk.Button(frame, text="Search", font=("Georgia", 11, "bold"),
          bg="#e94560", fg="white", relief="flat",
          padx=14, pady=6, command=search_and_display).pack(side="left", padx=(8,0))

entry.bind("<Return>", lambda e: search_and_display())

# Status
status = tk.Label(root, text="Ready.", font=("Courier", 9), fg="#888", bg="#1a1a2e")
status.pack()

# Songs list
tk.Label(root, text="Songs found:", font=("Georgia", 10),
         fg="#888", bg="#1a1a2e", anchor="w").pack(fill="x", padx=20, pady=(10,2))

songs_frame = tk.Frame(root, bg="#1a1a2e")
songs_frame.pack(fill="both", expand=True, padx=20)

scrollbar = tk.Scrollbar(songs_frame, bg="#16213e", troughcolor="#1a1a2e")
scrollbar.pack(side="right", fill="y")

songs_box = tk.Listbox(songs_frame, font=("Courier", 10), bg="#16213e", fg="white",
                       selectbackground="#e94560", relief="flat",
                       highlightthickness=0, yscrollcommand=scrollbar.set)
songs_box.pack(fill="both", expand=True)
scrollbar.config(command=songs_box.yview)

add_btn = tk.Button(root, text="Add to My Collection",
                    font=("Georgia", 11, "bold"),
                    bg="#e94560", fg="white", relief="flat",
                    padx=16, pady=8, state="disabled",
                    command=add_to_collection)
add_btn.pack(pady=10)

root.mainloop()
