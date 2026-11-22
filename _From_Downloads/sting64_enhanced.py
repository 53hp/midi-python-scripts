#!/usr/bin/env python3
"""
STING 64 Enhanced - Advanced Acid Pattern Generator
With customizable drum patterns and batch generation options
"""

from sting64_generator import Sting64Generator
import sys
import argparse

def main():
    parser = argparse.ArgumentParser(
        description='STING 64 - Acid Pattern Generator with Unique Drums',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Drum Pattern Variations:
  0: Classic 4-on-floor (kick + snare on 2&4 + hi-hats)
  1: Busy hi-hats & ghost snares (complex rhythm)
  2: Minimal with ride (spacious, uses ride cymbal)
  3: Broken beat (syncopated kicks and snares)
  4: Double kick & claps (techno style)
  
Examples:
  %(prog)s                    # Generate 5 files with rotating drum patterns
  %(prog)s -n 10              # Generate 10 files
  %(prog)s -d 0               # Generate 5 files all with classic drums
  %(prog)s -d random          # Generate 5 files with random drums
  %(prog)s -n 20 -d random    # Generate 20 files with random drums
        """
    )
    
    parser.add_argument('-n', '--number', type=int, default=5,
                        help='Number of MIDI files to generate (default: 5)')
    parser.add_argument('-d', '--drums', default='rotate',
                        help='Drum pattern: 0-4 for specific, "rotate" to cycle, "random" for random (default: rotate)')
    parser.add_argument('-o', '--output', default='acid_patterns',
                        help='Output directory (default: acid_patterns)')
    parser.add_argument('-t', '--tempo', type=int, default=130,
                        help='BPM tempo (default: 130)')
    
    args = parser.parse_args()
    
    # Create generator with custom tempo if specified
    generator = Sting64Generator()
    if args.tempo:
        generator.tempo = args.tempo
    
    print(f"\n🎹 STING 64 Enhanced - Acid Pattern Generator 🎹")
    print(f"=" * 55)
    print(f"Settings:")
    print(f"  • Files to generate: {args.number}")
    print(f"  • Tempo: {generator.tempo} BPM")
    print(f"  • Drum mode: {args.drums}")
    print(f"  • Output: {args.output}/")
    print(f"=" * 55)
    
    # Determine drum pattern strategy
    import random
    from datetime import datetime
    import os
    
    if not os.path.exists(args.output):
        os.makedirs(args.output)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    drum_variation_names = [
        "Classic 4-on-floor",
        "Busy hi-hats & ghost snares", 
        "Minimal with ride",
        "Broken beat",
        "Double kick & claps"
    ]
    
    print(f"\nGenerating patterns...\n")
    
    for i in range(args.number):
        # Generate new acid pattern
        acid_pattern = generator.generate_acid_pattern()
        
        # Determine drum variation
        if args.drums == 'rotate':
            drum_variation = i % 5
        elif args.drums == 'random':
            drum_variation = random.randint(0, 4)
        else:
            try:
                drum_variation = int(args.drums)
                if drum_variation < 0 or drum_variation > 4:
                    print(f"Invalid drum pattern {drum_variation}, using random")
                    drum_variation = random.randint(0, 4)
            except ValueError:
                print(f"Invalid drum pattern '{args.drums}', using random")
                drum_variation = random.randint(0, 4)
        
        # Create filename
        filename = os.path.join(args.output, f"acid_{timestamp}_{i+1:03d}.mid")
        
        # Create MIDI file
        drum_type = generator.create_midi_file(filename, acid_pattern, drum_variation)
        
        # Display info
        active_steps = sum(1 for step in acid_pattern if step['on'])
        accented_steps = sum(1 for step in acid_pattern if step.get('accent', False))
        
        print(f"✓ File {i+1:3d}: {os.path.basename(filename)}")
        print(f"    Acid: {active_steps:2d}/16 notes, {accented_steps} accents")
        print(f"    Drums: {drum_variation_names[drum_type]}")
        
        # Add extra line break every 5 files for readability
        if (i + 1) % 5 == 0 and i < args.number - 1:
            print()
    
    print(f"\n" + "=" * 55)
    print(f"✅ Successfully generated {args.number} unique acid patterns!")
    print(f"📁 Files saved to: {args.output}/")
    print(f"\n💡 Pro tip: Layer multiple patterns at different octaves")
    print(f"   for a fuller acid arrangement!")
    print(f"\n🎵 Remember: First note is ALWAYS on - it's the law! 🎵")
    print(f"=" * 55)
    
if __name__ == "__main__":
    main()
