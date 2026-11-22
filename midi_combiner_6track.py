"""
midi_combiner_6track.py

GUI tool to combine 6 MIDI files into a single Type 1 MIDI file.

File mapping (files must be named 1.mid - 6.mid in selected folder):
  1.mid  --> Channel 1  (melodic, solo)
  2.mid  --> Channel 2  (melodic, solo)
  3.mid  --> Channel 3  (melodic, LOW priority -- loses if same note at same tick as 4.mid)
  4.mid  --> Channel 3  (melodic, HIGH priority -- wins if same note at same tick as 3.mid)
  5.mid  --> Channel 10 (drums, LOW priority -- loses if same note at same tick as 6.mid)
  6.mid  --> Channel 10 (drums, HIGH priority -- wins if same note at same tick as 5.mid)

Output: song_XX_XXXbpm.mid saved to the same folder.
Source files 1.mid - 6.mid are deleted after a successful combine.

Requirements: pip install mido
"""

import mido
import os
import random
import string
import tkinter as tk
from tkinter import filedialog, scrolledtext


# ── MIDI Logic ───────────────────────────────────────────────────────────────

def get_absolute_events(midi_file_path, target_channel):
    """
    Read a MIDI file and return (events, ticks_per_beat).
    Events are (abs_tick, msg) with channel forced to target_channel.
    Meta messages are skipped (tempo handled separately).
    Control change messages are stripped (not used by ES-9).
    """
    mid = mido.MidiFile(midi_file_path)
    events = []
    abs_tick = 0

    for msg in mido.merge_tracks(mid.tracks):
        abs_tick += msg.time
        if msg.is_meta:
            continue
        if msg.type == 'control_change':
            continue  # Strip CC — not used by ES-9
        if hasattr(msg, 'channel'):
            msg = msg.copy(channel=target_channel, time=0)
        else:
            msg = msg.copy(time=0)
        events.append((abs_tick, msg))

    return events, mid.ticks_per_beat


def extract_tempo(midi_file_path):
    """Pull the first set_tempo value from a MIDI file. Default 128 BPM."""
    try:
        mid = mido.MidiFile(midi_file_path)
        for msg in mido.merge_tracks(mid.tracks):
            if msg.is_meta and msg.type == 'set_tempo':
                return msg.tempo
    except Exception:
        pass
    return 468750  # 128 BPM fallback


def merge_tracks(events_high, events_low):
    """
    Merge two event lists. High priority wins when the SAME note lands
    at the EXACT same tick. All other notes from both files are included.
    Returns (merged_events, dropped_count).

    Works for both melodic (Channel 3) and drum (Channel 10) merges.
    """
    high_note_ticks = set()
    for tick, msg in events_high:
        if hasattr(msg, 'note'):
            high_note_ticks.add((tick, msg.note))

    merged = list(events_high)
    dropped = 0

    for tick, msg in events_low:
        if hasattr(msg, 'note') and (tick, msg.note) in high_note_ticks:
            dropped += 1
        else:
            merged.append((tick, msg))

    merged.sort(key=lambda x: x[0])
    return merged, dropped


def abs_events_to_track(abs_events, track_name):
    """Convert (abs_tick, msg) list to a mido.MidiTrack with delta times."""
    track = mido.MidiTrack()
    track.name = track_name
    prev_tick = 0
    for abs_tick, msg in sorted(abs_events, key=lambda x: x[0]):
        delta = abs_tick - prev_tick
        track.append(msg.copy(time=delta))
        prev_tick = abs_tick
    track.append(mido.MetaMessage('end_of_track', time=0))
    return track


def run_combine(folder, log, override_bpm=None):
    """
    Main combine logic. log() writes status to the GUI.
    override_bpm: if set (float), use this BPM instead of the one in 1.mid.
    """

    files = {i: os.path.join(folder, f"{i}.mid") for i in range(1, 7)}

    # Check all source files exist
    missing = [str(i) for i, p in files.items() if not os.path.exists(p)]
    if missing:
        log(f"ERROR: Missing files: {', '.join(missing)}.mid")
        log("Aborting — no files were changed.")
        return False

    log("All 6 files found. Reading...")

    try:
        events1, tpb1 = get_absolute_events(files[1], target_channel=0)
        events2, tpb2 = get_absolute_events(files[2], target_channel=1)
        events3, tpb3 = get_absolute_events(files[3], target_channel=2)
        events4, tpb4 = get_absolute_events(files[4], target_channel=2)
        events5, tpb5 = get_absolute_events(files[5], target_channel=9)
        events6, tpb6 = get_absolute_events(files[6], target_channel=9)
    except Exception as e:
        log(f"ERROR reading MIDI files: {e}")
        return False

    log(f"  1.mid → Channel 1  (solo melodic):      {len(events1)} events")
    log(f"  2.mid → Channel 2  (solo melodic):      {len(events2)} events")
    log(f"  3.mid → Channel 3  (melodic Lo):        {len(events3)} events")
    log(f"  4.mid → Channel 3  (melodic Hi):        {len(events4)} events")
    log(f"  5.mid → Channel 10 (drums Lo):          {len(events5)} events")
    log(f"  6.mid → Channel 10 (drums Hi):          {len(events6)} events")

    # Warn if ticks_per_beat differs across files
    tpb = tpb1
    for n, t in [(2, tpb2), (3, tpb3), (4, tpb4), (5, tpb5), (6, tpb6)]:
        if t != tpb:
            log(f"  WARNING: File {n} ticks_per_beat={t} differs from File 1 ({tpb})!")

    # Determine tempo
    file_tempo = extract_tempo(files[1])
    file_bpm = round(60_000_000 / file_tempo, 1)
    log(f"  Tempo from 1.mid: {file_bpm} BPM")

    if override_bpm is not None:
        tempo = round(60_000_000 / override_bpm)
        log(f"  BPM overridden by GUI: {override_bpm} BPM")
    else:
        tempo = file_tempo

    bpm = round(60_000_000 / tempo, 1)

    # Merge melodic tracks 3+4 onto Channel 3 — File 4 has priority
    log("Merging melodic tracks (3.mid + 4.mid → Channel 3)...")
    melodic_events, melodic_dropped = merge_tracks(events4, events3)
    log(f"  Combined melodic events: {len(melodic_events)}")
    if melodic_dropped:
        log(f"  Notes dropped from 3.mid (same note+tick as 4.mid): {melodic_dropped}")
    else:
        log("  No conflicts between melodic files — all notes kept.")

    # Merge drum tracks 5+6 onto Channel 10 — File 6 has priority
    log("Merging drum tracks (5.mid + 6.mid → Channel 10)...")
    drum_events, drum_dropped = merge_tracks(events6, events5)
    log(f"  Combined drum events: {len(drum_events)}")
    if drum_dropped:
        log(f"  Notes dropped from 5.mid (same note+tick as 6.mid): {drum_dropped}")
    else:
        log("  No conflicts between drum files — all notes kept.")

    # Build tracks
    track_ch1     = abs_events_to_track(events1,       "Channel 1")
    track_ch2     = abs_events_to_track(events2,       "Channel 2")
    track_ch3     = abs_events_to_track(melodic_events,"Channel 3 Merged")
    track_drums   = abs_events_to_track(drum_events,   "Channel 10 Drums")

    # Assemble Type 1 MIDI (tempo track + 4 content tracks)
    out_mid = mido.MidiFile(type=1, ticks_per_beat=tpb)

    tempo_track = mido.MidiTrack()
    tempo_track.append(mido.MetaMessage('set_tempo', tempo=tempo, time=0))
    tempo_track.append(mido.MetaMessage('end_of_track', time=0))
    out_mid.tracks.append(tempo_track)

    out_mid.tracks.append(track_ch1)
    out_mid.tracks.append(track_ch2)
    out_mid.tracks.append(track_ch3)
    out_mid.tracks.append(track_drums)

    # Save output: song_XX_XXXbpm.mid
    rand_letters = ''.join(random.choices(string.ascii_uppercase, k=2))
    bpm_int = round(bpm)
    output_filename = f"song_{rand_letters}_{bpm_int}bpm.mid"
    output_path = os.path.join(folder, output_filename)
    try:
        out_mid.save(output_path)
        log(f"Saved: {output_filename}")
    except Exception as e:
        log(f"ERROR saving output: {e}")
        return False

    # Delete source files
    log("Deleting source files...")
    for i, path in files.items():
        try:
            os.remove(path)
            log(f"  Deleted: {i}.mid")
        except Exception as e:
            log(f"  WARNING: Could not delete {i}.mid — {e}")

    log("-" * 44)
    log("All done!")
    return True


# ── GUI ──────────────────────────────────────────────────────────────────────

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("MIDI 6-Track Combiner")
        self.root.resizable(False, False)

        self.folder_var = tk.StringVar(value="No folder selected")
        self.selected_folder = None

        # Folder picker row
        folder_frame = tk.Frame(root, padx=10, pady=10)
        folder_frame.pack(fill="x")

        tk.Button(folder_frame, text="Select Folder", width=14,
                  command=self.pick_folder).pack(side="left")
        tk.Label(folder_frame, textvariable=self.folder_var, anchor="w",
                 width=46, relief="sunken", padx=4).pack(side="left", padx=8)

        # Channel info
        info = (
            "1.mid → Ch 1   |   2.mid → Ch 2\n"
            "3.mid + 4.mid → Ch 3 (4 wins conflicts)   |   5.mid + 6.mid → Ch 10 (6 wins conflicts)"
        )
        tk.Label(root, text=info, justify="center",
                 fg="#555555", font=("Arial", 9)).pack(pady=(0, 6))

        # BPM override row
        bpm_frame = tk.Frame(root, padx=10, pady=2)
        bpm_frame.pack(fill="x")

        tk.Label(bpm_frame, text="BPM Override:", font=("Arial", 10)).pack(side="left")

        self.bpm_var = tk.StringVar(value="")
        bpm_entry = tk.Entry(
            bpm_frame,
            textvariable=self.bpm_var,
            width=6,
            font=("Arial", 11),
            justify="center"
        )
        bpm_entry.pack(side="left", padx=(6, 4))

        tk.Label(
            bpm_frame,
            text="(leave blank to use BPM from 1.mid)",
            font=("Arial", 9),
            fg="#666666"
        ).pack(side="left")

        # Go button
        self.go_btn = tk.Button(
            root,
            text="Combine & Delete Source Files",
            width=34, height=2,
            bg="#2a7a2a", fg="white",
            font=("Arial", 10, "bold"),
            command=self.run
        )
        self.go_btn.pack(pady=8)

        # Log output
        self.log_box = scrolledtext.ScrolledText(
            root, width=60, height=16,
            state="disabled",
            font=("Courier", 9)
        )
        self.log_box.pack(padx=10, pady=(4, 10))

    def pick_folder(self):
        folder = filedialog.askdirectory(title="Select folder containing 1.mid – 6.mid")
        if folder:
            self.selected_folder = folder
            self.folder_var.set(folder)
            self.clear_log()

    def log(self, msg):
        self.log_box.config(state="normal")
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")
        self.log_box.config(state="disabled")
        self.root.update_idletasks()

    def clear_log(self):
        self.log_box.config(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.config(state="disabled")

    def parse_bpm(self):
        """
        Parse the BPM entry field.
        Returns a float if valid, None if blank (use file BPM), or raises ValueError.
        """
        raw = self.bpm_var.get().strip()
        if raw == "":
            return None
        try:
            val = float(raw)
        except ValueError:
            raise ValueError(f"'{raw}' is not a valid BPM number.")
        if val < 20 or val > 400:
            raise ValueError(f"BPM must be between 20 and 400 (got {val}).")
        return val

    def run(self):
        if not self.selected_folder:
            self.log("Please select a folder first.")
            return

        try:
            override_bpm = self.parse_bpm()
        except ValueError as e:
            self.clear_log()
            self.log(f"BPM ERROR: {e}")
            return

        self.clear_log()
        self.go_btn.config(state="disabled", text="Working...")
        self.log(f"Folder: {self.selected_folder}")
        self.log("-" * 44)
        try:
            run_combine(self.selected_folder, self.log, override_bpm=override_bpm)
        except Exception as e:
            self.log(f"Unexpected error: {e}")
        finally:
            self.go_btn.config(state="normal", text="Combine & Delete Source Files")


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
