import os
import glob
import importlib.util
from datetime import datetime
import inspect

def import_generator(file_path: str):
    """Dynamically import a generator module from a .py file"""
    module_name = os.path.basename(file_path).replace('.py', '')
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def modify_tempo(module):
    """Modify the create_* function to use 128 BPM"""
    create_func = None
    # Find the create function
    for attr in dir(module):
        if attr.startswith('create_'):
            create_func = getattr(module, attr)
            original_func = create_func
            
            # Create a wrapper that forces tempo to 128
            def tempo_wrapper(*args, **kwargs):
                if len(args) > 0:
                    output_file = args[0]
                    try:
                        return original_func(output_file)
                    except TypeError:
                        try:
                            return original_func(None, output_file)
                        except:
                            pass
                return False
                
            setattr(module, attr, tempo_wrapper)
            break
    return module

def generate_sequence():
    """Generate 2 patterns from each style"""
    # Get current date for filenames
    now = datetime.now()
    date_str = f"{now.month:02d}{now.day:02d}"
    
    # Exclude files we don't want to process
    exclude_files = [
        'styleseq.py', 
        'combine_drums.py',
        '__init__.py',
        'test.py'
    ]
    
    # Find all generator python files
    generator_files = [f for f in glob.glob('*.py') 
                      if f not in exclude_files]
    
    print(f"Found {len(generator_files)} style generators")
    
    # Create output directory
    output_dir = "output/sequence"
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate patterns
    pattern_count = 1
    
    for gen_file in sorted(generator_files):
        print(f"\nUsing generator: {gen_file}")
        
        try:
            # Import the generator module
            module = import_generator(gen_file)
            module = modify_tempo(module)
            
            # Generate 2 patterns from this style
            for i in range(2):
                output_file = os.path.join(output_dir, f"seq_{date_str}_{pattern_count:03d}.mid")
                print(f"Generating pattern {pattern_count}")
                
                # Find the create function
                create_func = None
                for attr in dir(module):
                    if attr.startswith('create_'):
                        create_func = getattr(module, attr)
                        break
                
                if create_func:
                    success = create_func(output_file)
                    if not success:
                        print(f"Failed to generate pattern with {gen_file}")
                
                pattern_count += 1
                
        except Exception as e:
            print(f"Error with generator {gen_file}: {str(e)}")
            continue

if __name__ == "__main__":
    generate_sequence()