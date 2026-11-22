"""
MP3 to Medieval WAV Converter
Converts MP3 files to Medieval (EP-1320) compatible mono WAV files
- 46.875 kHz sample rate (Medieval's native rate)
- 16-bit depth
- Mono channel
Files are saved in the same folder as the original MP3s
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

class MP3ToMedievalConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("MP3 to Medieval WAV Converter")
        self.root.geometry("600x400")
        
        # Folder path variable
        self.folder_path = tk.StringVar()
        
        # Create GUI elements
        self.create_widgets()
        
    def create_widgets(self):
        # Title label
        title_label = tk.Label(
            self.root, 
            text="MP3 to Medieval WAV Converter", 
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=20)
        
        # Instructions
        instructions = tk.Label(
            self.root,
            text="Convert MP3s to Medieval (EP-1320) format:\n46.875 kHz, 16-bit, Mono",
            wraplength=500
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
            text="Convert to Medieval Format",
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
        
    def browse_folder(self):
        """Open folder browser dialog"""
        folder = filedialog.askdirectory(title="Select folder containing MP3 files")
        if folder:
            self.folder_path.set(folder)
            # Count MP3 files
            mp3_files = [f for f in os.listdir(folder) if f.lower().endswith('.mp3')]
            self.status_label.config(
                text=f"Found {len(mp3_files)} MP3 file(s) in selected folder"
            )
    
    def convert_mp3_to_mono_wav(self, mp3_path, wav_path):
        """Convert a single MP3 file to Medieval-compatible mono WAV"""
        try:
            # Load the MP3 file
            audio = AudioSegment.from_mp3(mp3_path)
            
            # Convert to mono (combine channels)
            mono_audio = audio.set_channels(1)
            
            # Set sample rate to Medieval's native 46.875 kHz
            medieval_audio = mono_audio.set_frame_rate(46875)
            
            # Set to 16-bit (Medieval's bit depth)
            medieval_audio = medieval_audio.set_sample_width(2)  # 2 bytes = 16 bits
            
            # Export as WAV file
            medieval_audio.export(wav_path, format='wav')
            
            return True
        except Exception as e:
            print(f"Error converting {mp3_path}: {str(e)}")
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
        """Convert all MP3 files in the selected folder"""
        folder = self.folder_path.get()
        
        # Get all MP3 files
        mp3_files = [f for f in os.listdir(folder) if f.lower().endswith('.mp3')]
        
        if not mp3_files:
            messagebox.showinfo("No Files", "No MP3 files found in the selected folder!")
            return
        
        # Disable convert button during conversion
        self.convert_btn.config(state=tk.DISABLED)
        
        total_files = len(mp3_files)
        converted = 0
        failed = 0
        
        # Reset progress bar
        self.progress['value'] = 0
        self.progress['maximum'] = total_files
        
        for i, mp3_file in enumerate(mp3_files):
            # Update status
            self.status_label.config(text=f"Converting: {mp3_file} ({i+1}/{total_files})")
            
            # Create paths
            mp3_path = os.path.join(folder, mp3_file)
            wav_filename = os.path.splitext(mp3_file)[0] + '.wav'
            wav_path = os.path.join(folder, wav_filename)
            
            # Convert file
            if self.convert_mp3_to_mono_wav(mp3_path, wav_path):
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
            f"Successfully converted {converted} MP3 file(s) to Medieval format!\n"
            f"(46.875 kHz, 16-bit, Mono)\n"
            f"Failed: {failed}\n\n"
            f"WAV files saved in: {folder}\n\n"
            f"Ready to upload to Medieval via:\nteenage.engineering/apps/ep-sample-tool"
        )
        
        # Re-enable convert button
        self.convert_btn.config(state=tk.NORMAL)

# Main program
if __name__ == "__main__":
    root = tk.Tk()
    app = MP3ToMedievalConverter(root)
    root.mainloop()
