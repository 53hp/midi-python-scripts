#!/usr/bin/env python3
"""
Ableton Drum Rack to ESP32 Converter - Standalone GUI Version
All-in-one script - no separate files needed!
"""

import gzip
import xml.etree.ElementTree as ET
import os
import shutil
from pathlib import Path
import json
import tkinter as tk
from tkinter import filedialog, ttk, scrolledtext
import threading

try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False


# ============================================================================
# CONVERTER CLASS
# ============================================================================

class DrumKitConverter:
    def __init__(self, output_dir="ESP32_Kits", sample_rate=22050, bit_depth=8, 
                 max_pads=16, start_note=36, log_callback=None):
        """
        Initialize the converter
        
        Args:
            output_dir: Where to save converted kits
            sample_rate: Target sample rate (22050 recommended for ESP32)
            bit_depth: 8 or 16 bit (8-bit matches LinnDrum!)
            max_pads: Maximum number of pads to extract (default 16)
            start_note: Starting MIDI note (default 36 = C1)
            log_callback: Optional function to call for logging messages
        """
        self.output_dir = Path(output_dir)
        self.sample_rate = sample_rate
        self.bit_depth = bit_depth
        self.max_pads = max_pads
        self.start_note = start_note
        self.end_note = start_note + max_pads - 1
        self.output_dir.mkdir(exist_ok=True)
        self.log_callback = log_callback or print
        
    def log(self, message):
        """Log a message"""
        self.log_callback(message)
        
    def extract_adg(self, adg_path):
        """Extract and parse .adg file (it's gzipped XML)"""
        try:
            with gzip.open(adg_path, 'rb') as f:
                xml_content = f.read()
            root = ET.fromstring(xml_content)
            return root
        except Exception as e:
            self.log(f"Error extracting {adg_path}: {e}")
            return None
    
    def find_samples_in_xml(self, root):
        """Parse XML to find sample file paths and their MIDI note mappings"""
        samples = {}
        
        for file_ref in root.iter():
            if 'FileRef' in file_ref.tag:
                path_elem = file_ref.find('.//{*}Path')
                rel_path_elem = file_ref.find('.//{*}RelativePath')
                
                if path_elem is not None and path_elem.get('Value'):
                    sample_path = path_elem.get('Value')
                elif rel_path_elem is not None and rel_path_elem.get('Value'):
                    sample_path = rel_path_elem.get('Value')
                else:
                    continue
                
                sample_path = sample_path.replace('\\', '/')
                
                parent = file_ref
                midi_note = None
                for _ in range(10):
                    parent = self._find_parent(root, parent)
                    if parent is None:
                        break
                    
                    receiving_note = parent.find('.//{*}ReceivingNote')
                    if receiving_note is not None:
                        midi_note = int(receiving_note.get('Value', 60))
                        break
                
                if midi_note is None:
                    midi_note = 36 + len(samples)
                
                samples[midi_note] = sample_path
        
        return samples
    
    def _find_parent(self, root, element):
        """Helper to find parent element"""
        for parent in root.iter():
            if element in list(parent):
                return parent
        return None
    
    def find_sample_file(self, sample_path, adg_path):
        """Try to locate the actual sample file"""
        sample_path = Path(sample_path)
        
        if sample_path.exists():
            return sample_path
        
        adg_dir = Path(adg_path).parent
        relative_path = adg_dir / sample_path.name
        if relative_path.exists():
            return relative_path
        
        home = Path.home()
        ableton_paths = [
            home / "Music" / "Ableton" / "User Library" / "Samples",
            home / "Documents" / "Ableton" / "User Library" / "Samples",
            Path("/Applications/Ableton Live 11 Suite/Contents/App-Resources/Core Library/Samples"),
            Path("C:/ProgramData/Ableton/Live 11 Suite/Resources/Core Library/Samples"),
        ]
        
        for base_path in ableton_paths:
            if not base_path.exists():
                continue
            for root_dir, dirs, files in os.walk(base_path):
                if sample_path.name in files:
                    return Path(root_dir) / sample_path.name
        
        return None
    
    def convert_sample(self, input_path, output_path):
        """Convert audio sample to ESP32-compatible format"""
        if not PYDUB_AVAILABLE:
            shutil.copy2(input_path, output_path)
            return True
        
        try:
            audio = AudioSegment.from_file(input_path)
            audio = audio.set_channels(1)
            audio = audio.set_frame_rate(self.sample_rate)
            audio = audio.set_sample_width(self.bit_depth // 8)
            audio.export(output_path, format='wav')
            
            self.log(f"  Converted: {output_path.name}")
            return True
            
        except Exception as e:
            self.log(f"  Error converting {input_path.name}: {e}")
            try:
                shutil.copy2(input_path, output_path)
                return True
            except:
                return False
    
    def convert_drum_rack(self, adg_path, kit_name=None):
        """Main conversion function"""
        adg_path = Path(adg_path)
        
        if not adg_path.exists():
            self.log(f"Error: {adg_path} not found")
            return None
        
        if kit_name is None:
            kit_name = adg_path.stem
        kit_folder = self.output_dir / kit_name
        kit_folder.mkdir(exist_ok=True)
        
        self.log(f"\nProcessing: {adg_path.name}")
        self.log(f"Output folder: {kit_folder}")
        
        root = self.extract_adg(adg_path)
        if root is None:
            return None
        
        all_samples = self.find_samples_in_xml(root)
        
        if not all_samples:
            self.log("  No samples found in .adg file")
            return None
        
        samples = {note: path for note, path in all_samples.items() 
                   if self.start_note <= note <= self.end_note}
        
        self.log(f"  Found {len(all_samples)} total samples")
        self.log(f"  Extracting {len(samples)} samples (MIDI notes {self.start_note}-{self.end_note})")
        
        converted_samples = {}
        for midi_note, sample_path in sorted(samples.items()):
            actual_path = self.find_sample_file(sample_path, adg_path)
            
            if actual_path is None:
                self.log(f"  WARNING: Could not find sample: {sample_path}")
                continue
            
            original_name = Path(sample_path).stem
            output_name = f"{midi_note:03d}_{original_name}.wav"
            output_path = kit_folder / output_name
            
            if self.convert_sample(actual_path, output_path):
                converted_samples[midi_note] = output_name
        
        self.create_index_file(kit_folder, converted_samples)
        
        self.log(f"\n✓ Created kit with {len(converted_samples)} samples")
        self.log(f"  Location: {kit_folder}")
        
        return kit_folder
    
    def create_index_file(self, kit_folder, samples):
        """Create index files mapping MIDI notes to samples"""
        json_path = kit_folder / "kit_index.json"
        with open(json_path, 'w') as f:
            json.dump(samples, f, indent=2)
        
        txt_path = kit_folder / "kit_index.txt"
        with open(txt_path, 'w') as f:
            f.write("# MIDI Note -> Filename mapping\n")
            f.write(f"# Pad Range: MIDI notes {self.start_note}-{self.end_note} ({self.max_pads} pads)\n")
            f.write(f"# Sample Rate: {self.sample_rate} Hz\n")
            f.write(f"# Bit Depth: {self.bit_depth} bit\n")
            f.write("# Format: MIDI_NOTE,FILENAME\n\n")
            for midi_note, filename in sorted(samples.items()):
                f.write(f"{midi_note},{filename}\n")
        
        self.log(f"  Created index files: kit_index.json and kit_index.txt")


# ============================================================================
# GUI CLASS
# ============================================================================

class DrumKitConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ESP32 Drum Kit Converter")
        self.root.geometry("700x600")
        self.root.resizable(True, True)
        
        self.converter = None
        self.create_widgets()
        
    def create_widgets(self):
        """Build the GUI interface"""
        
        # Title
        title = tk.Label(
            self.root, 
            text="🥁 Ableton → ESP32 Drum Kit Converter",
            font=("Arial", 16, "bold"),
            pady=10
        )
        title.pack()
        
        subtitle = tk.Label(
            self.root,
            text="Convert .adg drum racks to 8-bit samples for ESP32",
            font=("Arial", 10),
            fg="gray"
        )
        subtitle.pack()
        
        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Settings Frame
        settings_frame = tk.LabelFrame(main_frame, text="Conversion Settings", padx=10, pady=10)
        settings_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Sample Rate
        rate_frame = tk.Frame(settings_frame)
        rate_frame.pack(fill=tk.X, pady=5)
        tk.Label(rate_frame, text="Sample Rate:", width=15, anchor="w").pack(side=tk.LEFT)
        self.sample_rate = tk.IntVar(value=22050)
        rates = [16000, 22050, 44100]
        for rate in rates:
            tk.Radiobutton(
                rate_frame, 
                text=f"{rate} Hz", 
                variable=self.sample_rate, 
                value=rate
            ).pack(side=tk.LEFT, padx=5)
        
        # Bit Depth
        bit_frame = tk.Frame(settings_frame)
        bit_frame.pack(fill=tk.X, pady=5)
        tk.Label(bit_frame, text="Bit Depth:", width=15, anchor="w").pack(side=tk.LEFT)
        self.bit_depth = tk.IntVar(value=8)
        tk.Radiobutton(bit_frame, text="8-bit (Lo-Fi)", variable=self.bit_depth, value=8).pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(bit_frame, text="16-bit (Hi-Fi)", variable=self.bit_depth, value=16).pack(side=tk.LEFT, padx=5)
        
        # Max Pads
        pads_frame = tk.Frame(settings_frame)
        pads_frame.pack(fill=tk.X, pady=5)
        tk.Label(pads_frame, text="Number of Pads:", width=15, anchor="w").pack(side=tk.LEFT)
        self.max_pads = tk.IntVar(value=16)
        for pads in [8, 12, 16, 24]:
            tk.Radiobutton(
                pads_frame, 
                text=f"{pads} pads", 
                variable=self.max_pads, 
                value=pads
            ).pack(side=tk.LEFT, padx=5)
        
        # MIDI Note Range
        midi_frame = tk.Frame(settings_frame)
        midi_frame.pack(fill=tk.X, pady=5)
        tk.Label(midi_frame, text="Starting Note:", width=15, anchor="w").pack(side=tk.LEFT)
        self.start_note = tk.IntVar(value=36)
        tk.Spinbox(
            midi_frame, 
            from_=0, 
            to=127, 
            textvariable=self.start_note,
            width=10
        ).pack(side=tk.LEFT, padx=5)
        tk.Label(midi_frame, text="(36 = C1, standard)", fg="gray").pack(side=tk.LEFT)
        
        # Output Directory
        output_frame = tk.Frame(settings_frame)
        output_frame.pack(fill=tk.X, pady=5)
        tk.Label(output_frame, text="Output Folder:", width=15, anchor="w").pack(side=tk.LEFT)
        self.output_dir = tk.StringVar(value="ESP32_Kits")
        tk.Entry(output_frame, textvariable=self.output_dir, width=30).pack(side=tk.LEFT, padx=5)
        tk.Button(
            output_frame, 
            text="Browse...", 
            command=self.browse_output_dir
        ).pack(side=tk.LEFT)
        
        # File Selection Frame
        file_frame = tk.LabelFrame(main_frame, text="File Selection", padx=10, pady=10)
        file_frame.pack(fill=tk.X, pady=(0, 10))
        
        button_frame = tk.Frame(file_frame)
        button_frame.pack(fill=tk.X)
        
        tk.Button(
            button_frame,
            text="📁 Single File",
            command=self.select_single_file,
            bg="#4CAF50",
            fg="black",
            font=("Arial", 11, "bold"),
            padx=20,
            pady=10
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="📂 Multiple Files",
            command=self.select_multiple_files,
            bg="#2196F3",
            fg="black",
            font=("Arial", 11, "bold"),
            padx=20,
            pady=10
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="🗂️ Entire Folder",
            command=self.select_folder,
            bg="#FF9800",
            fg="black",
            font=("Arial", 11, "bold"),
            padx=20,
            pady=10
        ).pack(side=tk.LEFT, padx=5)
        
        self.files_label = tk.Label(file_frame, text="No files selected", fg="gray")
        self.files_label.pack(pady=5)
        
        # Convert Button
        self.convert_button = tk.Button(
            main_frame,
            text="🎵 Convert Drum Kits",
            command=self.start_conversion,
            bg="#E91E63",
            fg="white",
            font=("Arial", 12, "bold"),
            padx=30,
            pady=15,
            state=tk.DISABLED
        )
        self.convert_button.pack(pady=10)
        
        # Progress Bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.pack(fill=tk.X, pady=5)
        
        # Log Frame
        log_frame = tk.LabelFrame(main_frame, text="Conversion Log", padx=10, pady=10)
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            height=12,
            wrap=tk.WORD,
            font=("Courier", 9)
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Status bar
        self.status_label = tk.Label(
            self.root,
            text="Ready",
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W,
            bg="#f0f0f0"
        )
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.selected_files = []
        
        # Check if pydub is available
        if not PYDUB_AVAILABLE:
            self.log("WARNING: pydub not installed. Install with: pip install pydub")
            self.log("Files will be copied without conversion.\n")
    
    def browse_output_dir(self):
        """Browse for output directory"""
        directory = filedialog.askdirectory(title="Select Output Folder")
        if directory:
            self.output_dir.set(directory)
    
    def select_single_file(self):
        """Select a single .adg file"""
        file = filedialog.askopenfilename(
            title="Select Ableton Drum Rack (.adg)",
            filetypes=[("Ableton Device Group", "*.adg"), ("All files", "*.*")]
        )
        if file:
            self.selected_files = [file]
            self.files_label.config(text=f"Selected: {Path(file).name}")
            self.convert_button.config(state=tk.NORMAL)
            self.log(f"Selected file: {file}")
    
    def select_multiple_files(self):
        """Select multiple .adg files"""
        files = filedialog.askopenfilenames(
            title="Select Ableton Drum Racks (.adg)",
            filetypes=[("Ableton Device Group", "*.adg"), ("All files", "*.*")]
        )
        if files:
            self.selected_files = list(files)
            self.files_label.config(text=f"Selected {len(files)} files")
            self.convert_button.config(state=tk.NORMAL)
            self.log(f"Selected {len(files)} files")
    
    def select_folder(self):
        """Select a folder containing .adg files"""
        folder = filedialog.askdirectory(title="Select Folder with .adg Files")
        if folder:
            adg_files = list(Path(folder).glob("*.adg"))
            if adg_files:
                self.selected_files = [str(f) for f in adg_files]
                self.files_label.config(text=f"Found {len(adg_files)} .adg files in folder")
                self.convert_button.config(state=tk.NORMAL)
                self.log(f"Found {len(adg_files)} .adg files in: {folder}")
            else:
                self.files_label.config(text="No .adg files found in folder", fg="red")
                self.log("ERROR: No .adg files found in selected folder")
    
    def log(self, message):
        """Add message to log"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def start_conversion(self):
        """Start the conversion process in a separate thread"""
        if not self.selected_files:
            return
        
        self.convert_button.config(state=tk.DISABLED)
        self.progress.start()
        self.status_label.config(text="Converting...")
        
        thread = threading.Thread(target=self.convert_files)
        thread.daemon = True
        thread.start()
    
    def convert_files(self):
        """Convert all selected files"""
        try:
            self.converter = DrumKitConverter(
                output_dir=self.output_dir.get(),
                sample_rate=self.sample_rate.get(),
                bit_depth=self.bit_depth.get(),
                max_pads=self.max_pads.get(),
                start_note=self.start_note.get(),
                log_callback=self.log
            )
            
            self.log("\n" + "="*60)
            self.log("Starting conversion...")
            self.log(f"Settings: {self.sample_rate.get()}Hz, {self.bit_depth.get()}-bit, {self.max_pads.get()} pads")
            self.log("="*60 + "\n")
            
            successful = 0
            failed = 0
            
            for i, file_path in enumerate(self.selected_files, 1):
                self.log(f"\n[{i}/{len(self.selected_files)}] Converting: {Path(file_path).name}")
                self.status_label.config(text=f"Converting {i}/{len(self.selected_files)}...")
                
                try:
                    result = self.converter.convert_drum_rack(file_path)
                    if result:
                        self.log(f"✓ Successfully converted!")
                        successful += 1
                    else:
                        self.log(f"✗ Conversion failed")
                        failed += 1
                except Exception as e:
                    self.log(f"✗ Error: {str(e)}")
                    failed += 1
            
            self.log("\n" + "="*60)
            self.log(f"CONVERSION COMPLETE!")
            self.log(f"Successful: {successful}")
            if failed > 0:
                self.log(f"Failed: {failed}")
            self.log(f"Output location: {Path(self.output_dir.get()).absolute()}")
            self.log("="*60 + "\n")
            
            self.status_label.config(text=f"Done! {successful} converted, {failed} failed")
            
        except Exception as e:
            self.log(f"\nFATAL ERROR: {str(e)}")
            self.status_label.config(text="Error during conversion")
        
        finally:
            self.progress.stop()
            self.convert_button.config(state=tk.NORMAL)


# ============================================================================
# MAIN
# ============================================================================

def main():
    """Launch the GUI"""
    root = tk.Tk()
    app = DrumKitConverterGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
