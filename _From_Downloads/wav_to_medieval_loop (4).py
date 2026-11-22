"""
WAV to Medieval Looping Instrument Converter
Converts WAV files to 2-second looping samples for Medieval (EP-1320)
- Crops to 2 seconds max (keeps shorter samples as-is)
- Creates crossfade loop points for seamless looping
- 46.875 kHz sample rate (Medieval's native rate)
- 16-bit depth, Mono
Perfect for creating instrument sounds that loop like synths!
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading

# Set FFmpeg path for Mac (Homebrew installation) BEFORE importing pydub
os.environ["PATH"] += os.pathsep + "/opt/homebrew/bin"

from pydub import AudioSegment
from pydub.utils import which

# Double-check FFmpeg paths are set correctly
AudioSegment.converter = "/opt/homebrew/bin/ffmpeg"
AudioSegment.ffprobe = "/opt/homebrew/bin/ffprobe"

class WAVToMedievalLoopConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("WAV to Medieval Looping Instrument Converter")
        self.root.geometry("650x450")
        
        # Folder path variable
        self.folder_path = tk.StringVar()
        
        # Create GUI elements
        self.create_widgets()
        
    def create_widgets(self):
        # Title label
        title_label = tk.Label(
            self.root, 
            text="Medieval Looping Instrument Converter", 
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=20)
        
        # Instructions
        instructions = tk.Label(
            self.root,
            text="Converts WAV files to 3-second looping instruments for Medieval\n"
                 "46.875 kHz, 16-bit, Mono with crossfade loop points",
            wraplength=550
        )
        instructions.pack(pady=10)
        
        # Folder selection frame
        folder_frame = tk.Frame(self.root)
        folder_frame.pack(pady=20, padx=20, fill=tk.X)
        
        # Folder path entry
        folder_entry = tk.Entry(
            folder_frame,
            textvariable=self.folder_path,
            width=50
        )
        folder_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        # Browse button
        browse_btn = tk.Button(
            folder_frame,
            text="Browse...",
            command=self.browse_folder,
            width=12
        )
        browse_btn.pack(side=tk.LEFT)
        
        # Convert button
        self.convert_btn = tk.Button(
            self.root,
            text="Convert to Looping Instruments",
            command=self.start_conversion,
            font=("Arial", 12, "bold"),
            bg="#4CAF50",
            fg="white",
            height=2,
            width=30
        )
        self.convert_btn.pack(pady=20)
        
        # Progress bar
        self.progress = ttk.Progressbar(
            self.root,
            mode='determinate',
            length=500
        )
        self.progress.pack(pady=10)
        
        # Status label
        self.status_label = tk.Label(
            self.root,
            text="Select a folder to begin",
            font=("Arial", 10)
        )
        self.status_label.pack(pady=10)
        
        # Info label
        info_label = tk.Label(
            self.root,
            text="Tip: These samples will loop seamlessly on the Medieval!\n"
                 "Use Loop Mode to make them sound like synth instruments.",
            font=("Arial", 9),
            fg="gray"
        )
        info_label.pack(pady=5)
        
    def browse_folder(self):
        """Open folder browser dialog"""
        folder = filedialog.askdirectory(title="Select folder containing WAV files")
        if folder:
            self.folder_path.set(folder)
            # Count WAV files
            wav_files = [f for f in os.listdir(folder) if f.lower().endswith('.wav')]
            self.status_label.config(
                text=f"Found {len(wav_files)} WAV file(s) in selected folder"
            )
    
    def create_crossfade_loop(self, audio, crossfade_ms=50):
        """
        Create a seamless loop by crossfading the end with the beginning
        This prevents clicks when the sample loops
        """
        if len(audio) < crossfade_ms * 2:
            # Audio too short for crossfade, just return as-is
            return audio
        
        # Reduce volume by 3dB before crossfade to prevent clipping when overlaying
        # This gives headroom for the overlay without changing the character
        audio = audio - 3
        
        # Get the crossfade portions
        fade_out_part = audio[-crossfade_ms:]  # Last portion
        fade_in_part = audio[:crossfade_ms]     # First portion
        
        # Apply fades
        fade_out_part = fade_out_part.fade_out(crossfade_ms)
        fade_in_part = fade_in_part.fade_in(crossfade_ms)
        
        # Overlay them (now with headroom, won't clip)
        crossfaded = fade_out_part.overlay(fade_in_part)
        
        # Build the final audio: 
        # [beginning without crossfade] + [middle] + [crossfaded end]
        body = audio[crossfade_ms:-crossfade_ms]
        result = fade_in_part + body + crossfaded
        
        return result
    
    def convert_wav_to_loop(self, wav_input_path, wav_output_path):
        """Convert a single WAV file to Medieval-compatible looping sample"""
        try:
            # Load the WAV file
            audio = AudioSegment.from_wav(wav_input_path)
            
            # Convert to mono (combine channels)
            mono_audio = audio.set_channels(1)
            
            # Crop to 3 seconds (3000 milliseconds) if longer
            max_length = 3000  # 3 seconds in milliseconds
            if len(mono_audio) > max_length:
                # Take the first 3 seconds
                mono_audio = mono_audio[:max_length]
            
            # Create crossfade loop for seamless looping
            # Use 50ms crossfade (adjust if needed - shorter for percussive, longer for sustained)
            looped_audio = self.create_crossfade_loop(mono_audio, crossfade_ms=50)
            
            # Set sample rate to Medieval's native 46.875 kHz
            medieval_audio = looped_audio.set_frame_rate(46875)
            
            # Set to 16-bit (Medieval's bit depth)
            medieval_audio = medieval_audio.set_sample_width(2)  # 2 bytes = 16 bits
            
            # Export as WAV file
            medieval_audio.export(wav_output_path, format='wav')
            
            return True
        except Exception as e:
            print(f"Error converting {wav_input_path}: {str(e)}")
            return False
    
    def start_conversion(self):
        """Start the conversion process in a separate thread"""
        folder = self.folder_path.get()
        
        if not folder:
            messagebox.showwarning("No Folder Selected", "Please select a folder first!")
            return
        
        if not os.path.exists(folder):
            messagebox.showerror("Invalid Folder", "The selected folder does not exist!")
            return
        
        # Run conversion in separate thread to keep GUI responsive
        thread = threading.Thread(target=self.convert_files)
        thread.daemon = True
        thread.start()
    
    def convert_files(self):
        """Convert all WAV files in the selected folder"""
        folder = self.folder_path.get()
        
        # Get all WAV files
        wav_files = [f for f in os.listdir(folder) if f.lower().endswith('.wav')]
        
        if not wav_files:
            messagebox.showinfo("No Files", "No WAV files found in the selected folder!")
            return
        
        # Disable convert button during conversion
        self.convert_btn.config(state=tk.DISABLED)
        
        total_files = len(wav_files)
        converted = 0
        failed = 0
        
        # Reset progress bar
        self.progress['value'] = 0
        self.progress['maximum'] = total_files
        
        for i, wav_file in enumerate(wav_files):
            # Update status
            self.status_label.config(text=f"Converting: {wav_file} ({i+1}/{total_files})")
            
            # Create paths
            wav_input_path = os.path.join(folder, wav_file)
            wav_output_filename = os.path.splitext(wav_file)[0] + '_loop.wav'
            wav_output_path = os.path.join(folder, wav_output_filename)
            
            # Convert file
            if self.convert_wav_to_loop(wav_input_path, wav_output_path):
                converted += 1
            else:
                failed += 1
            
            # Update progress bar
            self.progress['value'] = i + 1
            self.root.update_idletasks()
        
        # Show completion message
        self.status_label.config(
            text=f"Conversion complete! {converted} successful, {failed} failed"
        )
        
        messagebox.showinfo(
            "Conversion Complete",
            f"Successfully converted {converted} WAV file(s)!\n"
            f"Failed: {failed}\n\n"
            f"Format: 3 seconds max, 46.875 kHz, 16-bit, Mono\n"
            f"With crossfade loop points for seamless looping\n\n"
            f"Files saved in: {folder}\n\n"
            f"Upload to Medieval and enable Loop Mode!"
        )
        
        # Re-enable convert button
        self.convert_btn.config(state=tk.NORMAL)

# Main program
if __name__ == "__main__":
    root = tk.Tk()
    app = WAVToMedievalLoopConverter(root)
    root.mainloop()
