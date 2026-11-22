import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox
from pydub import AudioSegment
import threading
import wave
import contextlib
from tkinter import ttk

class WavConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("WAV File Converter")
        self.root.geometry("600x400")
        self.root.configure(bg="#f0f0f0")
        
        # Create a frame for the drag and drop area
        self.drop_frame = tk.Frame(root, bg="#e0e0e0", bd=2, relief="groove")
        self.drop_frame.place(relx=0.5, rely=0.4, relwidth=0.8, relheight=0.4, anchor="center")
        
        # Label for the drag and drop area
        self.drop_label = tk.Label(self.drop_frame, text="Drag and drop WAV files here\nor click to select files", 
                                  bg="#e0e0e0", font=("Arial", 12))
        self.drop_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Bind events for drag and drop
        self.drop_frame.bind("<Button-1>", self.select_files)
        self.drop_frame.bind("<Enter>", lambda e: self.drop_frame.config(bg="#d0d0d0"))
        self.drop_frame.bind("<Leave>", lambda e: self.drop_frame.config(bg="#e0e0e0"))
        
        # Enable drag and drop
        self.root.drop_target_register("DND_Files")
        self.root.dnd_bind("<<Drop>>", self.drop_files)
        
        # Output directory selection
        self.output_frame = tk.Frame(root, bg="#f0f0f0")
        self.output_frame.place(relx=0.5, rely=0.7, relwidth=0.8, anchor="center")
        
        self.output_label = tk.Label(self.output_frame, text="Output Directory:", bg="#f0f0f0")
        self.output_label.grid(row=0, column=0, sticky="w", padx=5, pady=5)
        
        self.output_path = tk.StringVar(value=os.path.expanduser("~/Desktop"))
        self.output_entry = tk.Entry(self.output_frame, textvariable=self.output_path, width=40)
        self.output_entry.grid(row=0, column=1, padx=5, pady=5)
        
        self.browse_button = tk.Button(self.output_frame, text="Browse", command=self.select_output_dir)
        self.browse_button.grid(row=0, column=2, padx=5, pady=5)
        
        # Convert button
        self.convert_button = tk.Button(root, text="Convert", command=self.start_conversion, 
                                       bg="#4CAF50", fg="white", font=("Arial", 12), 
                                       width=20, height=1)
        self.convert_button.place(relx=0.5, rely=0.85, anchor="center")
        
        # Progress bar
        self.progress = ttk.Progressbar(root, orient="horizontal", length=480, mode="determinate")
        self.progress.place(relx=0.5, rely=0.92, anchor="center", width=480)
        
        # Status label
        self.status_label = tk.Label(root, text="Ready", bg="#f0f0f0")
        self.status_label.place(relx=0.5, rely=0.96, anchor="center")
        
        # Store selected files
        self.selected_files = []

    def select_output_dir(self):
        directory = filedialog.askdirectory(initialdir=self.output_path.get())
        if directory:
            self.output_path.set(directory)

    def select_files(self, event=None):
        files = filedialog.askopenfilenames(filetypes=[("WAV files", "*.wav")])
        if files:
            self.selected_files = list(files)
            self.update_file_status()

    def drop_files(self, event):
        files = self.root.tk.splitlist(event.data)
        wav_files = [f for f in files if f.lower().endswith('.wav')]
        if wav_files:
            self.selected_files = wav_files
            self.update_file_status()

    def update_file_status(self):
        if len(self.selected_files) > 0:
            self.drop_label.config(text=f"{len(self.selected_files)} files selected")
        else:
            self.drop_label.config(text="Drag and drop WAV files here\nor click to select files")

    def start_conversion(self):
        if not self.selected_files:
            messagebox.showinfo("No Files Selected", "Please select WAV files to convert.")
            return
        
        output_dir = self.output_path.get()
        if not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir)
            except Exception as e:
                messagebox.showerror("Error", f"Could not create output directory: {str(e)}")
                return
        
        # Disable UI during conversion
        self.convert_button.config(state="disabled")
        self.drop_frame.unbind("<Button-1>")
        
        # Reset progress bar
        self.progress["value"] = 0
        self.progress["maximum"] = len(self.selected_files)
        
        # Start conversion in a separate thread
        thread = threading.Thread(target=self.convert_files, args=(output_dir,))
        thread.daemon = True
        thread.start()

    def convert_files(self, output_dir):
        converted_count = 0
        skipped_count = 0
        error_count = 0
        
        for i, file_path in enumerate(self.selected_files):
            try:
                self.status_label.config(text=f"Converting: {os.path.basename(file_path)}")
                
                # Check if file is too long
                duration = 0
                with contextlib.closing(wave.open(file_path, 'r')) as f:
                    frames = f.getnframes()
                    rate = f.getframerate()
                    duration = frames / float(rate)
                
                # Load audio file
                audio = AudioSegment.from_wav(file_path)
                
                # Convert to mono if stereo
                if audio.channels > 1:
                    audio = audio.set_channels(1)
                
                # Set sample rate to 44.1kHz
                if audio.frame_rate != 44100:
                    audio = audio.set_frame_rate(44100)
                
                # Set to 16-bit
                if audio.sample_width != 2:  # 2 bytes = 16 bit
                    audio = audio.set_sample_width(2)
                
                # If longer than 2 seconds, truncate
                if duration > 2.0:
                    audio = audio[:2000]  # Trim to 2000ms (2 seconds)
                
                # Generate output filename
                base_name = os.path.basename(file_path)
                output_name = f"converted_{base_name}"
                output_path = os.path.join(output_dir, output_name)
                
                # Export the converted file
                audio.export(output_path, format="wav")
                converted_count += 1
                
            except Exception as e:
                error_count += 1
                print(f"Error converting {file_path}: {str(e)}")
            
            # Update progress bar
            self.progress["value"] = i + 1
            self.root.update_idletasks()
        
        # Re-enable UI
        self.convert_button.config(state="normal")
        self.drop_frame.bind("<Button-1>", self.select_files)
        self.status_label.config(text=f"Completed: {converted_count} converted, {error_count} errors")
        
        # Show completion message
        messagebox.showinfo("Conversion Complete", 
                           f"Successfully converted {converted_count} files.\n"
                           f"Errors: {error_count}")

# Check if TkinterDnD is available, if not, use a fallback approach
try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    
    def run_dnd_app():
        root = TkinterDnD.Tk()
        app = WavConverterApp(root)
        root.mainloop()
    
except ImportError:
    print("TkinterDnD2 not found, using standard Tkinter without drag and drop")
    
    # Modify the app to work without DnD
    class StandardWavConverterApp(WavConverterApp):
        def __init__(self, root):
            # Override the init method to skip DnD setup
            self.root = root
            self.root.title("WAV File Converter")
            self.root.geometry("600x400")
            self.root.configure(bg="#f0f0f0")
            
            # Create a frame for the file selection area
            self.drop_frame = tk.Frame(root, bg="#e0e0e0", bd=2, relief="groove")
            self.drop_frame.place(relx=0.5, rely=0.4, relwidth=0.8, relheight=0.4, anchor="center")
            
            # Label for the file selection area
            self.drop_label = tk.Label(self.drop_frame, text="Click to select WAV files", 
                                      bg="#e0e0e0", font=("Arial", 12))
            self.drop_label.place(relx=0.5, rely=0.5, anchor="center")
            
            # Bind click event for file selection
            self.drop_frame.bind("<Button-1>", self.select_files)
            
            # The rest of the setup is the same
            self.output_frame = tk.Frame(root, bg="#f0f0f0")
            self.output_frame.place(relx=0.5, rely=0.7, relwidth=0.8, anchor="center")
            
            self.output_label = tk.Label(self.output_frame, text="Output Directory:", bg="#f0f0f0")
            self.output_label.grid(row=0, column=0, sticky="w", padx=5, pady=5)
            
            self.output_path = tk.StringVar(value=os.path.expanduser("~/Desktop"))
            self.output_entry = tk.Entry(self.output_frame, textvariable=self.output_path, width=40)
            self.output_entry.grid(row=0, column=1, padx=5, pady=5)
            
            self.browse_button = tk.Button(self.output_frame, text="Browse", command=self.select_output_dir)
            self.browse_button.grid(row=0, column=2, padx=5, pady=5)
            
            self.convert_button = tk.Button(root, text="Convert", command=self.start_conversion, 
                                           bg="#4CAF50", fg="white", font=("Arial", 12), 
                                           width=20, height=1)
            self.convert_button.place(relx=0.5, rely=0.85, anchor="center")
            
            self.progress = ttk.Progressbar(root, orient="horizontal", length=480, mode="determinate")
            self.progress.place(relx=0.5, rely=0.92, anchor="center", width=480)
            
            self.status_label = tk.Label(root, text="Ready", bg="#f0f0f0")
            self.status_label.place(relx=0.5, rely=0.96, anchor="center")
            
            self.selected_files = []
    
    def run_dnd_app():
        root = tk.Tk()
        app = StandardWavConverterApp(root)
        root.mainloop()

if __name__ == "__main__":
    run_dnd_app()