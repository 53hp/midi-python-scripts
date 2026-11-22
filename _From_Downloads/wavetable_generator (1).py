import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import numpy as np
from scipy.io import wavfile
import os
import random

class FlexibleWavetableBuilder:
    def __init__(self, root):
        self.root = root
        self.root.title("Wavetable Builder (WAV + Arduino)")
        self.root.geometry("700x550")
        
        # List to store wave file paths
        self.wave_files = []
        
        # Settings
        self.num_frames = tk.IntVar(value=64)
        self.samples_per_frame = tk.IntVar(value=256)  # WaveEdit standard
        
        self.create_widgets()
    
    def create_widgets(self):
        # Title
        title = tk.Label(self.root, text="Wavetable Builder (WAV + Arduino .h)", 
                        font=("Arial", 16, "bold"))
        title.pack(pady=10)
        
        # Instructions
        instructions = tk.Label(self.root, 
                               text="Add any number of single-cycle waveforms - they'll be evenly distributed and interpolated\n"
                                    "Creates BOTH .wav (for WaveEdit) and .h (for Arduino) files!\n"
                                    "(WaveEdit standard: 64 frames × 256 samples per frame)",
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
        
        # Frame for wave file list
        list_frame = tk.LabelFrame(self.root, text="Wave Files (in order)", padx=10, pady=10)
        list_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Listbox with scrollbar
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.file_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, height=10)
        self.file_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.file_listbox.yview)
        
        # Buttons frame
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        add_btn = tk.Button(button_frame, text="Add Wave File", command=self.add_wave_file, 
                           bg="#4CAF50", fg="white", padx=20, pady=5)
        add_btn.grid(row=0, column=0, padx=5)
        
        remove_btn = tk.Button(button_frame, text="Remove Selected", command=self.remove_wave_file, 
                              bg="#f44336", fg="white", padx=20, pady=5)
        remove_btn.grid(row=0, column=1, padx=5)
        
        clear_btn = tk.Button(button_frame, text="Clear All", command=self.clear_all, 
                             bg="#ff9800", fg="white", padx=20, pady=5)
        clear_btn.grid(row=0, column=2, padx=5)
        
        # Generate button
        generate_btn = tk.Button(self.root, text="Generate Wavetable", 
                                command=self.generate_wavetable,
                                bg="#2196F3", fg="white", font=("Arial", 12, "bold"),
                                padx=30, pady=10)
        generate_btn.pack(pady=20)
        
        # Status label
        self.status_label = tk.Label(self.root, text="Add at least 2 wave files to begin", 
                                     font=("Arial", 10), fg="gray")
        self.status_label.pack(pady=5)
    
    def add_wave_file(self):
        filename = filedialog.askopenfilename(
            title="Select a WAV file",
            filetypes=[("WAV files", "*.wav"), ("All files", "*.*")]
        )
        if filename:
            self.wave_files.append(filename)
            self.file_listbox.insert(tk.END, os.path.basename(filename))
            self.update_status()
    
    def remove_wave_file(self):
        selection = self.file_listbox.curselection()
        if selection:
            index = selection[0]
            self.wave_files.pop(index)
            self.file_listbox.delete(index)
            self.update_status()
    
    def clear_all(self):
        self.wave_files.clear()
        self.file_listbox.delete(0, tk.END)
        self.update_status()
    
    def update_status(self):
        num_files = len(self.wave_files)
        if num_files == 0:
            self.status_label.config(text="Add at least 2 wave files to begin", fg="gray")
        elif num_files == 1:
            self.status_label.config(text="Add at least 1 more wave file", fg="orange")
        else:
            self.status_label.config(text=f"Ready to generate with {num_files} keyframes", fg="green")
    
    def load_and_normalize_wave(self, filepath, target_length):
        """Load a WAV file and normalize it to target length"""
        try:
            sample_rate, data = wavfile.read(filepath)
            
            # Convert to mono if stereo
            if len(data.shape) > 1:
                data = data.mean(axis=1)
            
            # Convert to float and normalize to -1 to 1
            if data.dtype == np.int16:
                data = data.astype(np.float32) / 32768.0
            elif data.dtype == np.int32:
                data = data.astype(np.float32) / 2147483648.0
            elif data.dtype == np.uint8:
                data = (data.astype(np.float32) - 128) / 128.0
            
            # Resample to target length if needed
            if len(data) != target_length:
                # Simple linear interpolation resampling
                x_old = np.linspace(0, 1, len(data))
                x_new = np.linspace(0, 1, target_length)
                data = np.interp(x_new, x_old, data)
            
            return data
            
        except Exception as e:
            raise Exception(f"Error loading {os.path.basename(filepath)}: {str(e)}")
    
    def interpolate_frames(self, keyframes, num_frames):
        """
        Interpolate between keyframes to create all frames.
        Ensures perfect loop by making last frame equal to first frame.
        """
        num_keyframes = len(keyframes)
        samples_per_frame = len(keyframes[0])
        
        # Calculate keyframe positions (evenly distributed, INCLUDING position at end that equals start)
        keyframe_positions = np.linspace(0, num_frames, num_keyframes + 1)[:-1]  # Exclude the last position
        
        # Create output array - Note: we generate num_frames, but frame[num_frames-1] = frame[0]
        frames = np.zeros((num_frames, samples_per_frame))
        
        for frame_idx in range(num_frames - 1):  # Generate all except the last frame
            # Find which keyframes to interpolate between
            for kf_idx in range(num_keyframes):
                next_kf_idx = (kf_idx + 1) % num_keyframes
                
                if keyframe_positions[kf_idx] <= frame_idx < keyframe_positions[next_kf_idx]:
                    # Interpolate between keyframe kf_idx and next_kf_idx
                    t = (frame_idx - keyframe_positions[kf_idx]) / (keyframe_positions[next_kf_idx] - keyframe_positions[kf_idx])
                    frames[frame_idx] = (1 - t) * keyframes[kf_idx] + t * keyframes[next_kf_idx]
                    break
            else:
                # Handle the wrap-around case (last section back to first keyframe)
                last_kf_pos = keyframe_positions[-1]
                if frame_idx >= last_kf_pos:
                    t = (frame_idx - last_kf_pos) / (num_frames - last_kf_pos)
                    frames[frame_idx] = (1 - t) * keyframes[-1] + t * keyframes[0]
        
        # CRITICAL: Make the last frame exactly equal to the first frame for perfect looping
        frames[num_frames - 1] = frames[0].copy()
        
        return frames
    
    def generate_wavetable(self):
        if len(self.wave_files) < 2:
            messagebox.showerror("Error", "Please add at least 2 wave files")
            return
        
        try:
            num_frames = self.num_frames.get()
            samples_per_frame = self.samples_per_frame.get()
            
            self.status_label.config(text="Loading wave files...", fg="blue")
            self.root.update()
            
            # Load all wave files
            keyframes = []
            for filepath in self.wave_files:
                wave_data = self.load_and_normalize_wave(filepath, samples_per_frame)
                keyframes.append(wave_data)
            
            self.status_label.config(text="Interpolating frames...", fg="blue")
            self.root.update()
            
            # Interpolate between keyframes
            all_frames = self.interpolate_frames(keyframes, num_frames)
            
            # Flatten all frames into one long array for WAV file
            wavetable = all_frames.flatten()
            
            # Convert back to 16-bit integer
            wavetable_int16 = np.clip(wavetable * 32767, -32768, 32767).astype(np.int16)
            
            # Also reshape for header file
            wavetable_int16_frames = wavetable_int16.reshape(num_frames, samples_per_frame)
            
            # Generate filename from first 3 letters of each input file
            name_parts = []
            for filepath in self.wave_files[:3]:  # Use first 3 files for name
                basename = os.path.basename(filepath)
                name_without_ext = os.path.splitext(basename)[0]
                name_parts.append(name_without_ext[:3].upper())
            
            if len(self.wave_files) > 3:
                name_parts.append(f"+{len(self.wave_files)-3}")
            
            output_filename = f"{'_'.join(name_parts)}_F{num_frames}_S{samples_per_frame}.wav"
            
            # Ask user where to save
            output_path = filedialog.asksaveasfilename(
                defaultextension=".wav",
                initialfile=output_filename,
                filetypes=[("WAV files", "*.wav"), ("All files", "*.*")]
            )
            
            if output_path:
                # Save as WAV file
                wavfile.write(output_path, 44100, wavetable_int16)
                
                # Also generate .h header file
                self.status_label.config(text="Generating .h header file...", fg="blue")
                self.root.update()
                
                # Create .h filename from .wav filename
                h_output_path = os.path.splitext(output_path)[0] + ".h"
                
                # Generate wavetable name from filename
                base_name = os.path.splitext(os.path.basename(output_path))[0]
                # Clean up name for C variable
                wavetable_name = ''.join(c if c.isalnum() or c == '_' else '_' for c in base_name)
                if wavetable_name[0].isdigit():
                    wavetable_name = 'wt_' + wavetable_name
                
                # Write header file
                self.write_header_file(h_output_path, wavetable_name, wavetable_int16_frames, num_frames, samples_per_frame)
                
                self.status_label.config(
                    text=f"✓ Generated: {os.path.basename(output_path)} + .h file", 
                    fg="green"
                )
                messagebox.showinfo(
                    "Success", 
                    f"Wavetable generated successfully!\n\n"
                    f"Created:\n"
                    f"  • {os.path.basename(output_path)} (for WaveEdit)\n"
                    f"  • {os.path.basename(h_output_path)} (for Arduino)\n\n"
                    f"Frames: {num_frames}\n"
                    f"Samples per frame: {samples_per_frame}\n"
                    f"Total samples: {len(wavetable_int16)}\n"
                    f"WAV file size: {len(wavetable_int16) * 2} bytes"
                )
            else:
                self.status_label.config(text="Cancelled", fg="gray")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate wavetable:\n\n{str(e)}")
            self.status_label.config(text="Error occurred", fg="red")
    
    def write_header_file(self, output_path, wavetable_name, wavetable_data, frames, samples_per_frame):
        """Write the C header file for Arduino"""
        with open(output_path, 'w') as f:
            # Header guards
            guard_name = wavetable_name.upper() + "_H"
            f.write(f"#ifndef {guard_name}\n")
            f.write(f"#define {guard_name}\n\n")
            f.write("#include <Arduino.h>\n\n")
            
            # Dimensions
            f.write(f"#define FRAMES {frames}\n")
            f.write(f"#define FRAME_SIZE {samples_per_frame}\n\n")
            
            # Array declaration
            f.write(f"const int16_t {wavetable_name}[1][{frames}][{samples_per_frame}] PROGMEM = {{\n")
            f.write("  {\n")
            
            # Write frames
            for frame_idx in range(frames):
                f.write(f"    // Frame {frame_idx}\n")
                f.write("    {\n      ")
                
                # Write samples (16 per line for readability)
                for sample_idx in range(samples_per_frame):
                    sample_value = int(wavetable_data[frame_idx][sample_idx])
                    f.write(f"{sample_value}")
                    
                    if sample_idx < samples_per_frame - 1:
                        f.write(",")
                        if (sample_idx + 1) % 16 == 0:
                            f.write("\n      ")
                        else:
                            f.write(" ")
                
                # Close frame
                if frame_idx < frames - 1:
                    f.write("\n    },\n")
                else:
                    f.write("\n    }\n")
            
            # Close array and header
            f.write("  }\n")
            f.write("};\n\n")
            f.write(f"#endif // {guard_name}\n")

def main():
    root = tk.Tk()
    app = FlexibleWavetableBuilder(root)
    root.mainloop()

if __name__ == "__main__":
    main()
