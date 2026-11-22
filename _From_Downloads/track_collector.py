"""
track_collector.py
Paste a Spotify track link, it finds that song in the Chordonomicon
and adds it to your collection.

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

def get_token():
    creds = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()
    r = requests.post(
        "https://accounts.spotify.com/api/token",
        headers={"Authorization": f"Basic {creds}"},
        data={"grant_type": "client_credentials"}
    )
    return r.json()["access_token"]

def extract_track_id(link):
    """Pull the track ID out of a Spotify URL."""
    match = re.search(r'spotify\.com/track/([A-Za-z0-9]+)', link)
    if match:
        return match.group(1)
    # Maybe they just pasted a raw ID
    if re.match(r'^[A-Za-z0-9]{22}$', link.strip()):
        return link.strip()
    return None

def get_track_info(track_id, token):
    """Get song name and artist name from Spotify."""
    r = requests.get(
        f"https://api.spotify.com/v1/tracks/{track_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    if r.status_code != 200:
        return None, None
    d = r.json()
    song_name   = d.get("name", "")
    artist_name = ", ".join(a["name"] for a in d.get("artists", []))
    return song_name, artist_name

def search_and_display():
    link = entry.get().strip()
    if not link:
        return

    songs_box.delete(0, "end")
    app_state["matches"] = None
    add_btn.config(state="disabled")
    status.config(text="Parsing link...")
    root.update()

    track_id = extract_track_id(link)
    if not track_id:
        status.config(text="Couldn't find a track ID in that link. Try again.")
        return

    try:
        status.config(text="Getting Spotify info...")
        root.update()
        token = get_token()
        song_name, artist_name = get_track_info(track_id, token)

        if not song_name:
            status.config(text=f"Track ID '{track_id}' not found on Spotify.")
            return

        status.config(text=f"Found: {song_name} by {artist_name} — searching Chordonomicon...")
        root.update()

        df = pd.read_csv(CSV_PATH, low_memory=False)
        matches = df[df["spotify_song_id"] == track_id].copy()

        if matches.empty:
            status.config(text=f"'{song_name}' not found in Chordonomicon.")
            return

        matches["song_name"]   = song_name
        matches["artist_name"] = artist_name
        app_state["matches"]   = matches
        app_state["song_name"] = song_name

        for _, row in matches.iterrows():
            genre  = row.get("main_genre", "")
            decade = str(row.get("decade", "")).replace(".0", "")
            chords = str(row.get("chords", ""))[:60]
            songs_box.insert("end", f"  {song_name} — {artist_name}   [{genre}] [{decade}]")
            songs_box.insert("end", f"  {chords}...")
            songs_box.insert("end", "")

        status.config(text=f"Found '{song_name}' in Chordonomicon!")
        add_btn.config(state="normal")

    except Exception as e:
        status.config(text=f"Error: {e}")

def add_to_collection():
    matches = app_state.get("matches")
    song    = app_state.get("song_name", "this song")
    if matches is None or matches.empty:
        return
    try:
        if os.path.exists(COLLECTION_PATH):
            existing  = pd.read_csv(COLLECTION_PATH, low_memory=False)
            prev_total = len(existing)
            combined  = pd.concat([existing, matches]).drop_duplicates()
        else:
            prev_total = 0
            combined  = matches.copy()

        combined.to_csv(COLLECTION_PATH, index=False)
        total = len(combined)
        messagebox.showinfo("Saved!",
            f"Added '{song}' to your collection.\n"
            f"Collection total: {total} songs.")
        status.config(text=f"Collection: {total} songs.")
        entry.delete(0, "end")
        songs_box.delete(0, "end")
        add_btn.config(state="disabled")
        app_state["matches"] = None

    except Exception as e:
        messagebox.showerror("Error", str(e))

# ── GUI ───────────────────────────────────────────────────────

app_state = {"matches": None, "song_name": ""}

root = tk.Tk()
root.title("Track Collector")
root.geometry("620x480")
root.configure(bg="#1a1a2e")

tk.Label(root, text="Track Collector", font=("Georgia", 20, "bold"),
         fg="#e94560", bg="#1a1a2e").pack(pady=12)
tk.Label(root, text="Paste a Spotify track link and hit Search",
         font=("Georgia", 9, "italic"), fg="#888", bg="#1a1a2e").pack()

# Search row
frame = tk.Frame(root, bg="#1a1a2e")
frame.pack(fill="x", padx=20, pady=10)
entry = tk.Entry(frame, font=("Courier", 11), bg="#16213e", fg="white",
                 insertbackground="white", relief="flat", bd=4)
entry.pack(side="left", fill="x", expand=True, ipady=7)
tk.Button(frame, text="Search", font=("Georgia", 11, "bold"),
          bg="#e94560", fg="white", relief="flat",
          padx=14, pady=6, command=search_and_display).pack(side="left", padx=(8,0))
entry.bind("<Return>", lambda e: search_and_display())

status = tk.Label(root, text="Ready — paste a track link above.",
                  font=("Courier", 9), fg="#888", bg="#1a1a2e")
status.pack(pady=4)

# Results
tk.Label(root, text="Result:", font=("Georgia", 10),
         fg="#888", bg="#1a1a2e", anchor="w").pack(fill="x", padx=20)

songs_frame = tk.Frame(root, bg="#1a1a2e")
songs_frame.pack(fill="both", expand=True, padx=20, pady=(2,0))
scrollbar = tk.Scrollbar(songs_frame, troughcolor="#1a1a2e")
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
