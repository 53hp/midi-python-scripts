#!/usr/bin/env python3
"""
Batch GIF to MP4 Converter
Pick a folder, click Convert, and every GIF in it becomes an MP4.

One-time setup (Terminal):
    python3 -m pip install imageio-ffmpeg
Run:
    python3 gif_to_mp4.py
"""

import os
import subprocess
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
    FFMPEG = None

QUALITY = {"High (bigger files)": "18", "Medium": "23", "Small files": "28"}


class App:
    def __init__(self, root):
        self.root = root
        root.title("GIF to MP4 Converter")
        root.geometry("620x460")

        self.folder = tk.StringVar()
        self.subfolders = tk.BooleanVar(value=False)
        self.overwrite = tk.BooleanVar(value=False)
        self.loop_count = tk.IntVar(value=1)
        self.quality = tk.StringVar(value="High (bigger files)")

        pad = {"padx": 10, "pady": 5}

        row = ttk.Frame(root)
        row.pack(fill="x", **pad)
        ttk.Label(row, text="Folder:").pack(side="left")
        ttk.Entry(row, textvariable=self.folder).pack(side="left", fill="x", expand=True, padx=5)
        ttk.Button(row, text="Browse...", command=self.browse).pack(side="left")

        opts = ttk.Frame(root)
        opts.pack(fill="x", **pad)
        ttk.Checkbutton(opts, text="Include subfolders", variable=self.subfolders).pack(side="left")
        ttk.Checkbutton(opts, text="Overwrite existing MP4s", variable=self.overwrite).pack(side="left", padx=15)

        opts2 = ttk.Frame(root)
        opts2.pack(fill="x", **pad)
        ttk.Label(opts2, text="Quality:").pack(side="left")
        ttk.Combobox(opts2, textvariable=self.quality, values=list(QUALITY),
                     state="readonly", width=20).pack(side="left", padx=5)
        ttk.Label(opts2, text="Repeat each GIF:").pack(side="left", padx=(15, 0))
        ttk.Spinbox(opts2, from_=1, to=20, textvariable=self.loop_count, width=5).pack(side="left", padx=5)
        ttk.Label(opts2, text="times").pack(side="left")

        self.btn = ttk.Button(root, text="Convert", command=self.start)
        self.btn.pack(**pad)

        self.progress = ttk.Progressbar(root, mode="determinate")
        self.progress.pack(fill="x", **pad)

        self.log = tk.Text(root, height=12, state="disabled")
        self.log.pack(fill="both", expand=True, **pad)

        if FFMPEG is None:
            self.write("ffmpeg not found. In Terminal run:\n  python3 -m pip install imageio-ffmpeg\nthen reopen this app.")
            self.btn.config(state="disabled")

    def browse(self):
        path = filedialog.askdirectory(title="Choose a folder with GIFs")
        if path:
            self.folder.set(path)

    def write(self, msg):
        self.log.config(state="normal")
        self.log.insert("end", msg + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def find_gifs(self, folder):
        gifs = []
        if self.subfolders.get():
            for dirpath, _, files in os.walk(folder):
                gifs += [os.path.join(dirpath, f) for f in files if f.lower().endswith(".gif")]
        else:
            gifs = [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(".gif")]
        return sorted(gifs)

    def start(self):
        folder = self.folder.get()
        if not os.path.isdir(folder):
            messagebox.showerror("No folder", "Pick a folder first.")
            return
        gifs = self.find_gifs(folder)
        if not gifs:
            messagebox.showinfo("No GIFs", "No GIF files found in that folder.")
            return
        self.btn.config(state="disabled")
        self.progress.config(maximum=len(gifs), value=0)
        self.write(f"Found {len(gifs)} GIF(s). Converting...")
        threading.Thread(target=self.convert_all, args=(gifs,), daemon=True).start()

    def convert_all(self, gifs):
        crf = QUALITY[self.quality.get()]
        loops = max(1, self.loop_count.get()) - 1
        done = skipped = failed = 0
        for i, gif in enumerate(gifs, 1):
            out = os.path.splitext(gif)[0] + ".mp4"
            name = os.path.basename(gif)
            if os.path.exists(out) and not self.overwrite.get():
                skipped += 1
                self.root.after(0, self.write, f"Skipped (MP4 exists): {name}")
            else:
                cmd = [FFMPEG, "-y", "-stream_loop", str(loops), "-i", gif,
                       "-movflags", "faststart", "-pix_fmt", "yuv420p",
                       "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                       "-c:v", "libx264", "-crf", crf, "-an", out]
                r = subprocess.run(cmd, capture_output=True, text=True)
                if r.returncode == 0:
                    done += 1
                    self.root.after(0, self.write, f"Done: {name}")
                else:
                    failed += 1
                    err = r.stderr.strip().splitlines()[-1] if r.stderr else "unknown error"
                    self.root.after(0, self.write, f"FAILED: {name} ({err})")
            self.root.after(0, self.progress.config, {"value": i})
        summary = f"Finished. {done} converted, {skipped} skipped, {failed} failed."
        self.root.after(0, self.write, summary)
        self.root.after(0, lambda: self.btn.config(state="normal"))


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()