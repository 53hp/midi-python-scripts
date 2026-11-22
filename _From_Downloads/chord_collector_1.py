"""
chord_collector.py
------------------
Search for an artist by name, find their songs in the Chordonomicon,
and save them to your personal chord collection CSV.

Each time you add an artist, their songs (with full chord data, genre,
decade, and readable names) get appended to your collection file.

INSTALL (run once in Terminal):
    pip install requests pandas

THEN RUN:
    python chord_collector.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
import requests
import pandas as pd
import base64
import os
import threading

# ─────────────────────────────────────────────────────────────
#  SETTINGS
# ─────────────────────────────────────────────────────────────
import spotify_keys  # keys live in spotify_keys.py (not on GitHub)
SPOTIFY_CLIENT_ID     = spotify_keys.SPOTIFY_CLIENT_ID
SPOTIFY_CLIENT_SECRET = spotify_keys.SPOTIFY_CLIENT_SECRET

CHORDONOMICON_PATH = "/Users/danoconnor/Desktop/MIDI Library/Python/chordonomicon_v2.csv"
COLLECTION_PATH    = "/Users/danoconnor/Desktop/MIDI Library/Python/my_chord_collection.csv"
# ─────────────────────────────────────────────────────────────


# ── Spotify helpers ───────────────────────────────────────────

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
        raise Exception(f"Spotify auth failed: {r.status_code}")
    return r.json()["access_token"]


def search_artist(name, token):
    """Search Spotify for an artist by name. Returns list of candidates."""
    r = requests.get(
        "https://api.spotify.com/v1/search",
        headers={"Authorization": f"Bearer {token}"},
        params={"q": name, "type": "artist", "limit": 5}
    )
    if r.status_code != 200:
        return []
    items = r.json().get("artists", {}).get("items", [])
    return [{"id": a["id"], "name": a["name"], "followers": a["followers"]["total"]} for a in items]


def get_track_name(track_id, token):
    """Look up a single track name from Spotify."""
    r = requests.get(
        f"https://api.spotify.com/v1/tracks/{track_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    if r.status_code != 200:
        return None
    return r.json().get("name")


# ── Chordonomicon search ──────────────────────────────────────

def find_songs_for_artist(artist_id, token, df):
    """
    Find all rows in the Chordonomicon matching the artist ID.
    Looks in both spotify_artist_id and artist_id columns.
    Also resolves song names from Spotify.
    Returns a dataframe of matching rows with names filled in.
    """
    matches = pd.DataFrame()

    if "spotify_artist_id" in df.columns:
        m = df[df["spotify_artist_id"] == artist_id]
        matches = pd.concat([matches, m])

    if "artist_id" in df.columns:
        m = df[df["artist_id"] == artist_id]
        matches = pd.concat([matches, m])

    matches = matches.drop_duplicates()

    if matches.empty:
        return matches

    # Add name columns if not present
    if "artist_name" not in matches.columns:
        matches = matches.copy()
        matches["artist_name"] = ""
    if "song_name" not in matches.columns:
        matches = matches.copy()
        matches["song_name"] = ""

    matches = matches.copy()

    # Get artist name from Spotify
    r = requests.get(
        f"https://api.spotify.com/v1/artists/{artist_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    artist_name = r.json().get("name", "") if r.status_code == 200 else ""
    matches["artist_name"] = artist_name

    # Resolve song names where we have a spotify_song_id
    if "spotify_song_id" in matches.columns:
        song_ids = matches["spotify_song_id"].dropna().unique().tolist()
        song_name_map = {}

        # Batch lookup 50 at a time
        import re
        ID_RE = re.compile(r'^[A-Za-z0-9]{22}$')
        valid_ids = [s for s in song_ids if isinstance(s, str) and ID_RE.match(s.strip())]

        for start in range(0, len(valid_ids), 50):
            chunk = valid_ids[start:start+50]
            r2 = requests.get(
                "https://api.spotify.com/v1/tracks",
                headers={"Authorization": f"Bearer {token}"},
                params={"ids": ",".join(chunk)}
            )
            if r2.status_code == 200:
                for track in r2.json().get("tracks", []):
                    if track:
                        song_name_map[track["id"]] = track["name"]

        matches["song_name"] = matches["spotify_song_id"].apply(
            lambda x: song_name_map.get(str(x).strip(), "") if pd.notna(x) else ""
        )

    return matches


def append_to_collection(new_rows):
    """Append new rows to the collection CSV, avoiding duplicates."""
    if os.path.exists(COLLECTION_PATH):
        existing = pd.read_csv(COLLECTION_PATH, low_memory=False)
        combined = pd.concat([existing, new_rows]).drop_duplicates()
    else:
        combined = new_rows

    combined.to_csv(COLLECTION_PATH, index=False)
    return len(combined)


# ── GUI ───────────────────────────────────────────────────────

class ChordCollectorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Chord Collector")
        self.root.geometry("700x580")
        self.root.configure(bg="#1a1a2e")
        self.root.resizable(True, True)

        self.token = None
        self.df = None
        self.artist_candidates = []
        self.selected_artist = None

        self._build_ui()
        self._load_data()

    def _build_ui(self):
        BG      = "#1a1a2e"
        PANEL   = "#16213e"
        ACCENT  = "#e94560"
        TEXT    = "#eaeaea"
        SUBTEXT = "#888"
        MONO    = ("Courier", 10)
        TITLE   = ("Georgia", 22, "bold")
        LABEL   = ("Georgia", 11)

        # Title
        tk.Label(self.root, text="Chord Collector",
                 font=TITLE, fg=ACCENT, bg=BG).pack(pady=(18, 2))
        tk.Label(self.root, text="Search an artist · find their chords · save to your collection",
                 font=("Georgia", 9, "italic"), fg=SUBTEXT, bg=BG).pack(pady=(0, 14))

        # Search bar
        search_frame = tk.Frame(self.root, bg=BG)
        search_frame.pack(fill="x", padx=24, pady=(0, 10))

        self.search_var = tk.StringVar()
        entry = tk.Entry(search_frame, textvariable=self.search_var,
                         font=("Courier", 13), bg=PANEL, fg=TEXT,
                         insertbackground=ACCENT, relief="flat",
                         bd=0, highlightthickness=2,
                         highlightcolor=ACCENT, highlightbackground="#333")
        entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 10))
        entry.bind("<Return>", lambda e: self._search())

        self.search_btn = tk.Button(search_frame, text="Search",
                                    font=("Georgia", 11, "bold"),
                                    bg=ACCENT, fg="white", relief="flat",
                                    padx=18, pady=6, cursor="hand2",
                                    command=self._search)
        self.search_btn.pack(side="left")

        # Status line
        self.status_var = tk.StringVar(value="Loading Chordonomicon...")
        tk.Label(self.root, textvariable=self.status_var,
                 font=("Courier", 9), fg=SUBTEXT, bg=BG).pack()

        # Artist results frame
        tk.Label(self.root, text="Artist matches:",
                 font=LABEL, fg=SUBTEXT, bg=BG, anchor="w").pack(fill="x", padx=24, pady=(10,2))

        self.artist_listbox = tk.Listbox(self.root, font=MONO,
                                          bg=PANEL, fg=TEXT,
                                          selectbackground=ACCENT,
                                          selectforeground="white",
                                          relief="flat", bd=0,
                                          height=4,
                                          highlightthickness=0)
        self.artist_listbox.pack(fill="x", padx=24)
        self.artist_listbox.bind("<<ListboxSelect>>", self._on_artist_select)

        # Songs found label
        self.songs_label_var = tk.StringVar(value="")
        tk.Label(self.root, textvariable=self.songs_label_var,
                 font=LABEL, fg=TEXT, bg=BG, anchor="w").pack(fill="x", padx=24, pady=(12,2))

        # Songs listbox
        songs_frame = tk.Frame(self.root, bg=BG)
        songs_frame.pack(fill="both", expand=True, padx=24, pady=(0,10))

        scrollbar = tk.Scrollbar(songs_frame, bg=PANEL, troughcolor=BG)
        scrollbar.pack(side="right", fill="y")

        self.songs_listbox = tk.Listbox(songs_frame, font=MONO,
                                         bg=PANEL, fg=TEXT,
                                         selectbackground=ACCENT,
                                         relief="flat", bd=0,
                                         highlightthickness=0,
                                         yscrollcommand=scrollbar.set)
        self.songs_listbox.pack(fill="both", expand=True)
        scrollbar.config(command=self.songs_listbox.yview)

        # Add to collection button
        self.add_btn = tk.Button(self.root,
                                  text="Add to My Collection",
                                  font=("Georgia", 12, "bold"),
                                  bg=ACCENT, fg="white", relief="flat",
                                  padx=20, pady=10, cursor="hand2",
                                  state="disabled",
                                  command=self._add_to_collection)
        self.add_btn.pack(pady=(0, 6))

        # Collection count
        self.collection_var = tk.StringVar(value="")
        tk.Label(self.root, textvariable=self.collection_var,
                 font=("Courier", 9), fg=SUBTEXT, bg=BG).pack(pady=(0,10))

        self._update_collection_count()

    def _load_data(self):
        def load():
            try:
                self.status_var.set("Loading Chordonomicon CSV...")
                self.df = pd.read_csv(CHORDONOMICON_PATH, low_memory=False)
                self.status_var.set(f"Loaded {len(self.df):,} songs. Getting Spotify token...")
                self.token = get_token()
                self.status_var.set(f"Ready — {len(self.df):,} songs in Chordonomicon.")
            except Exception as e:
                self.status_var.set(f"Error: {e}")
        threading.Thread(target=load, daemon=True).start()

    def _search(self):
        name = self.search_var.get().strip()
        if not name:
            return
        if not self.token or self.df is None:
            messagebox.showwarning("Not ready", "Still loading Chordonomicon — please wait a moment.")
            return

        self.status_var.set(f"Searching Spotify for '{name}'...")
        self.artist_listbox.delete(0, "end")
        self.songs_listbox.delete(0, "end")
        self.songs_label_var.set("")
        self.add_btn.config(state="disabled")
        self.selected_artist = None

        def do_search():
            try:
                candidates = search_artist(name, self.token)
                self.artist_candidates = candidates
                self.root.after(0, self._populate_artists, candidates)
            except Exception as e:
                self.root.after(0, lambda err=e: self.status_var.set(f"Search error: {err}"))

        threading.Thread(target=do_search, daemon=True).start()

    def _populate_artists(self, candidates):
        self.artist_listbox.delete(0, "end")
        if not candidates:
            self.status_var.set("No artists found on Spotify.")
            return
        for a in candidates:
            followers = f"{a['followers']:,}" if a['followers'] else "?"
            self.artist_listbox.insert("end", f"  {a['name']}  ({followers} followers)")
        self.status_var.set(f"Found {len(candidates)} artist matches — select one.")

    def _on_artist_select(self, event):
        sel = self.artist_listbox.curselection()
        if not sel:
            return
        artist = self.artist_candidates[sel[0]]
        self.selected_artist = artist
        self.status_var.set(f"Searching Chordonomicon for {artist['name']}...")
        self.songs_listbox.delete(0, "end")
        self.songs_label_var.set("")
        self.add_btn.config(state="disabled")

        def do_find():
            try:
                matches = find_songs_for_artist(artist["id"], self.token, self.df)
                self.current_matches = matches
                self.root.after(0, self._populate_songs, artist["name"], matches)
            except Exception as e:
                self.root.after(0, lambda: self.status_var.set(f"Error: {e}"))

        threading.Thread(target=do_find, daemon=True).start()

    def _populate_songs(self, artist_name, matches):
        self.songs_listbox.delete(0, "end")
        if matches.empty:
            self.songs_label_var.set(f"No songs found for {artist_name} in Chordonomicon.")
            self.status_var.set("Try a different artist.")
            return

        self.songs_label_var.set(f"{len(matches)} songs found for {artist_name}:")
        for _, row in matches.iterrows():
            song = row.get("song_name", "") or row.get("spotify_song_id", "unknown")
            genre = row.get("main_genre", "") or row.get("genres", "")
            decade = row.get("decade", "")
            self.songs_listbox.insert("end", f"  {song}   [{genre}] [{decade}]")

        self.add_btn.config(state="normal")
        self.status_var.set(f"Ready to add {len(matches)} songs to your collection.")

    def _add_to_collection(self):
        if self.current_matches is None or self.current_matches.empty:
            return
        try:
            total = append_to_collection(self.current_matches)
            artist = self.selected_artist["name"] if self.selected_artist else "artist"
            messagebox.showinfo(
                "Added!",
                f"Added {len(self.current_matches)} songs from {artist}.\n"
                f"Your collection now has {total} total songs.\n\n"
                f"Saved to:\n{COLLECTION_PATH}"
            )
            self._update_collection_count()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _update_collection_count(self):
        if os.path.exists(COLLECTION_PATH):
            try:
                df = pd.read_csv(COLLECTION_PATH, low_memory=False)
                self.collection_var.set(f"Your collection: {len(df):,} songs · {COLLECTION_PATH}")
            except:
                self.collection_var.set("")
        else:
            self.collection_var.set("No collection yet — search an artist to start.")


# ── Run ───────────────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()
    app = ChordCollectorApp(root)
    root.mainloop()
