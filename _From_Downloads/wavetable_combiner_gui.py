import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import numpy as np
import soundfile as sf

class WavetableCombinerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Wavetable Combiner - 12 Wavetables")
        self.root.geometry("700x600")
        
        # Store file paths
        self.wavetable_files = [None] * 12
        self.file_labels = []
        
        # Main title
        title = tk.Label(root, text="ESP32 Healing Drone - Wavetable Combiner", 
                        font=("Arial", 16, "bold"))
        title.pack(pady=10)
        
        # Instructions
        instructions = tk.Label(root, text="Select 12 wavetable .wav files (64 frames × 256 samples each)",
                               font=("Arial", 10))
        instructions.pack(pady=5)
        
        # Create scrollable frame for file selection
        canvas = tk.Canvas(root, height=350)
        scrollbar = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Create 12 file selection rows
        for i in range(12):
            self.create_file_row(scrollable_frame, i)
        
        canvas.pack(side="left", fill="both", expand=True, padx=10)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons frame
        button_frame = tk.Frame(root)
        button_frame.pack(pady=20)
        
        # Clear all button
        clear_btn = tk.Button(button_frame, text="Clear All", 
                             command=self.clear_all, width=15)
        clear_btn.pack(side="left", padx=5)
        
        # Generate button
        generate_btn = tk.Button(button_frame, text="Generate wavetables.h", 
                                command=self.generate_header,
                                bg="#4CAF50", fg="white", 
                                font=("Arial", 12, "bold"),
                                width=20)
        generate_btn.pack(side="left", padx=5)
        
        # Status label
        self.status_label = tk.Label(root, text="", font=("Arial", 10))
        self.status_label.pack(pady=5)
    
    def create_file_row(self, parent, index):
        """Create a row for selecting a wavetable file"""
        row_frame = tk.Frame(parent, relief=tk.RIDGE, borderwidth=1)
        row_frame.pack(fill="x", padx=5, pady=3)
        
        # Wavetable number label
        num_label = tk.Label(row_frame, text=f"Wavetable {index + 1}:", 
                            width=12, anchor="w", font=("Arial", 10, "bold"))
        num_label.pack(side="left", padx=5, pady=5)
        
        # File path label
        file_label = tk.Label(row_frame, text="No file selected", 
                            width=40, anchor="w", fg="gray")
        file_label.pack(side="left", padx=5)
        self.file_labels.append(file_label)
        
        # Browse button
        browse_btn = tk.Button(row_frame, text="Browse", 
                              command=lambda i=index: self.browse_file(i),
                              width=10)
        browse_btn.pack(side="left", padx=5)
        
        # Clear button
        clear_btn = tk.Button(row_frame, text="✕", 
                             command=lambda i=index: self.clear_file(i),
                             width=3, fg="red")
        clear_btn.pack(side="left", padx=2)
    
    def browse_file(self, index):
        """Open file browser for selecting a wavetable"""
        filename = filedialog.askopenfilename(
            title=f"Select Wavetable {index + 1}",
            filetypes=[("WAV files", "*.wav"), ("All files", "*.*")]
        )
        
        if filename:
            self.wavetable_files[index] = filename
            # Show just the filename, not full path
            display_name = os.path.basename(filename)
            if len(display_name) > 40:
                display_name = display_name[:37] + "..."
            self.file_labels[index].config(text=display_name, fg="black")
            self.update_status()
    
    def clear_file(self, index):
        """Clear a selected file"""
        self.wavetable_files[index] = None
        self.file_labels[index].config(text="No file selected", fg="gray")
        self.update_status()
    
    def clear_all(self):
        """Clear all selected files"""
        for i in range(12):
            self.clear_file(i)
    
    def update_status(self):
        """Update status label"""
        count = sum(1 for f in self.wavetable_files if f is not None)
        self.status_label.config(text=f"Files selected: {count}/12")
    
    def read_wavetable(self, filepath):
        """Read a wavetable file and extract frames"""
        try:
            audio, samplerate = sf.read(filepath)
            
            # Convert to mono if stereo
            if len(audio.shape) > 1:
                audio = audio[:, 0]
            
            # Expected length: 64 frames × 256 samples = 16384 samples
            expected_length = 64 * 256
            
            if len(audio) < expected_length:
                audio = np.pad(audio, (0, expected_length - len(audio)), mode='constant')
            elif len(audio) > expected_length:
                audio = audio[:expected_length]
            
            # Normalize to -1.0 to 1.0
            if np.max(np.abs(audio)) > 0:
                audio = audio / np.max(np.abs(audio))
            
            # Convert to int16 range (-32768 to 32767)
            audio_int16 = (audio * 32767).astype(np.int16)
            
            # Reshape into 64 frames × 256 samples
            frames = audio_int16.reshape(64, 256)
            
            return frames
            
        except Exception as e:
            messagebox.showerror("Error", f"Error reading {os.path.basename(filepath)}:\n{e}")
            return None
    
    def generate_sine_wavetable(self):
        """Generate a sine wave wavetable as placeholder"""
        sine_frames = np.zeros((64, 256), dtype=np.int16)
        for frame in range(64):
            for sample in range(256):
                sine_frames[frame, sample] = int(32767 * np.sin(2 * np.pi * sample / 256))
        return sine_frames
    
    def generate_header(self):
        """Generate the wavetables.h header file"""
        # Check if at least some files are selected
        count = sum(1 for f in self.wavetable_files if f is not None)
        
        if count == 0:
            messagebox.showwarning("No Files", "Please select at least one wavetable file!")
            return
        
        # Ask for output location
        output_path = filedialog.asksaveasfilename(
            defaultextension=".h",
            filetypes=[("Header files", "*.h"), ("All files", "*.*")],
            initialfile="wavetables.h",
            title="Save wavetables.h"
        )
        
        if not output_path:
            return
        
        # Read all wavetables
        wavetables = []
        for i, filepath in enumerate(self.wavetable_files):
            if filepath and os.path.exists(filepath):
                self.status_label.config(text=f"Reading wavetable {i+1}...")
                self.root.update()
                frames = self.read_wavetable(filepath)
                if frames is not None:
                    wavetables.append(frames)
                else:
                    wavetables.append(self.generate_sine_wavetable())
            else:
                # Use sine wave for empty slots
                wavetables.append(self.generate_sine_wavetable())
        
        # Generate header file
        self.status_label.config(text="Writing header file...")
        self.root.update()
        
        try:
            with open(output_path, 'w') as f:
                f.write("// Wavetables for ESP32 Healing Drone Synth\n")
                f.write("// 12 wavetables, each with 64 frames of 256 samples\n\n")
                f.write("#ifndef WAVETABLES_H\n")
                f.write("#define WAVETABLES_H\n\n")
                f.write("#include <Arduino.h>\n\n")
                f.write("#define NUM_WAVETABLES 12\n")
                f.write("#define FRAMES 64\n")
                f.write("#define FRAME_SIZE 256\n\n")
                f.write("const int16_t wavetable[NUM_WAVETABLES][FRAMES][FRAME_SIZE] PROGMEM = {\n")
                
                # Write each wavetable
                for wt_idx, wavetable in enumerate(wavetables):
                    f.write(f"  // Wavetable {wt_idx}\n")
                    f.write("  {\n")
                    
                    for frame_idx in range(64):
                        f.write("    {")
                        for sample_idx in range(256):
                            value = wavetable[frame_idx, sample_idx]
                            f.write(f"{value}")
                            if sample_idx < 255:
                                f.write(",")
                            if (sample_idx + 1) % 16 == 0 and sample_idx < 255:
                                f.write("\n     ")
                        f.write("}")
                        if frame_idx < 63:
                            f.write(",\n")
                        else:
                            f.write("\n")
                    
                    f.write("  }")
                    if wt_idx < 11:
                        f.write(",\n")
                    else:
                        f.write("\n")
                
                f.write("};\n\n")
                f.write("#endif // WAVETABLES_H\n")
            
            file_size = os.path.getsize(output_path) / 1024
            self.status_label.config(text=f"Success! Generated {os.path.basename(output_path)} ({file_size:.1f} KB)")
            messagebox.showinfo("Success", 
                              f"Successfully generated wavetables.h!\n\n"
                              f"File: {output_path}\n"
                              f"Size: {file_size:.1f} KB\n"
                              f"Wavetables: 12\n\n"
                              f"Replace your old wavetables.h with this file.")
        
        except Exception as e:
            messagebox.showerror("Error", f"Error generating header file:\n{e}")
            self.status_label.config(text="Error generating file!")

if __name__ == '__main__':
    root = tk.Tk()
    app = WavetableCombinerGUI(root)
    root.mainloop()
