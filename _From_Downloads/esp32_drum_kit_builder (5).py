#!/usr/bin/env python3
"""
ESP32 Drum Kit Builder - Simple 6-Slot Version
Browse folder → Assign samples to slots → Preview → Create kit
"""

import os
import shutil
from pathlib import Path
import json
import tkinter as tk
from tkinter import filedialog, ttk, scrolledtext

# Set FFmpeg path before importing pydub
os.environ["PATH"] = "/opt/homebrew/bin:" + os.environ.get("PATH", "")

try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False

try:
    import pygame
    pygame.mixer.init()
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False


class DrumKitBuilder:
    def __init__(self, root):
        self.root = root
        self.root.title("ESP32 Drum Kit Builder")
        self.root.geometry("850x700")
        
        self.samples_folder = None
        self.available_samples = []
        
        self.create_widgets()
        
    def create_widgets(self):
        """Build the GUI"""
        
        # Title
        title = tk.Label(
            self.root, 
            text="🥁 ESP32 Drum Kit Builder",
            font=("Arial", 16, "bold"),
            pady=10
        )
        title.pack()
        
        subtitle = tk.Label(
            self.root,
            text="Browse folder → Assign samples → Preview → Create kit",
            font=("Arial", 10),
            fg="gray"
        )
        subtitle.pack()
        
        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Settings
        settings_frame = tk.LabelFrame(main_frame, text="Settings", padx=10, pady=10)
        settings_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(settings_frame, text="Output: 22050 Hz, 8-bit, Mono WAV", 
                font=("Arial", 10)).pack(anchor="w")
        
        # Max sample length control
        length_frame = tk.Frame(settings_frame)
        length_frame.pack(fill=tk.X, pady=5)
        tk.Label(length_frame, text="Max Sample Length:", width=17, anchor="w").pack(side=tk.LEFT)
        self.max_length = tk.IntVar(value=1000)
        tk.Spinbox(
            length_frame,
            from_=100,
            to=5000,
            increment=100,
            textvariable=self.max_length,
            width=8
        ).pack(side=tk.LEFT, padx=5)
        tk.Label(length_frame, text="ms (1000ms = 1 second)", fg="gray").pack(side=tk.LEFT)
        
        # Output Directory
        output_frame = tk.Frame(settings_frame)
        output_frame.pack(fill=tk.X, pady=5)
        tk.Label(output_frame, text="Output Folder:", width=12, anchor="w").pack(side=tk.LEFT)
        self.output_dir = tk.StringVar(value="ESP32_Kits")
        tk.Entry(output_frame, textvariable=self.output_dir, width=35).pack(side=tk.LEFT, padx=5)
        tk.Button(output_frame, text="Browse...", command=self.browse_output_dir).pack(side=tk.LEFT)
        
        # STEP 1: Folder Selection
        folder_frame = tk.LabelFrame(main_frame, text="Step 1: Select Samples Folder", padx=10, pady=10)
        folder_frame.pack(fill=tk.X, pady=(0, 10))
        
        browse_frame = tk.Frame(folder_frame)
        browse_frame.pack(fill=tk.X)
        
        tk.Button(
            browse_frame,
            text="📁 Browse for Samples Folder",
            command=self.browse_samples_folder,
            bg="#4CAF50",
            fg="black",
            font=("Arial", 11, "bold"),
            padx=20,
            pady=10
        ).pack(side=tk.LEFT, padx=5)
        
        self.folder_label = tk.Label(browse_frame, text="No folder selected", fg="gray", font=("Arial", 10))
        self.folder_label.pack(side=tk.LEFT, padx=10)
        
        # STEP 2: Sample Assignment
        samples_frame = tk.LabelFrame(main_frame, text="Step 2: Assign Samples to Drum Slots", padx=10, pady=10)
        samples_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Define 6 drum slots
        self.drum_slots = [
            {"name": "Kick", "midi": 36, "note": "C1"},
            {"name": "Snare", "midi": 38, "note": "D1"},
            {"name": "Clap/Rim", "midi": 39, "note": "D#1"},
            {"name": "Hi-Hat Closed", "midi": 42, "note": "F#1"},
            {"name": "Hi-Hat Open", "midi": 46, "note": "A#1"},
            {"name": "Crash/Ride", "midi": 50, "note": "D2"}
        ]
        
        self.dropdowns = {}
        
        # Create row for each slot
        for slot in self.drum_slots:
            row_frame = tk.Frame(samples_frame)
            row_frame.pack(fill=tk.X, pady=3)
            
            # Label
            tk.Label(
                row_frame, 
                text=f"{slot['name']} ({slot['note']}):", 
                width=18, 
                anchor="w",
                font=("Arial", 10, "bold")
            ).pack(side=tk.LEFT)
            
            # Dropdown
            slot['var'] = tk.StringVar(value="-- Select Sample --")
            dropdown = ttk.Combobox(
                row_frame,
                textvariable=slot['var'],
                state='disabled',
                width=45,
                height=15,  # Show 15 items at once
                font=("Arial", 9)
            )
            dropdown.pack(side=tk.LEFT, padx=5)
            dropdown.bind('<<ComboboxSelected>>', lambda e, s=slot: self.on_sample_selected(s))
            self.dropdowns[slot['midi']] = dropdown
            
            # Play button
            play_btn = tk.Button(
                row_frame,
                text="▶️",
                command=lambda s=slot: self.play_sample(s),
                bg="#2196F3",
                fg="black",
                font=("Arial", 10, "bold"),
                width=3,
                state=tk.DISABLED
            )
            play_btn.pack(side=tk.LEFT, padx=2)
            slot['play_button'] = play_btn
        
        # STEP 3: Create Kit
        create_frame = tk.Frame(main_frame)
        create_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(create_frame, text="Kit Name:", width=12, anchor="w", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.kit_name = tk.StringVar(value="My_Drum_Kit")
        tk.Entry(create_frame, textvariable=self.kit_name, width=35, font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        self.create_button = tk.Button(
            main_frame,
            text="🎵 Create ESP32 Drum Kit",
            command=self.create_drum_kit,
            bg="#E91E63",
            fg="white",
            font=("Arial", 12, "bold"),
            padx=30,
            pady=15,
            state=tk.DISABLED
        )
        self.create_button.pack(pady=10)
        
        # Log
        log_frame = tk.LabelFrame(main_frame, text="Log", padx=10, pady=10)
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            height=8,
            wrap=tk.WORD,
            font=("Courier", 9)
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Status bar
        self.status_label = tk.Label(
            self.root,
            text="Ready - Select a samples folder to begin",
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W,
            bg="#f0f0f0"
        )
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Initial status
        if PYDUB_AVAILABLE:
            self.log("✓ Audio conversion ready (pydub)")
        else:
            self.log("⚠ pydub not installed - install with: pip install pydub")
        
        if PYGAME_AVAILABLE:
            self.log("✓ Sample preview ready (pygame)")
        else:
            self.log("⚠ pygame not installed - preview disabled. Install with: pip install pygame")
    
    def log(self, message):
        """Add message to log"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def browse_output_dir(self):
        """Browse for output directory"""
        directory = filedialog.askdirectory(title="Select Output Folder")
        if directory:
            self.output_dir.set(directory)
    
    def browse_samples_folder(self):
        """Browse for folder containing audio samples"""
        folder = filedialog.askdirectory(title="Select Folder with Audio Samples")
        if not folder:
            return
        
        self.samples_folder = Path(folder)
        
        # Find all audio files (multiple formats)
        audio_files = []
        extensions = ['*.wav', '*.WAV', '*.mp3', '*.MP3', '*.aiff', '*.AIFF', 
                     '*.aif', '*.AIF', '*.flac', '*.FLAC', '*.ogg', '*.OGG']
        
        for ext in extensions:
            audio_files.extend(self.samples_folder.glob(ext))
        
        if not audio_files:
            self.log(f"❌ No audio files found in {folder}")
            self.folder_label.config(text="No audio files found", fg="red")
            return
        
        # Store sorted list of filenames
        self.available_samples = sorted([f.name for f in audio_files])
        
        # Update UI
        folder_name = self.samples_folder.name
        self.folder_label.config(text=f"✓ {folder_name} ({len(self.available_samples)} files)", fg="green")
        self.log(f"\n✓ Loaded {len(self.available_samples)} audio files from: {folder_name}")
        
        # Log all filenames for debugging
        self.log(f"  Files found:")
        for filename in self.available_samples:
            self.log(f"    - {filename}")
        
        # Enable and populate all dropdowns
        for slot in self.drum_slots:
            dropdown = self.dropdowns[slot['midi']]
            dropdown['values'] = self.available_samples
            dropdown['state'] = 'readonly'
            dropdown.set("-- Select Sample --")  # Reset selection
        
        self.status_label.config(text=f"Folder loaded - {len(self.available_samples)} files available")
    
    def on_sample_selected(self, slot):
        """Called when a sample is selected in a dropdown"""
        selected = slot['var'].get()
        if selected and selected != "-- Select Sample --":
            # Enable play button
            slot['play_button'].config(state=tk.NORMAL)
            
            # Check if all slots have samples
            all_assigned = all(
                s['var'].get() not in ["-- Select Sample --", ""] 
                for s in self.drum_slots
            )
            
            if all_assigned:
                self.create_button.config(state=tk.NORMAL)
                self.status_label.config(text="All slots assigned - Ready to create kit!")
    
    def play_sample(self, slot):
        """Play the selected sample for this slot"""
        if not PYGAME_AVAILABLE:
            self.log("⚠ pygame not installed - cannot preview")
            return
        
        selected_file = slot['var'].get()
        if not selected_file or selected_file == "-- Select Sample --":
            return
        
        sample_path = self.samples_folder / selected_file
        
        try:
            pygame.mixer.music.load(str(sample_path))
            pygame.mixer.music.play()
            self.log(f"▶️ Playing: {selected_file}")
        except Exception as e:
            self.log(f"❌ Error playing {selected_file}: {e}")
    
    def create_drum_kit(self):
        """Create the ESP32 drum kit"""
        kit_name = self.kit_name.get().strip()
        if not kit_name:
            kit_name = "My_Drum_Kit"
        
        # Create output folder
        output_path = Path(self.output_dir.get()) / kit_name
        output_path.mkdir(parents=True, exist_ok=True)
        
        self.log(f"\n{'='*60}")
        self.log(f"Creating kit: {kit_name}")
        self.log(f"Output: {output_path}")
        self.log(f"{'='*60}\n")
        
        self.create_button.config(state=tk.DISABLED)
        self.status_label.config(text="Converting samples...")
        
        converted_samples = {}
        
        # Process each slot
        for i, slot in enumerate(self.drum_slots, 1):
            selected_file = slot['var'].get()
            
            self.log(f"\n[{i}/6] Processing slot: {slot['name']} (MIDI {slot['midi']})")
            self.log(f"  Selected file: {selected_file}")
            
            if not selected_file or selected_file == "-- Select Sample --":
                self.log(f"  ⚠ Skipped - no sample selected")
                continue
            
            input_path = self.samples_folder / selected_file
            midi_note = slot['midi']
            
            # Create output filename
            output_name = f"{midi_note:03d}_{slot['name'].replace(' ', '_').replace('/', '_')}.wav"
            output_file = output_path / output_name
            
            self.log(f"  Input: {input_path}")
            self.log(f"  Output: {output_name}")
            
            # Convert sample
            max_len = self.max_length.get()
            if self.convert_sample(input_path, output_file, max_length_ms=max_len):
                converted_samples[midi_note] = output_name
                self.log(f"  ✓ Success!")
            else:
                self.log(f"  ❌ Failed!")
        
        # Create index files
        self.create_index_files(output_path, converted_samples)
        
        self.log(f"\n{'='*60}")
        self.log(f"✓ Kit created successfully!")
        self.log(f"  {len(converted_samples)} samples converted")
        self.log(f"  Location: {output_path}")
        self.log(f"{'='*60}\n")
        
        self.status_label.config(text=f"Success! Kit saved to: {output_path}")
        self.create_button.config(state=tk.NORMAL)
    
    def convert_sample(self, input_path, output_path, max_length_ms=1000):
        """Convert audio to ESP32 format: 22050 Hz, 8-bit, mono
        
        Args:
            max_length_ms: Maximum sample length in milliseconds (default 1000ms = 1 sec)
                          Set to None for no limit
        """
        if not PYDUB_AVAILABLE:
            # Just copy if pydub not available
            shutil.copy2(input_path, output_path)
            return True
        
        try:
            audio = AudioSegment.from_file(input_path)
            
            # Trim to max length if specified
            if max_length_ms and len(audio) > max_length_ms:
                audio = audio[:max_length_ms]
                self.log(f"    Trimmed to {max_length_ms}ms")
            
            audio = audio.set_channels(1)  # Mono
            audio = audio.set_frame_rate(22050)  # 22kHz
            audio = audio.set_sample_width(1)  # 8-bit
            
            # Add 10ms fade-out to eliminate clicks
            audio = audio.fade_out(10)
            
            audio.export(output_path, format='wav')
            return True
        except Exception as e:
            self.log(f"  Error: {e}")
            return False
    
    def create_index_files(self, kit_folder, samples):
        """Create index files for ESP32"""
        # JSON format
        json_path = kit_folder / "kit_index.json"
        with open(json_path, 'w') as f:
            json.dump(samples, f, indent=2)
        
        # TXT format for ESP32
        txt_path = kit_folder / "kit_index.txt"
        with open(txt_path, 'w') as f:
            f.write("# ESP32 Drum Kit Index\n")
            f.write("# Format: MIDI_NOTE,FILENAME\n")
            f.write("# Sample Rate: 22050 Hz\n")
            f.write("# Bit Depth: 8-bit\n")
            f.write("# Channels: Mono\n\n")
            for midi_note, filename in sorted(samples.items()):
                f.write(f"{midi_note},{filename}\n")
        
        self.log("  ✓ Created index files")


def main():
    root = tk.Tk()
    app = DrumKitBuilder(root)
    root.mainloop()


if __name__ == "__main__":
    main()
