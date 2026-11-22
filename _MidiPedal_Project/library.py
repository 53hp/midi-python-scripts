"""Song library, per-song settings and setlists.

Songs live as plain .mid files in songs_dir so they can be dropped in over the
web UI, a USB stick, or scp.  Per-song overrides (routing, transpose, tempo)
live in one index file rather than sidecar files, so copying a .mid in or out
never leaves orphans behind.
"""

from __future__ import annotations

import json
import os
import shutil
import tempfile
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from . import smf
from .router import Routing

MIDI_EXTENSIONS = (".mid", ".midi", ".smf")
INDEX_NAME = ".midipedal-index.json"


@dataclass
class SongSettings:
    routing: Routing = field(default_factory=Routing)
    transpose: int = 0
    rate: float = 1.0
    loop: bool = False

    def to_dict(self):
        return {"routing": self.routing.to_dict(), "transpose": self.transpose,
                "rate": self.rate, "loop": self.loop}

    @classmethod
    def from_dict(cls, raw, default_routing=None):
        raw = raw or {}
        s = cls(routing=Routing.from_dict(raw.get("routing") or default_routing))
        try:
            s.transpose = max(-24, min(24, int(raw.get("transpose", 0))))
            s.rate = max(0.25, min(4.0, float(raw.get("rate", 1.0))))
            s.loop = bool(raw.get("loop", False))
        except (TypeError, ValueError):
            pass
        return s


@dataclass
class Song:
    path: str
    name: str
    size: int = 0
    mtime: float = 0.0
    duration: float = 0.0
    bpm: float = 120.0
    tracks: int = 0
    channels: List[int] = field(default_factory=list)
    time_signature: str = "4/4"
    error: str = ""
    settings: SongSettings = field(default_factory=SongSettings)

    @property
    def filename(self) -> str:
        return os.path.basename(self.path)

    @property
    def duration_text(self) -> str:
        m, s = divmod(int(self.duration + 0.5), 60)
        return "%d:%02d" % (m, s)

    def to_dict(self):
        return {"file": self.filename, "name": self.name, "duration": self.duration,
                "duration_text": self.duration_text, "bpm": round(self.bpm, 1),
                "tracks": self.tracks, "channels": self.channels,
                "time_signature": self.time_signature, "error": self.error,
                "settings": self.settings.to_dict()}


class Library:
    def __init__(self, songs_dir: str, default_routing: Optional[Dict] = None):
        self.songs_dir = songs_dir
        self.default_routing = default_routing or {}
        self.songs: List[Song] = []
        self.setlist: List[str] = []      # filenames, in play order
        self._index_path = os.path.join(songs_dir, INDEX_NAME)
        self._stored: Dict[str, Dict] = {}
        os.makedirs(songs_dir, exist_ok=True)
        self._load_index()
        self.rescan()

    # -- index -----------------------------------------------------------

    def _load_index(self) -> None:
        try:
            with open(self._index_path) as fh:
                blob = json.load(fh)
            self._stored = blob.get("songs", {}) or {}
            self.setlist = list(blob.get("setlist", []) or [])
        except (OSError, ValueError):
            self._stored, self.setlist = {}, []

    def save_index(self) -> None:
        blob = {"songs": {s.filename: s.settings.to_dict() for s in self.songs},
                "setlist": self.setlist, "saved": time.time()}
        try:
            fd, tmp = tempfile.mkstemp(dir=self.songs_dir, suffix=".tmp")
            with os.fdopen(fd, "w") as fh:
                json.dump(blob, fh, indent=2)
            os.replace(tmp, self._index_path)
        except OSError as exc:
            print("midipedal: could not save library index: %s" % exc)

    # -- scanning --------------------------------------------------------

    def rescan(self) -> None:
        found: List[Song] = []
        try:
            entries = sorted(os.listdir(self.songs_dir), key=lambda s: s.lower())
        except OSError:
            entries = []
        for entry in entries:
            if not entry.lower().endswith(MIDI_EXTENSIONS) or entry.startswith("."):
                continue
            path = os.path.join(self.songs_dir, entry)
            try:
                st = os.stat(path)
            except OSError:
                continue
            song = Song(path=path, name=os.path.splitext(entry)[0],
                        size=st.st_size, mtime=st.st_mtime)
            meta = smf.probe(path)
            if meta is None:
                song.error = "unreadable"
            else:
                song.duration = float(meta["duration"])
                song.bpm = float(meta["bpm"])
                song.tracks = int(meta["tracks"])
                song.channels = list(meta["channels"])
                song.time_signature = str(meta["time_signature"])
            song.settings = SongSettings.from_dict(self._stored.get(entry),
                                                   self.default_routing)
            found.append(song)
        self.songs = found

        names = {s.filename for s in found}
        self.setlist = [f for f in self.setlist if f in names]
        for song in found:                      # new files append to the setlist
            if song.filename not in self.setlist and not song.error:
                self.setlist.append(song.filename)

    # -- lookup ----------------------------------------------------------

    def by_filename(self, filename: str) -> Optional[Song]:
        for song in self.songs:
            if song.filename == filename:
                return song
        return None

    def ordered(self) -> List[Song]:
        """Songs in setlist order, with any stragglers appended."""
        index = {s.filename: s for s in self.songs}
        out = [index[f] for f in self.setlist if f in index]
        out += [s for s in self.songs if s.filename not in self.setlist]
        return out

    def index_of(self, filename: str) -> int:
        for i, song in enumerate(self.ordered()):
            if song.filename == filename:
                return i
        return -1

    def neighbour(self, filename: str, delta: int, wrap: bool = True) -> Optional[Song]:
        order = self.ordered()
        if not order:
            return None
        i = self.index_of(filename)
        if i < 0:
            return order[0]
        j = i + delta
        if wrap:
            j %= len(order)
        elif not 0 <= j < len(order):
            return None
        return order[j]

    # -- mutation --------------------------------------------------------

    def add_file(self, src_path: str, filename: str) -> Optional[Song]:
        safe = os.path.basename(filename).replace("/", "_").strip()
        if not safe.lower().endswith(MIDI_EXTENSIONS):
            safe += ".mid"
        dest = os.path.join(self.songs_dir, safe)
        stem, ext = os.path.splitext(safe)
        n = 1
        while os.path.exists(dest):
            dest = os.path.join(self.songs_dir, "%s-%d%s" % (stem, n, ext))
            n += 1
        shutil.copyfile(src_path, dest)
        self.rescan()
        return self.by_filename(os.path.basename(dest))

    def delete(self, filename: str) -> bool:
        song = self.by_filename(filename)
        if not song:
            return False
        try:
            os.remove(song.path)
        except OSError:
            return False
        self.rescan()
        self.save_index()
        return True

    def move(self, filename: str, delta: int) -> bool:
        if filename not in self.setlist:
            return False
        i = self.setlist.index(filename)
        j = max(0, min(len(self.setlist) - 1, i + delta))
        if i == j:
            return False
        self.setlist.insert(j, self.setlist.pop(i))
        self.save_index()
        return True

    def import_usb(self, mount_root: str = "/media") -> int:
        """Copy any MIDI files found on mounted removable media. Returns count."""
        count = 0
        for root, _dirs, files in os.walk(mount_root):
            for name in files:
                if name.lower().endswith(MIDI_EXTENSIONS) and not name.startswith("."):
                    try:
                        self.add_file(os.path.join(root, name), name)
                        count += 1
                    except (OSError, shutil.Error):
                        continue
        if count:
            self.save_index()
        return count
