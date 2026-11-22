#!/usr/bin/env python3
"""
Ableton Drum Rack to ESP32 Converter
Extracts samples from .adg files and converts them for ESP32 drum machine use
"""

import gzip
import xml.etree.ElementTree as ET
import os
import shutil
from pathlib import Path
import wave
import struct
import json

try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False
    print("WARNING: pydub not installed. Install with: pip install pydub")
    print("For now, will copy files without conversion.\n")


class DrumKitConverter:
    def __init__(self, output_dir="ESP32_Kits", sample_rate=22050, bit_depth=8, 
                 max_pads=16, start_note=36):
        """
        Initialize the converter
        
        Args:
            output_dir: Where to save converted kits
            sample_rate: Target sample rate (22050 recommended for ESP32)
            bit_depth: 8 or 16 bit (8-bit matches LinnDrum!)
            max_pads: Maximum number of pads to extract (default 16)
            start_note: Starting MIDI note (default 36 = C1)
        """
        self.output_dir = Path(output_dir)
        self.sample_rate = sample_rate
        self.bit_depth = bit_depth
        self.max_pads = max_pads
        self.start_note = start_note
        self.end_note = start_note + max_pads - 1  # 36-51 for 16 pads
        self.output_dir.mkdir(exist_ok=True)
        
    def extract_adg(self, adg_path):
        """
        Extract and parse .adg file (it's gzipped XML)
        
        Args:
            adg_path: Path to .adg file
            
        Returns:
            ElementTree root object
        """
        try:
            with gzip.open(adg_path, 'rb') as f:
                xml_content = f.read()
            root = ET.fromstring(xml_content)
            return root
        except Exception as e:
            print(f"Error extracting {adg_path}: {e}")
            return None
    
    def find_samples_in_xml(self, root):
        """
        Parse XML to find sample file paths and their MIDI note mappings
        
        Returns:
            Dictionary mapping MIDI note numbers to sample paths
        """
        samples = {}
        
        # Ableton's XML structure varies, but samples are typically in FileRef elements
        # Look for FileRef elements with Path or RelativePath
        for file_ref in root.iter():
            if 'FileRef' in file_ref.tag:
                # Try to find the path
                path_elem = file_ref.find('.//{*}Path')
                rel_path_elem = file_ref.find('.//{*}RelativePath')
                
                if path_elem is not None and path_elem.get('Value'):
                    sample_path = path_elem.get('Value')
                elif rel_path_elem is not None and rel_path_elem.get('Value'):
                    sample_path = rel_path_elem.get('Value')
                else:
                    continue
                
                # Clean up Windows-style paths
                sample_path = sample_path.replace('\\', '/')
                
                # Try to find associated MIDI note
                # This is tricky - look for ReceivingNote in parent elements
                parent = file_ref
                midi_note = None
                for _ in range(10):  # Search up to 10 levels up
                    parent = self._find_parent(root, parent)
                    if parent is None:
                        break
                    
                    receiving_note = parent.find('.//{*}ReceivingNote')
                    if receiving_note is not None:
                        midi_note = int(receiving_note.get('Value', 60))
                        break
                
                # If we couldn't find MIDI note, assign sequentially starting at 36 (C1)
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
        """
        Try to locate the actual sample file
        Checks multiple locations: absolute path, relative to .adg, Ableton library
        
        Returns:
            Path object or None if not found
        """
        sample_path = Path(sample_path)
        
        # Try absolute path first
        if sample_path.exists():
            return sample_path
        
        # Try relative to .adg file location
        adg_dir = Path(adg_path).parent
        relative_path = adg_dir / sample_path.name
        if relative_path.exists():
            return relative_path
        
        # Try common Ableton locations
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
            # Try to find the file recursively
            for root_dir, dirs, files in os.walk(base_path):
                if sample_path.name in files:
                    return Path(root_dir) / sample_path.name
        
        return None
    
    def convert_sample(self, input_path, output_path):
        """
        Convert audio sample to ESP32-compatible format
        - Mono
        - Target sample rate (default 22050 Hz)
        - Target bit depth (default 8-bit)
        - WAV format
        
        Returns:
            True if successful, False otherwise
        """
        if not PYDUB_AVAILABLE:
            # Just copy the file without conversion
            shutil.copy2(input_path, output_path)
            return True
        
        try:
            # Load audio file
            audio = AudioSegment.from_file(input_path)
            
            # Convert to mono
            audio = audio.set_channels(1)
            
            # Convert sample rate
            audio = audio.set_frame_rate(self.sample_rate)
            
            # Convert bit depth
            audio = audio.set_sample_width(self.bit_depth // 8)
            
            # Export as WAV
            audio.export(output_path, format='wav')
            
            print(f"  Converted: {output_path.name}")
            return True
            
        except Exception as e:
            print(f"  Error converting {input_path.name}: {e}")
            # Try to copy original as fallback
            try:
                shutil.copy2(input_path, output_path)
                return True
            except:
                return False
    
    def convert_drum_rack(self, adg_path, kit_name=None):
        """
        Main conversion function
        
        Args:
            adg_path: Path to .adg file
            kit_name: Optional custom name for the kit folder
            
        Returns:
            Path to created kit folder
        """
        adg_path = Path(adg_path)
        
        if not adg_path.exists():
            print(f"Error: {adg_path} not found")
            return None
        
        # Create kit folder
        if kit_name is None:
            kit_name = adg_path.stem
        kit_folder = self.output_dir / kit_name
        kit_folder.mkdir(exist_ok=True)
        
        print(f"\nProcessing: {adg_path.name}")
        print(f"Output folder: {kit_folder}")
        
        # Extract and parse .adg file
        root = self.extract_adg(adg_path)
        if root is None:
            return None
        
        # Find all samples
        all_samples = self.find_samples_in_xml(root)
        
        if not all_samples:
            print("  No samples found in .adg file")
            return None
        
        # Filter to only include notes in our range (default: 36-51, the first 16 pads)
        samples = {note: path for note, path in all_samples.items() 
                   if self.start_note <= note <= self.end_note}
        
        print(f"  Found {len(all_samples)} total samples")
        print(f"  Extracting {len(samples)} samples (MIDI notes {self.start_note}-{self.end_note})")
        
        # Convert each sample
        converted_samples = {}
        for midi_note, sample_path in sorted(samples.items()):
            # Find the actual file
            actual_path = self.find_sample_file(sample_path, adg_path)
            
            if actual_path is None:
                print(f"  WARNING: Could not find sample: {sample_path}")
                continue
            
            # Generate output filename
            original_name = Path(sample_path).stem
            output_name = f"{midi_note:03d}_{original_name}.wav"
            output_path = kit_folder / output_name
            
            # Convert the sample
            if self.convert_sample(actual_path, output_path):
                converted_samples[midi_note] = output_name
        
        # Create index file
        self.create_index_file(kit_folder, converted_samples)
        
        print(f"\n✓ Created kit with {len(converted_samples)} samples")
        print(f"  Location: {kit_folder}")
        
        return kit_folder
    
    def create_index_file(self, kit_folder, samples):
        """
        Create index files mapping MIDI notes to samples
        Creates both JSON (for Python) and TXT (for ESP32)
        """
        # JSON format (nice for testing)
        json_path = kit_folder / "kit_index.json"
        with open(json_path, 'w') as f:
            json.dump(samples, f, indent=2)
        
        # Simple TXT format (easy to parse in Arduino/C++)
        txt_path = kit_folder / "kit_index.txt"
        with open(txt_path, 'w') as f:
            f.write("# MIDI Note -> Filename mapping\n")
            f.write(f"# Pad Range: MIDI notes {self.start_note}-{self.end_note} ({self.max_pads} pads)\n")
            f.write(f"# Sample Rate: {self.sample_rate} Hz\n")
            f.write(f"# Bit Depth: {self.bit_depth} bit\n")
            f.write("# Format: MIDI_NOTE,FILENAME\n\n")
            for midi_note, filename in sorted(samples.items()):
                f.write(f"{midi_note},{filename}\n")
        
        print(f"  Created index files: kit_index.json and kit_index.txt")


def main():
    """Example usage"""
    print("=" * 60)
    print("Ableton Drum Rack to ESP32 Converter")
    print("=" * 60)
    
    # Create converter with 8-bit, 22kHz (like the LinnDrum!)
    # Limited to first 16 pads (MIDI notes 36-51)
    converter = DrumKitConverter(
        output_dir="ESP32_Kits",
        sample_rate=22050,
        bit_depth=8,
        max_pads=16,        # First 16 pads only
        start_note=36       # Starting at C1 (standard drum rack)
    )
    
    print("\nSettings:")
    print(f"  - Extracting first {converter.max_pads} pads (MIDI notes {converter.start_note}-{converter.end_note})")
    print(f"  - Sample rate: {converter.sample_rate} Hz")
    print(f"  - Bit depth: {converter.bit_depth}-bit")
    
    # Example: Convert a single .adg file
    # Replace this with your actual .adg file path
    print("\nDrag and drop your .adg file here, or enter the path:")
    adg_file = input("> ").strip().strip('"\'')
    
    if adg_file and Path(adg_file).exists():
        converter.convert_drum_rack(adg_file)
    else:
        print("\nNo valid file provided. Here's how to use this script:\n")
        print("Option 1: Run interactively (like you just did)")
        print("Option 2: Edit the script and specify the path in the code")
        print("Option 3: Use from another Python script:\n")
        print("  from drum_kit_converter import DrumKitConverter")
        print("  converter = DrumKitConverter(max_pads=16)  # First 16 pads")
        print("  converter.convert_drum_rack('path/to/your/kit.adg')")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
