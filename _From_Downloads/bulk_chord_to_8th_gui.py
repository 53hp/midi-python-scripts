"""
Bulk MIDI Processor — Sustained Chords → Repeating 8th Notes

For each input file:
  - Reads sustained chord blocks (Type 1, high TPB)
  - Converts to Type 0, TPB 96
  - Repeats each chord as 8th notes for its full duration
  - Notes are 90% of an 8th note length (gap between hits)

Usage:
  python3 bulk_chord_to_8th.py /path/to/folder

Processes all .mid files in the folder and saves to a subfolder called "processed"
"""

import mido
from mido import MidiFile, MidiTrack, Message, MetaMessage
import os
import sys

# ── Config ────────────────────────────────────────────────────────────────────
OUT_TPB      = 96
EIGHTH       = OUT_TPB // 2          # 48 ticks = 8th note at TPB 96
NOTE_LEN     = int(EIGHTH * 0.90)    # 43 ticks — 90% of 8th note
STEP         = EIGHTH                # repeat every 8th note

def process_file(input_path, output_path):
    mid = mido.MidiFile(input_path)
    in_tpb = mid.ticks_per_beat

    # Grab tempo from track 0 if Type 1
    tempo = 500000
    for track in mid.tracks:
        for msg in track:
            if msg.type == 'set_tempo':
                tempo = msg.tempo
                break

    # Collect all note on/off pairs across all tracks with absolute ticks
    active = {}
    chords = []  # list of (on_tick, off_tick, [notes], velocity)

    for track in mid.tracks:
        abs_tick = 0
        for msg in track:
            abs_tick += msg.time
            if msg.type == 'note_on' and msg.velocity > 0:
                active[msg.note] = (abs_tick, msg.velocity)
            elif msg.type == 'note_off' or (msg.type == 'note_on' and msg.velocity == 0):
                if msg.note in active:
                    on_t, vel = active.pop(msg.note)
                    chords.append((on_t, abs_tick, msg.note, vel))

    if not chords:
        print(f"  SKIP (no notes): {os.path.basename(input_path)}")
        return False

    # Group notes that start at the same tick into chord blocks
    from collections import defaultdict
    by_on = defaultdict(list)
    for (on_t, off_t, note, vel) in chords:
        by_on[on_t].append((off_t, note, vel))

    # Scale factor from original TPB to output TPB
    scale = OUT_TPB / in_tpb

    # Build events list at output TPB scale
    events = []  # (abs_tick, type, note, vel)

    for on_t in sorted(by_on.keys()):
        note_group = by_on[on_t]
        # Use the longest off_t as chord end
        off_t = max(off for off, n, v in note_group)
        notes = [(n, v) for _, n, v in note_group]

        # Scale times to new TPB
        scaled_on  = round(on_t  * scale)
        scaled_off = round(off_t * scale)
        chord_dur  = scaled_off - scaled_on

        # Fill chord duration with repeating 8th notes, transposed down one octave
        step_tick = scaled_on
        while step_tick < scaled_off:
            for (note, vel) in notes:
                shifted = max(0, note - 12)
                events.append((step_tick,              'note_on',  shifted, vel))
                events.append((step_tick + NOTE_LEN,   'note_off', shifted, 0))
            step_tick += STEP

    # Sort: offs before ons at same tick
    events.sort(key=lambda e: (e[0], 0 if e[1] == 'note_off' else 1))

    # Build MIDI file
    new_mid   = MidiFile(type=0, ticks_per_beat=OUT_TPB)
    new_track = MidiTrack()
    new_mid.tracks.append(new_track)

    new_track.append(MetaMessage('set_tempo', tempo=tempo, time=0))

    prev = 0
    for (tick, mtype, note, vel) in events:
        delta = tick - prev
        new_track.append(Message(mtype, channel=0, note=note, velocity=vel, time=delta))
        prev = tick

    # Clean end of track
    total_ticks = max(e[0] for e in events) + NOTE_LEN if events else 0
    new_track.append(MetaMessage('end_of_track', time=max(0, total_ticks - prev)))

    new_mid.save(output_path)
    return True

def process_folder(folder):
    out_folder = os.path.join(folder, 'processed')
    os.makedirs(out_folder, exist_ok=True)

    mid_files = sorted([f for f in os.listdir(folder) if f.lower().endswith('.mid')])
    if not mid_files:
        print(f"No .mid files found in {folder}")
        return

    print(f"Found {len(mid_files)} files → saving to {out_folder}\n")

    ok = 0
    for fname in mid_files:
        in_path  = os.path.join(folder, fname)
        out_path = os.path.join(out_folder, fname)
        success  = process_file(in_path, out_path)
        if success:
            print(f"  OK  {fname}")
            ok += 1

    print(f"\nDone — {ok}/{len(mid_files)} files processed → {out_folder}")

# ── GUI ───────────────────────────────────────────────────────────────────────
import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox

def run_gui():
    root = tk.Tk()
    root.title("Chord → 8th Note Converter")
    root.resizable(False, False)

    # ── Folder picker ──────────────────────────────────────────────────────
    frame_top = tk.Frame(root, padx=12, pady=10)
    frame_top.pack(fill='x')

    tk.Label(frame_top, text="MIDI Folder:", font=("Arial", 11)).pack(side='left')

    folder_var = tk.StringVar()
    entry = tk.Entry(frame_top, textvariable=folder_var, width=45, font=("Arial", 11))
    entry.pack(side='left', padx=6)

    def browse():
        path = filedialog.askdirectory(title="Select folder containing .mid files")
        if path:
            folder_var.set(path)

    tk.Button(frame_top, text="Browse…", command=browse, font=("Arial", 11)).pack(side='left')

    # ── Log area ───────────────────────────────────────────────────────────
    log = scrolledtext.ScrolledText(root, width=62, height=16, font=("Courier", 10),
                                    bg="#1e1e1e", fg="#d4d4d4", insertbackground="white")
    log.pack(padx=12, pady=(0, 6))

    def log_print(msg):
        log.insert('end', msg + "\n")
        log.see('end')
        root.update()

    # ── Run button ─────────────────────────────────────────────────────────
    def run():
        folder = folder_var.get().strip()
        if not folder:
            messagebox.showwarning("No folder", "Please select a folder first.")
            return
        if not os.path.isdir(folder):
            messagebox.showerror("Invalid folder", f"Not a valid folder:\n{folder}")
            return

        log.delete('1.0', 'end')
        out_folder = os.path.join(folder, 'processed')

        try:
            os.makedirs(out_folder, exist_ok=True)
        except OSError as e:
            messagebox.showerror("Error", f"Cannot create output folder:\n{e}")
            return

        mid_files = sorted([f for f in os.listdir(folder) if f.lower().endswith('.mid')])
        if not mid_files:
            log_print("No .mid files found in that folder.")
            return

        log_print(f"Found {len(mid_files)} files → {out_folder}\n")
        ok = 0
        for fname in mid_files:
            in_path  = os.path.join(folder, fname)
            out_path = os.path.join(out_folder, fname)
            success  = process_file(in_path, out_path)
            if success:
                log_print(f"  ✓  {fname}")
                ok += 1
            else:
                log_print(f"  –  SKIP: {fname}")

        log_print(f"\nDone — {ok}/{len(mid_files)} processed → processed/")
        btn_run.config(text="Run Again")

    btn_run = tk.Button(root, text="Convert Files", command=run,
                        font=("Arial", 12, "bold"), bg="#3a7bd5", fg="white",
                        padx=16, pady=6, relief='flat', cursor='hand2')
    btn_run.pack(pady=(0, 12))

    root.mainloop()

if __name__ == '__main__':
    run_gui()
