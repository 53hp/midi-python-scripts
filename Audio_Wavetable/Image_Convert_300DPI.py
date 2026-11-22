import os
from PIL import Image

def convert_dpi():
    """
    Convert image DPI to 300 for all images in the convert300 folder.
    Creates a 'converted' subfolder for the output files.
    """
    # Set up paths
    input_path = '/Users/danoconnor/Desktop/Python/convert300'
    output_path = os.path.join(input_path, 'converted')
    
    # Check if input directory exists
    if not os.path.exists(input_path):
        print(f"Error: The directory {input_path} does not exist!")
        print("Please create the directory and add your images to it.")
        return
    
    # Create output directory if it doesn't exist
    if not os.path.exists(output_path):
        os.makedirs(output_path)
        print(f"Created output directory: {output_path}")
    
    # Get all image files
    files = [f for f in os.listdir(input_path) 
            if f.lower().endswith(('.png', '.jpg', '.jpeg', '.tiff', '.bmp'))]
    
    if not files:
        print(f"No image files found in {input_path}")
        print("Please add some images to the 'convert300' folder.")
        return
    
    # Process each file
    for filename in files:
        # Skip the 'converted' folder if it exists
        if filename == 'converted':
            continue
            
        input_file = os.path.join(input_path, filename)
        output_file = os.path.join(output_path, f"{os.path.splitext(filename)[0]}_300dpi{os.path.splitext(filename)[1]}")
        
        try:
            # Open and process image
            with Image.open(input_file) as img:
                # Get original format
                img_format = img.format
                
                # Print original DPI if available
                if 'dpi' in img.info:
                    print(f"{filename} - Original DPI: {img.info['dpi']}")
                else:
                    print(f"{filename} - Original DPI not found in metadata")
                
                # Save with new DPI
                img.save(output_file, dpi=(300, 300), format=img_format)
                print(f"Converted: {filename} -> {os.path.basename(output_file)}")
                
        except Exception as e:
            print(f"Error processing {filename}: {str(e)}")

if __name__ == "__main__":
    print("Starting DPI conversion...")
    print("Looking for images in: /Users/danoconnor/Desktop/Python/convert300")
    convert_dpi()
    print("\nConversion complete! Check the 'converted' folder for your files.")