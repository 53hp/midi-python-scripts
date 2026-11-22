#!/usr/bin/env python3

import os
import subprocess
import time
from moviepy.editor import VideoFileClip
from pathlib import Path

ORIGIN_DIR = '/Users/danoconnor/Desktop/Python/eboorigin'
OUTPUT_DIR = '/Users/danoconnor/Desktop/Python/eboconverted'

def crop_to_aspect_ratio(clip, target_ratio=16/9):
    target_height = clip.w / target_ratio
    if clip.h > target_height:
        crop_amount = (clip.h - target_height) / 2
        clip = clip.crop(y1=crop_amount, y2=clip.h-crop_amount)
    return clip

def process_video_segment(video, start_time, output_dir, segment_number):
    end_time = min(start_time + 16, video.duration)
    segment = video.subclip(start_time, end_time)
    segment = crop_to_aspect_ratio(segment)
    segment = segment.resize(width=1280, height=720)
    
    temp_path = os.path.join(output_dir, f'temp_segment_{segment_number}.mp4')
    output_path = os.path.join(output_dir, f'segment_{segment_number}.mov')
    
    segment.write_videofile(temp_path)
    
    ffmpeg_cmd = [
        'ffmpeg',
        '-i', temp_path,
        '-vcodec', 'hap',
        '-format', 'hap_q',
        '-s', '1280x720',
        output_path
    ]
    
    try:
        subprocess.run(ffmpeg_cmd, check=True)
        print(f"Converted segment {segment_number}")
    except subprocess.CalledProcessError as e:
        print(f"Error converting segment {segment_number}: {e}")
    
    os.remove(temp_path)

def split_and_convert_video(input_path):
    video_name = Path(input_path).stem
    output_dir = os.path.join(OUTPUT_DIR, video_name)
    os.makedirs(output_dir, exist_ok=True)
    
    video = VideoFileClip(input_path)
    segment_number = 0
    current_time = 0
    
    while current_time < video.duration and segment_number < 25:
        print(f"\nProcessing segment {segment_number + 1} of {video_name}")
        process_video_segment(video, current_time, output_dir, segment_number)
        
        segment_number += 1
        current_time += 16
        
        if segment_number < 25 and current_time < video.duration:
            print("Waiting 10 seconds before next segment...")
            time.sleep(10)
    
    video.close()
    print(f"\nFinished processing {segment_number} segments of {video_name}")

def process_directory():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    supported_formats = ['.mp4', '.mov']
    
    for video_file in Path(ORIGIN_DIR).iterdir():
        if video_file.suffix.lower() in supported_formats:
            print(f"\nProcessing {video_file.name}...")
            split_and_convert_video(str(video_file))

if __name__ == "__main__":
    process_directory()