"""
midi_combiner_disting.py
------------------------
Combines 5 MIDI files into ONE Type 0 MIDI file optimized for the Disting NT.

File mapping:
    1.mid  →  Channel 1
    2.mid  →  Channel 2
    3.mid  →  Channel 3
    4.mid  →  Channel 10  (drums - lower priority)
    5.mid  →  Channel 10  (drums - HIGHER priority, wins on overlap)

Output: Type 0, single track, all channels merged and sorted by time.

Requirements:
    pip install mido
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox
from mido import MidiFile, MidiTrack, Message, MetaMessage, bpm2tempo


# ── helpers ───────────────────────────────────────────────────────────────────

def to_absolute(track, ticks_per_beat_src, ticks_per_beat_dst):
    """
    Flatten a track into a list of (abs_tick, msg) tuples.
    Rescales timing if source and destination ticks_per_beat differ.
    Skips meta messages we don't need in a Type 0 file.
    """
    skip_meta = {"set_tempo", "end_of_track", "track_name"}
    abs_tick = 0
    events = []
    for msg in track:
        abs_tick += msg.time
        if msg.is_meta and msg.type in skip_meta:
            continue
        # Rescale if needed
        scaled_tick = int(abs_tick * ticks_per_beat_dst / ticks_per_beat_src)
        events.append((scaled_tick, msg.copy(time=0)))
    return events


def collect_file(midi_file, target_channel, ticks_per_beat_dst):
    """
    Pull all note/CC/etc messages from every track in midi_file,
    remap them to target_channel, return list of (abs_tick, msg).
    """
    events = []
    for track in midi_file.tracks:
        raw = to_absolute(track, midi_file.ticks_per_beat, ticks_per_beat_dst)
        for abs_tick, msg in raw:
            if hasattr(msg, "channel"):
                msg = msg.copy(channel=target_channel)
            events.append((abs_tick, msg))
    return events


def merge_drums(events_4, events_5):
    """
    Merge two drum event lists onto channel 10.
    5.mid has priority: if both have a note_on for the same pitch
    at the same tick, the one from 4.mid is dropped.
    """
    # Build a set of (tick, note) that 5.mid owns
    priority_keys = set()
    for abs_tick, msg in events_5:
        if msg.type == "note_on" and msg.velocity > 0:
            priority_keys.add((abs_tick, msg.note))

    # Keep events from 4.mid only if they don't clash
    filtered_4 = []
    for abs_tick, msg in events_4:
        if msg.type == "note_on" and msg.velocity > 0:
            if (abs_tick, msg.note) in priority_keys:
                continue  # drop - 5.mid wins
        filtered_4.append((abs_tick, msg))

    return filtered_4 + events_5


def to_delta(sorted_events):
    """Convert sorted (abs_tick, msg) list back to delta-time messages."""
    result = []
    last_tick = 0
    for abs_tick, msg in sorted_events:
        msg = msg.copy(time=abs_tick - last_tick)
        last_tick = abs_tick
        result.append(msg)
    return result


# ── core combiner ─────────────────────────────────────────────────────────────

def combine(folder_path, bpm, output_name, delete_originals=False):
    filenames = ["1.mid", "2.mid", "3.mid", "4.mid", "5.mid"]
    file_paths = [os.path.join(folder_path, f) for f in filenames]

    missing = [f for f in file_paths if not os.path.isfile(f)]
    if missing:
        raise FileNotFoundError(
            "Missing files:\n" + "\n".join(os.path.basename(p) for p in missing)
        )

    src = [MidiFile(p) for p in file_paths]

    # Use ticks_per_beat from file 1 as the master resolution
    tpb = src[0].ticks_per_beat

    # Collect events per file with channel remapping
    events_1 = collect_file(src[0], target_channel=0,  ticks_per_beat_dst=tpb)  # ch 1 (0-indexed)
    events_2 = collect_file(src[1], target_channel=1,  ticks_per_beat_dst=tpb)  # ch 2
    events_3 = collect_file(src[2], target_channel=2,  ticks_per_beat_dst=tpb)  # ch 3
    events_4 = collect_file(src[3], target_channel=9,  ticks_per_beat_dst=tpb)  # ch 10 (0-indexed=9)
    events_5 = collect_file(src[4], target_channel=9,  ticks_per_beat_dst=tpb)  # ch 10 priority

    # Merge drums with priority logic
    drum_events = merge_drums(events_4, events_5)

    # Combine everything
    all_events = events_1 + events_2 + events_3 + drum_events

    # Sort by absolute tick, then by channel so simultaneous events are tidy
    all_events.sort(key=lambda x: (x[0], x[1].channel if hasattr(x[1], "channel") else -1))

    # Build Type 0 output
    out = MidiFile(type=0, ticks_per_beat=tpb)
    track = MidiTrack()
    out.tracks.append(track)

    # Tempo message at the top
    track.append(MetaMessage("set_tempo", tempo=bpm2tempo(bpm), time=0))

    # Add all events as delta-time messages
    for msg in to_delta(all_events):
        track.append(msg)

    track.append(MetaMessage("end_of_track", time=0))

    # Save
    safe_name = "".join(c for c in output_name if c.isalnum() or c in (" ", "-", "_")).strip()
    if not safe_name:
        safe_name = "combined"
    out_path = os.path.join(folder_path, f"{safe_name}_{int(bpm)}bpm.mid")
    out.save(out_path)

    if delete_originals:
        for p in file_paths:
            try:
                os.remove(p)
            except Exception as e:
                print(f"Warning – could not delete {p}: {e}")

    return out_path


# ── GUI ───────────────────────────────────────────────────────────────────────

class App:
    def __init__(self, root):
        self.root = root
        root.title("MIDI Combiner → Disting NT (Type 0)")
        root.geometry("500x320")
        root.resizable(False, False)
        root.configure(bg="#2b2b2b")

        fg       = "#e0e0e0"
        bg       = "#2b2b2b"
        entry_bg = "#3c3c3c"
        btn_bg   = "#4CAF50"
        btn_fg   = "#111111"
        font_lbl = ("Arial", 10)
        font_btn = ("Arial", 10, "bold")
        pad = dict(padx=14, pady=5)

        # Info banner
        info = (
            "1.mid → Ch 1    2.mid → Ch 2    3.mid → Ch 3\n"
            "4.mid + 5.mid → Ch 10 (drums, 5.mid has priority)\n"
            "Output: Type 0  |  Single track  |  Disting NT ready"
        )
        tk.Label(root, text=info, fg="#aaaaaa", bg=bg,
                 font=("Courier", 9), justify="left").pack(anchor="w", **pad)

        tk.Frame(root, bg="#444", height=1).pack(fill="x", padx=14, pady=2)

        # Folder
        tk.Label(root, text="Folder containing 1.mid – 5.mid:",
                 fg=fg, bg=bg, font=font_lbl, anchor="w").pack(fill="x", **pad)

        folder_row = tk.Frame(root, bg=bg)
        folder_row.pack(fill="x", padx=14)
        self.folder_var = tk.StringVar()
        tk.Entry(folder_row, textvariable=self.folder_var, width=42,
                 bg=entry_bg, fg=fg, insertbackground=fg).pack(side="left")
        tk.Button(folder_row, text="Browse", command=self._browse,
                  bg="#555", fg=btn_fg, font=font_btn,
                  relief="flat", padx=8).pack(side="left", padx=(6, 0))

        # Output name
        tk.Label(root, text="Output file name:",
                 fg=fg, bg=bg, font=font_lbl, anchor="w").pack(fill="x", **pad)
        self.name_var = tk.StringVar(value="combined")
        tk.Entry(root, textvariable=self.name_var, width=30,
                 bg=entry_bg, fg=fg, insertbackground=fg).pack(anchor="w", padx=14)

        # BPM
        bpm_row = tk.Frame(root, bg=bg)
        bpm_row.pack(fill="x", **pad)
        tk.Label(bpm_row, text="BPM:", fg=fg, bg=bg, font=font_lbl).pack(side="left")
        self.bpm_var = tk.StringVar(value="120")
        tk.Entry(bpm_row, textvariable=self.bpm_var, width=6,
                 bg=entry_bg, fg=fg, insertbackground=fg).pack(side="left", padx=6)

        # Delete checkbox
        self.delete_var = tk.BooleanVar(value=False)
        tk.Checkbutton(root,
                       text="Delete original 1.mid – 5.mid after combining",
                       variable=self.delete_var,
                       fg=fg, bg=bg, selectcolor=entry_bg,
                       activebackground=bg, activeforeground=fg,
                       font=font_lbl).pack(anchor="w", padx=14, pady=4)

        # Go button
        tk.Button(root, text="Combine MIDI Files", command=self._run,
                  bg=btn_bg, fg=btn_fg, font=font_btn,
                  relief="flat", padx=16, pady=8).pack(pady=12)

    def _browse(self):
        folder = filedialog.askdirectory(title="Select folder with 1.mid – 5.mid")
        if folder:
            self.folder_var.set(folder)

    def _run(self):
        folder = self.folder_var.get().strip()
        if not folder:
            messagebox.showerror("Error", "Please select a folder.")
            return

        name = self.name_var.get().strip() or "combined"

        try:
            bpm = float(self.bpm_var.get())
            if bpm <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "BPM must be a positive number.")
            return

        try:
            out_path = combine(
                folder_path=folder,
                bpm=bpm,
                output_name=name,
                delete_originals=self.delete_var.get()
            )
            messagebox.showinfo(
                "Done!",
                f"Saved:\n{out_path}\n\n"
                "Channel map:\n"
                "  1.mid → Ch 1\n"
                "  2.mid → Ch 2\n"
                "  3.mid → Ch 3\n"
                "  4.mid + 5.mid → Ch 10 (drums)\n\n"
                "Type 0 — ready for Disting NT"
            )
        except FileNotFoundError as e:
            messagebox.showerror("Missing files", str(e))
        except Exception as e:
            messagebox.showerror("Error", str(e))


# ── entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
