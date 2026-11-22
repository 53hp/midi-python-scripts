import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import numpy as np
from scipy.io import wavfile
import os

class WavetableBuilder:
    def __init__(self, root):
        self.root = root
        self.root.title("Wavetable Keyframe Interpolator")
        self.root.geometry("600x400")
        
        # File paths
        self.wave1_path = tk.StringVar()
        self.wave2_path = tk.StringVar()
        self.wave3_path = tk.StringVar()
        
        # Number of frames - CHANGED DEFAULT TO 64
        self.num_frames = tk.IntVar(value=64)
        self.samples_per_frame = tk.IntVar(value=2048)
        
        self.create_widgets()
    
    def create_widgets(self):
        # Title
        title = tk.Label(self.root, text="Wavetable Keyframe Interpolator", 
                        font=("Arial", 16, "bold"))
        title.pack(pady=10)
        
        # Instructions
        instructions = tk.Label(self.root, 
                               text="Select 3 single-cycle waveforms to create a seamlessly looping wavetable\n(Optimized for ESP32: 64 frames × 2048 samples)",
                               font=("Arial", 10))
        instructions.pack(pady=5)
        
        # Frame for file selection
        file_frame = tk.Frame(self.root)
        file_frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Wave 1 (Start & End)
        self.create_file_row(file_frame, "Wave 1 (Start/End):", self.wave1_path, 0)
        
        # Wave 2 (1/3 mark)
        self.create_file_row(file_frame, "Wave 2 (1/3 mark):", self.wave2_path, 1)
        
        # Wave 3 (2/3 mark)
        self.create_file_row(file_frame, "Wave 3 (2/3 mark):", self.wave3_path, 2)
        
        # Settings frame
        settings_frame = tk.Frame(self.root)
        settings_frame.pack(pady=10)
        
        tk.Label(settings_frame, text="Total Frames:").grid(row=0, column=0, padx=5)
        frames_entry = tk.Entry(settings_frame, textvariable=self.num_frames, width=10)
        frames_entry.grid(row=0, column=1, padx=5)
        
        tk.Label(settings_frame, text="Samples/Frame:").grid(row=0, column=2, padx=5)
        samples_entry = tk.Entry(settings_frame, textvariable=self.samples_per_frame, width=10)
        samples_entry.grid(row=0, column=3, padx=5)
        
        # Progress bar
        self.progress = ttk.Progressbar(self.root, length=400, mode='determinate')
        self.progress.pack(pady=10)
        
        # Create button
        create_btn = tk.Button(self.root, text="Create Wavetable", 
                              command=self.create_wavetable,
                              bg="#4CAF50", fg="white", 
                              font=("Arial", 12, "bold"),
                              padx=20, pady=10)
        create_btn.pack(pady=10)
        
        # Status label
        self.status_label = tk.Label(self.root, text="Ready (Default: 64 frames for ESP32)", 
                                     font=("Arial", 9))
        self.status_label.pack(pady=5)
    
    def create_file_row(self, parent, label_text, var, row):
        tk.Label(parent, text=label_text, font=("Arial", 10)).grid(row=row, column=0, 
                                                                    sticky="w", pady=10)
        
        entry = tk.Entry(parent, textvariable=var, width=40)
        entry.grid(row=row, column=1, padx=10)
        
        browse_btn = tk.Button(parent, text="Browse", 
                              command=lambda: self.browse_file(var))
        browse_btn.grid(row=row, column=2)
    
    def browse_file(self, var):
        filename = filedialog.askopenfilename(
            title="Select Wave File",
            filetypes=[("Wave files", "*.wav"), ("All files", "*.*")]
        )
        if filename:
            var.set(filename)
    
    def get_filename_prefix(self, filepath):
        """Extract first 3 letters from filename (without extension)"""
        basename = os.path.basename(filepath)
        name_without_ext = os.path.splitext(basename)[0]
        # Get first 3 characters, convert to lowercase
        return name_without_ext[:3].lower()
    
    def generate_output_filename(self):
        """Generate filename from input files and settings"""
        # Get first 3 letters of each file
        prefix1 = self.get_filename_prefix(self.wave1_path.get())
        prefix2 = self.get_filename_prefix(self.wave2_path.get())
        prefix3 = self.get_filename_prefix(self.wave3_path.get())
        
        # Get settings
        frames = self.num_frames.get()
        samples = self.samples_per_frame.get()
        
        # Build filename: sin-tri-squ_64f_2048s.wav
        filename = f"{prefix1}-{prefix2}-{prefix3}_{frames}f_{samples}s.wav"
        
        return filename
    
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
            raise Exception(f"Error loading {filepath}: {str(e)}")
    
    def resample_wave(self, wave, target_length):
        """Resample wave to target length"""
        if len(wave) == target_length:
            return wave
        
        x_old = np.linspace(0, 1, len(wave))
        x_new = np.linspace(0, 1, target_length)
        return np.interp(x_new, x_old, wave)
    
    def interpolate_frames(self, wave1, wave2, wave3, num_frames, samples_per_frame):
        """Create wavetable by interpolating between keyframes"""
        wavetable = np.zeros((num_frames, samples_per_frame), dtype=np.float32)
        
        # Keyframe positions
        keyframe_pos = [0, num_frames // 3, (num_frames * 2) // 3, num_frames - 1]
        keyframes = [wave1, wave2, wave3, wave1]  # Loop back to wave1
        
        # Fill in all frames
        for i in range(num_frames):
            self.progress['value'] = (i / num_frames) * 100
            self.root.update_idletasks()
            
            # Find which keyframes to interpolate between
            for j in range(len(keyframe_pos) - 1):
                if keyframe_pos[j] <= i <= keyframe_pos[j + 1]:
                    # Calculate interpolation factor
                    start_frame = keyframe_pos[j]
                    end_frame = keyframe_pos[j + 1]
                    
                    if end_frame == start_frame:
                        factor = 0
                    else:
                        factor = (i - start_frame) / (end_frame - start_frame)
                    
                    # Linear interpolation between keyframes
                    wavetable[i] = (1 - factor) * keyframes[j] + factor * keyframes[j + 1]
                    break
        
        return wavetable
    
    def create_wavetable(self):
        # Validate inputs
        if not self.wave1_path.get() or not self.wave2_path.get() or not self.wave3_path.get():
            messagebox.showerror("Error", "Please select all 3 wave files")
            return
        
        try:
            self.status_label.config(text="Loading wave files...")
            self.root.update()
            
            # Load all waves
            rate1, wave1 = self.load_wave(self.wave1_path.get())
            rate2, wave2 = self.load_wave(self.wave2_path.get())
            rate3, wave3 = self.load_wave(self.wave3_path.get())
            
            # Use the sample rate from first file
            sample_rate = rate1
            
            # Resample all to target length
            samples = self.samples_per_frame.get()
            wave1 = self.resample_wave(wave1, samples)
            wave2 = self.resample_wave(wave2, samples)
            wave3 = self.resample_wave(wave3, samples)
            
            self.status_label.config(text="Interpolating frames...")
            self.root.update()
            
            # Create wavetable
            wavetable = self.interpolate_frames(wave1, wave2, wave3, 
                                               self.num_frames.get(), samples)
            
            # Flatten for saving (stack all frames vertically)
            wavetable_flat = wavetable.flatten()
            
            # Convert to int16 for saving
            wavetable_int16 = (wavetable_flat * 32767).astype(np.int16)
            
            # Generate auto filename
            suggested_filename = self.generate_output_filename()
            
            # Get directory from first input file
            input_dir = os.path.dirname(self.wave1_path.get())
            suggested_path = os.path.join(input_dir, suggested_filename)
            
            # Ask where to save (with suggested filename)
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
                
                # Calculate file size
                file_size_kb = len(wavetable_int16) * 2 / 1024  # 2 bytes per int16
                
                self.progress['value'] = 100
                self.status_label.config(text=f"Success! Saved to {os.path.basename(output_path)}")
                messagebox.showinfo("Success", 
                                   f"Wavetable created successfully!\n\n"
                                   f"Frames: {self.num_frames.get()}\n"
                                   f"Samples per frame: {samples}\n"
                                   f"File size: {file_size_kb:.1f} KB\n"
                                   f"File: {os.path.basename(output_path)}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create wavetable:\n{str(e)}")
            self.status_label.config(text="Error occurred")
        finally:
            self.progress['value'] = 0

if __name__ == "__main__":
    root = tk.Tk()
    app = WavetableBuilder(root)
    root.mainloop()