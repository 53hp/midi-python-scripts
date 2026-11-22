"""
chord_collector.py
Simple GUI - search artist, find chords, save to collection.

INSTALL: pip install requests pandas
"""

import tkinter as tk
from tkinter import messagebox
import requests
import pandas as pd
import base64
import os

# ── Settings ──────────────────────────────────────────────────
import spotify_keys  # keys live in spotify_keys.py (not on GitHub)
CLIENT_ID     = spotify_keys.SPOTIFY_CLIENT_ID
CLIENT_SECRET = spotify_keys.SPOTIFY_CLIENT_SECRET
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

def search_artists(name, token):
    r = requests.get(
        "https://api.spotify.com/v1/search",
        headers={"Authorization": f"Bearer {token}"},
        params={"q": name, "type": "artist", "limit": 5}
    )
    items = r.json()["artists"]["items"]
    return [(a["name"], a["id"]) for a in items]

def find_in_chordonomicon(artist_id, token=None):
    token = get_token()  # always get a fresh token
    df = pd.read_csv(CSV_PATH, low_memory=False)
    matches = df[df["spotify_artist_id"] == artist_id].copy()
    if matches.empty:
        return matches

    # Get artist name
    r = requests.get(
        f"https://api.spotify.com/v1/artists/{artist_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    artist_name = r.json().get("name", "")
    matches["artist_name"] = artist_name

    # Get song names in batches of 50
    import re
    ID_RE = re.compile(r'^[A-Za-z0-9]{22}$')
    song_map = {}
    ids = [s for s in matches["spotify_song_id"].dropna().unique()
           if ID_RE.match(str(s).strip())]
    for i in range(0, len(ids), 50):
        chunk = ids[i:i+50]
        r2 = requests.get(
            "https://api.spotify.com/v1/tracks",
            headers={"Authorization": f"Bearer {token}"},
            params={"ids": ",".join(chunk)}
        )
        for t in r2.json().get("tracks", []):
            if t:
                song_map[t["id"]] = t["name"]

    matches["song_name"] = matches["spotify_song_id"].apply(
        lambda x: song_map.get(str(x).strip(), "") if pd.notna(x) else ""
    )
    return matches

# ── GUI ───────────────────────────────────────────────────────

root = tk.Tk()
root.title("Chord Collector")
root.geometry("600x500")
root.configure(bg="#1a1a2e")

token = get_token()
artist_list = []   # [(name, id)]
current_matches = None

# Title
tk.Label(root, text="Chord Collector", font=("Georgia", 20, "bold"),
         fg="#e94560", bg="#1a1a2e").pack(pady=12)

# Search
frame = tk.Frame(root, bg="#1a1a2e")
frame.pack(fill="x", padx=20)
entry = tk.Entry(frame, font=("Courier", 13), bg="#16213e", fg="white",
                 insertbackground="white", relief="flat", bd=4)
entry.pack(side="left", fill="x", expand=True, ipady=6)

status = tk.Label(root, text="Type an artist and click Search",
                  font=("Courier", 9), fg="#888", bg="#1a1a2e")

# Artist listbox
tk.Label(root, text="Artist results:", font=("Georgia", 10),
         fg="#888", bg="#1a1a2e", anchor="w").pack(fill="x", padx=20, pady=(10,0))
artist_box = tk.Listbox(root, font=("Courier", 11), bg="#16213e", fg="white",
                        selectbackground="#e94560", relief="flat", height=4,
                        highlightthickness=0)
artist_box.pack(fill="x", padx=20)

# Songs listbox
songs_label = tk.Label(root, text="Songs found:", font=("Georgia", 10),
                       fg="#888", bg="#1a1a2e", anchor="w")
songs_label.pack(fill="x", padx=20, pady=(10,0))
songs_box = tk.Listbox(root, font=("Courier", 10), bg="#16213e", fg="white",
                       selectbackground="#e94560", relief="flat", height=8,
                       highlightthickness=0)
songs_box.pack(fill="both", expand=True, padx=20)

def do_search():
    global artist_list
    name = entry.get().strip()
    if not name:
        return
    status.config(text=f"Searching Spotify for '{name}'...")
    root.update()
    try:
        artist_list = search_artists(name, token)
        artist_box.delete(0, "end")
        songs_box.delete(0, "end")
        for aname, aid in artist_list:
            artist_box.insert("end", f"  {aname}")
        status.config(text=f"Found {len(artist_list)} artists — click one.")
    except Exception as e:
        status.config(text=f"Error: {e}")

def on_artist_click(event):
    global current_matches
    sel = artist_box.curselection()
    if not sel:
        return
    aname, aid = artist_list[sel[0]]
    status.config(text=f"Searching Chordonomicon for {aname}...")
    root.update()
    try:
        current_matches = find_in_chordonomicon(aid, token)
        songs_box.delete(0, "end")
        if current_matches.empty:
            songs_label.config(text=f"No songs found for {aname}")
            status.config(text="Try a different artist.")
            add_btn.config(state="disabled")
        else:
            songs_label.config(text=f"{len(current_matches)} songs found for {aname}:")
            for _, row in current_matches.iterrows():
                song = row.get("song_name") or row.get("spotify_song_id", "")
                genre = row.get("main_genre", "")
                songs_box.insert("end", f"  {song}  [{genre}]")
            add_btn.config(state="normal")
            status.config(text=f"Ready — click 'Add to Collection'")
    except Exception as e:
        status.config(text=f"Error: {e}")

def add_to_collection():
    global current_matches
    if current_matches is None or current_matches.empty:
        return
    try:
        if os.path.exists(COLLECTION_PATH):
            existing = pd.read_csv(COLLECTION_PATH, low_memory=False)
            combined = pd.concat([existing, current_matches]).drop_duplicates()
        else:
            combined = current_matches
        combined.to_csv(COLLECTION_PATH, index=False)
        messagebox.showinfo("Saved!", f"Added {len(current_matches)} songs.\nCollection total: {len(combined)}")
        status.config(text=f"Collection: {len(combined)} songs saved.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

search_btn = tk.Button(frame, text="Search", font=("Georgia", 11, "bold"),
                       bg="#e94560", fg="white", relief="flat",
                       padx=14, pady=6, command=do_search)
search_btn.pack(side="left", padx=(8,0))
entry.bind("<Return>", lambda e: do_search())

status.pack(pady=4)
artist_box.bind("<<ListboxSelect>>", on_artist_click)

add_btn = tk.Button(root, text="Add to My Collection",
                    font=("Georgia", 11, "bold"),
                    bg="#e94560", fg="white", relief="flat",
                    padx=16, pady=8, state="disabled",
                    command=add_to_collection)
add_btn.pack(pady=8)

root.mainloop()
