import os
import numpy as np
import soundfile as sf

def create_wavetable_from_folder(folder_path, output_samples=256):
    """
    Create a wavetable by combining wave files from a folder
    
    Args:
    folder_path (str): Path to folder containing wave files
    output_samples (int): Total samples in the output wavetable
    
    Returns:
    numpy.ndarray: Combined wavetable
    """
    # Get all WAV files in the folder
    wave_files = [f for f in os.listdir(folder_path) if f.endswith('.wav')]
    wave_files.sort()  # Ensure consistent order
    
    # Limit to 64 files
    wave_files = wave_files[:64]
    
    # Read and normalize wave files
    waves = []
    for filename in wave_files:
        file_path = os.path.join(folder_path, filename)
        wave, _ = sf.read(file_path)
        
        # Normalize to -1 to 1 range
        wave = wave / np.max(np.abs(wave))
        
        # Resize to consistent length
        if len(wave) > output_samples:
            wave = wave[:output_samples]
        else:
            wave = np.pad(wave, (0, output_samples - len(wave)), mode='constant')
        
        waves.append(wave)
    
    # Average the waves
    wavetable = np.mean(waves, axis=0)
    
    return wavetable

def save_wavetable(wavetable, output_path='combined_wavetable.wav'):
    """
    Save wavetable as a WAV file
    
    Args:
    wavetable (numpy.ndarray): Wavetable to save
    output_path (str): Output file path
    """
    sf.write(output_path, wavetable, 44100)

# Example usage
if __name__ == '__main__':
    folder_path = '/Users/danoconnor/Desktop/Wavetable'
    wavetable = create_wavetable_from_folder(folder_path)
    save_wavetable(wavetable)
    print('Created combined wavetable')