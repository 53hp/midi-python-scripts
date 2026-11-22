import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import numpy as np
from scipy.io import wavfile
from scipy import signal
import os
import random

class FlexibleWavetableBuilder:
    def __init__(self, root):
        self.root = root
        self.root.title("Flexible Wavetable Builder")
        self.root.geometry("700x600")
        
        # List to store wave file paths
        self.wave_files = []
        
        # Settings
        self.num_frames = tk.IntVar(value=64)
        self.samples_per_frame = tk.IntVar(value=256)
        self.apply_lowpass = tk.BooleanVar(value=False)
        self.lowpass_cutoff = tk.DoubleVar(value=0.5)
        
        self.create_widgets()
    
    def create_widgets(self):
        # Title
        title = tk.Label(self.root, text="Flexible Wavetable Builder", 
                        font=("Arial", 16, "bold"))
        title.pack(pady=10)
        
        # Instructions
        instructions = tk.Label(self.root, 
                               text="Add any number of single-cycle waveforms - they'll be evenly distributed and interpolated",
                               font=("Arial", 10))
        instructions.pack(pady=5)
        
        # Settings frame at top
        settings_frame = tk.Frame(self.root)
        settings_frame.pack(pady=10)
        
        tk.Label(settings_frame, text="Total Frames:").grid(row=0, column=0, padx=5)
        frames_entry = tk.Entry(settings_frame, textvariable=self.num_frames, width=10)
        frames_entry.grid(row=0, column=1, padx=5)
        
        tk.Label(settings_frame, text="Samples/Frame:").grid(row=0, column=2, padx=5)
        samples_entry = tk.Entry(settings_frame, textvariable=self.samples_per_frame, width=10)
        samples_entry.grid(row=0, column=3, padx=5)
        
        # Lowpass filter frame
        filter_frame = tk.Frame(self.root, relief=tk.RIDGE, borderwidth=2)
        filter_frame.pack(pady=10, padx=20, fill="x")
        
        lowpass_check = tk.Checkbutton(filter_frame, text="Apply Lowpass Filter", 
                                       variable=self.apply_lowpass,
                                       font=("Arial", 10, "bold"))
        lowpass_check.pack(anchor="w", padx=10, pady=5)
        
        cutoff_frame = tk.Frame(filter_frame)
        cutoff_frame.pack(pady=5)
        
        tk.Label(cutoff_frame, text="Cutoff (0.0-1.0):").pack(side="left", padx=5)
        cutoff_slider = tk.Scale(cutoff_frame, from_=0.1, to=1.0, resolution=0.01,
                                orient="horizontal", variable=self.lowpass_cutoff,
                                length=200)
        cutoff_slider.pack(side="left", padx=5)
        
        tk.Label(filter_frame, text="(0.5 = moderate smoothing, like WaveEdit)", 
                font=("Arial", 8, "italic")).pack(pady=2)
        
        # File list frame
        list_frame = tk.Frame(self.root)
        list_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        tk.Label(list_frame, text="Wave Files (in order):", font=("Arial", 10, "bold")).pack(anchor="w")
        
        # Listbox with scrollbar
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.file_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, 
                                       height=10, font=("Courier", 9))
        self.file_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.file_listbox.yview)
        
        # Buttons frame
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        add_btn = tk.Button(button_frame, text="Add Wave File(s)", 
                           command=self.add_files, bg="#2196F3", fg="black",
                           padx=10, pady=5)
        add_btn.grid(row=0, column=0, padx=5)
        
        remove_btn = tk.Button(button_frame, text="Remove Selected", 
                              command=self.remove_file, bg="#f44336", fg="black",
                              padx=10, pady=5)
        remove_btn.grid(row=0, column=1, padx=5)
        
        clear_btn = tk.Button(button_frame, text="Clear All", 
                             command=self.clear_files, bg="#ff9800", fg="black",
                             padx=10, pady=5)
        clear_btn.grid(row=0, column=2, padx=5)
        
        move_up_btn = tk.Button(button_frame, text="Move Up", 
                               command=self.move_up, padx=10, pady=5)
        move_up_btn.grid(row=0, column=3, padx=5)
        
        move_down_btn = tk.Button(button_frame, text="Move Down", 
                                 command=self.move_down, padx=10, pady=5)
        move_down_btn.grid(row=0, column=4, padx=5)
        
        # Progress bar
        self.progress = ttk.Progressbar(self.root, length=500, mode='determinate')
        self.progress.pack(pady=10)
        
        # Create button
        create_btn = tk.Button(self.root, text="Create Wavetable", 
                              command=self.create_wavetable,
                              bg="#4CAF50", fg="black", 
                              font=("Arial", 12, "bold"),
                              padx=20, pady=10)
        create_btn.pack(pady=10)
        
        # Status label
        self.status_label = tk.Label(self.root, text="Add wave files to begin", 
                                     font=("Arial", 9))
        self.status_label.pack(pady=5)
    
    def add_files(self):
        """Add one or more wave files"""
        filenames = filedialog.askopenfilenames(
            title="Select Wave File(s)",
            filetypes=[("Wave files", "*.wav"), ("All files", "*.*")]
        )
        
        for filename in filenames:
            if filename and filename not in self.wave_files:
                self.wave_files.append(filename)
                self.file_listbox.insert(tk.END, os.path.basename(filename))
        
        self.update_status()
    
    def remove_file(self):
        """Remove selected file from list"""
        selection = self.file_listbox.curselection()
        if selection:
            index = selection[0]
            self.file_listbox.delete(index)
            del self.wave_files[index]
            self.update_status()
    
    def clear_files(self):
        """Clear all files"""
        self.file_listbox.delete(0, tk.END)
        self.wave_files = []
        self.update_status()
    
    def move_up(self):
        """Move selected item up in list"""
        selection = self.file_listbox.curselection()
        if selection and selection[0] > 0:
            index = selection[0]
            # Swap in wave_files list
            self.wave_files[index], self.wave_files[index-1] = \
                self.wave_files[index-1], self.wave_files[index]
            # Update listbox
            item = self.file_listbox.get(index)
            self.file_listbox.delete(index)
            self.file_listbox.insert(index-1, item)
            self.file_listbox.selection_set(index-1)
    
    def move_down(self):
        """Move selected item down in list"""
        selection = self.file_listbox.curselection()
        if selection and selection[0] < len(self.wave_files) - 1:
            index = selection[0]
            # Swap in wave_files list
            self.wave_files[index], self.wave_files[index+1] = \
                self.wave_files[index+1], self.wave_files[index]
            # Update listbox
            item = self.file_listbox.get(index)
            self.file_listbox.delete(index)
            self.file_listbox.insert(index+1, item)
            self.file_listbox.selection_set(index+1)
    
    def update_status(self):
        """Update status label with file count"""
        count = len(self.wave_files)
        if count == 0:
            self.status_label.config(text="Add wave files to begin")
        elif count == 1:
            self.status_label.config(text="1 wave file added (need at least 2)")
        else:
            frames = self.num_frames.get()
            spacing = frames / count
            self.status_label.config(
                text=f"{count} wave files added - keyframes every ~{spacing:.1f} frames"
            )
    
    def get_filename_prefix(self, filepath):
        """Extract first 3 letters from filename (without extension)"""
        basename = os.path.basename(filepath)
        name_without_ext = os.path.splitext(basename)[0]
        return name_without_ext[:3].lower()
    
    def generate_output_filename(self):
        """Generate filename from input files"""
        num_files = len(self.wave_files)
        frames = self.num_frames.get()
        samples = self.samples_per_frame.get()
        
        if num_files <= 4:
            # Short enough to include all prefixes
            prefixes = [self.get_filename_prefix(f) for f in self.wave_files]
            prefix_str = "-".join(prefixes)
        else:
            # Many files: use format like "8wavessin23"
            first_prefix = self.get_filename_prefix(self.wave_files[0])
            random_num = random.randint(10, 99)
            prefix_str = f"{num_files}waves{first_prefix}{random_num}"
        
        # Add filter indicator if enabled
        if self.apply_lowpass.get():
            cutoff = self.lowpass_cutoff.get()
            prefix_str += f"_lp{int(cutoff*100)}"
        
        filename = f"{prefix_str}_{frames}f_{samples}s.wav"
        return filename
    
    def apply_lowpass_filter(self, waveform, cutoff):
        """Apply a lowpass filter to a single waveform"""
        # Design a Butterworth lowpass filter
        # cutoff is normalized frequency (0 to 1, where 1 is Nyquist)
        order = 4  # Filter order
        b, a = signal.butter(order, cutoff, btype='low')
        
        # Apply the filter
        filtered = signal.filtfilt(b, a, waveform)
        
        return filtered
    
    def load_wave(self, filepath):
        """Load a wave file and return normalized samples"""
        try:
            rate, data = wavfile.read(filepath)
            
            # Convert to mono if stereo
            if len(data.shape) > 1:
                data = data[:, 0]
            
            # Convert to float and normalize to -1.0 to 1.0
            if data.dtype == np.int16:
                data = data.astype(np.float32) / 32768.0
            elif data.dtype == np.int32:
                data = data.astype(np.float32) / 2147483648.0
            else:
                data = data.astype(np.float32)
            
            return rate, data
        except Exception as e:
            raise Exception(f"Error loading {os.path.basename(filepath)}: {str(e)}")
    
    def resample_wave(self, wave, target_length):
        """Resample wave to target length"""
        if len(wave) == target_length:
            return wave
        
        x_old = np.linspace(0, 1, len(wave))
        x_new = np.linspace(0, 1, target_length)
        return np.interp(x_new, x_old, wave)
    
    def interpolate_frames(self, waveforms, num_frames, samples_per_frame):
        """Create wavetable by interpolating between any number of keyframes"""
        wavetable = np.zeros((num_frames, samples_per_frame), dtype=np.float32)
        
        num_waves = len(waveforms)
        
        # Calculate keyframe positions (evenly distributed through first 63 frames)
        keyframe_positions = []
        for i in range(num_waves):
            pos = int((i / (num_waves - 1)) * (num_frames - 1))
            keyframe_positions.append(pos)
        
        # Add the looping position
        keyframe_positions.append(num_frames - 1)
        
        # Add first wave again for seamless loop
        keyframes = waveforms + [waveforms[0]]
        
        # Fill in frames 0 through 62
        for frame_idx in range(num_frames - 1):
            self.progress['value'] = (frame_idx / num_frames) * 50  # First 50% of progress
            self.root.update_idletasks()
            
            # Find which keyframes to interpolate between
            for i in range(len(keyframe_positions) - 1):
                start_pos = keyframe_positions[i]
                end_pos = keyframe_positions[i + 1]
                
                if start_pos <= frame_idx <= end_pos:
                    # Calculate interpolation factor
                    if end_pos == start_pos:
                        factor = 0
                    else:
                        factor = (frame_idx - start_pos) / (end_pos - start_pos)
                    
                    # Linear interpolation
                    wavetable[frame_idx] = (1 - factor) * keyframes[i] + factor * keyframes[i + 1]
                    break
        
        # Apply lowpass filter BEFORE copying frame 0 to frame 63
        if self.apply_lowpass.get():
            self.status_label.config(text="Applying lowpass filter to all frames...")
            self.root.update()
            
            cutoff = self.lowpass_cutoff.get()
            # Only filter frames 0 through 62
            for frame_idx in range(num_frames - 1):
                self.progress['value'] = 50 + (frame_idx / num_frames) * 50  # Second 50% of progress
                self.root.update_idletasks()
                
                wavetable[frame_idx] = self.apply_lowpass_filter(wavetable[frame_idx], cutoff)
        
        # EXPLICITLY copy filtered frame 0 to frame 63 for perfect loop
        # This happens AFTER filtering so they're guaranteed identical
        wavetable[num_frames - 1] = wavetable[0].copy()
        
        self.progress['value'] = 100
        self.root.update_idletasks()
        
        return wavetable
    
    def create_wavetable(self):
        # Validate inputs
        if len(self.wave_files) < 2:
            messagebox.showerror("Error", "Please add at least 2 wave files")
            return
        
        try:
            self.status_label.config(text="Loading wave files...")
            self.root.update()
            
            # Load all waves
            waveforms = []
            sample_rate = None
            
            for i, filepath in enumerate(self.wave_files):
                rate, wave = self.load_wave(filepath)
                
                if sample_rate is None:
                    sample_rate = rate
                
                # Resample to target length
                samples = self.samples_per_frame.get()
                wave = self.resample_wave(wave, samples)
                waveforms.append(wave)
                
                self.status_label.config(text=f"Loading wave files... {i+1}/{len(self.wave_files)}")
                self.root.update()
            
            self.status_label.config(text="Interpolating frames...")
            self.root.update()
            
            # Create wavetable (with optional filtering)
            wavetable = self.interpolate_frames(waveforms, self.num_frames.get(), 
                                               self.samples_per_frame.get())
            
            # Flatten for saving
            wavetable_flat = wavetable.flatten()
            
            # Convert to int16
            wavetable_int16 = (wavetable_flat * 32767).astype(np.int16)
            
            # Generate filename
            suggested_filename = self.generate_output_filename()
            input_dir = os.path.dirname(self.wave_files[0])
            
            # Ask where to save
            output_path = filedialog.asksaveasfilename(
                title="Save Wavetable As",
                initialfile=suggested_filename,
                initialdir=input_dir,
                defaultextension=".wav",
                filetypes=[("Wave files", "*.wav")]
            )
            
            if output_path:
                self.status_label.config(text="Saving wavetable...")
                self.root.update()
                
                wavfile.write(output_path, sample_rate, wavetable_int16)
                
                file_size_kb = len(wavetable_int16) * 2 / 1024
                
                filter_msg = ""
                if self.apply_lowpass.get():
                    filter_msg = f"\nLowpass filter: {self.lowpass_cutoff.get():.2f}"
                
                self.progress['value'] = 100
                self.status_label.config(text=f"Success! Saved to {os.path.basename(output_path)}")
                
                messagebox.showinfo("Success", 
                                   f"Wavetable created successfully!\n\n"
                                   f"Source waves: {len(self.wave_files)}\n"
                                   f"Frames: {self.num_frames.get()}\n"
                                   f"Samples per frame: {self.samples_per_frame.get()}"
                                   f"{filter_msg}\n"
                                   f"File size: {file_size_kb:.1f} KB\n"
                                   f"File: {os.path.basename(output_path)}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create wavetable:\n{str(e)}")
            self.status_label.config(text="Error occurred")
        finally:
            self.progress['value'] = 0

if __name__ == "__main__":
    root = tk.Tk()
    app = FlexibleWavetableBuilder(root)
    root.mainloop()