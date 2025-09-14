#!/usr/bin/env python3
"""
Quick test script - processes only first 10 seconds of video
"""

import os
import sys
import cv2
from speedometer_overlay import load_telemetry_data, SpeedometerOverlay, get_telemetry_at_time

def process_short_video(input_video: str, output_video: str, telemetry_df, duration_seconds: int = 10):
    """Process only the first N seconds of video for testing"""
    
    # Open input video
    cap = cv2.VideoCapture(input_video)
    if not cap.isOpened():
        raise ValueError(f"Cannot open video file: {input_video}")
    
    # Get video properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"Video properties: {width}x{height} @ {fps:.2f} FPS, {total_frames} frames")
    
    # Calculate frames for desired duration
    target_frames = int(fps * duration_seconds)
    target_frames = min(target_frames, total_frames)
    
    print(f"Processing first {duration_seconds} seconds ({target_frames} frames)")
    
    # Setup video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_video, fourcc, fps, (width, height))
    
    # Initialize speedometer with appropriate settings
    max_speed_kph = int(telemetry_df['speed'].max() * 1.2)
    speedometer = SpeedometerOverlay(max_speed=max_speed_kph, position='bottom-left-raised', size=500)
    
    frame_count = 0
    
    try:
        while frame_count < target_frames:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Calculate current time in video
            current_time = frame_count / fps
            
            # Get speed and lean angle for current time
            current_speed, current_lean_angle = get_telemetry_at_time(telemetry_df, current_time)
            
            # Add speedometer overlay with lean angle
            frame_with_overlay = speedometer.draw_speedometer(frame, current_speed, current_lean_angle)
            
            # Write frame
            out.write(frame_with_overlay)
            
            frame_count += 1
            
            # Progress indicator
            if frame_count % 30 == 0:  # Every second at 30fps
                progress = (frame_count / target_frames) * 100
                print(f"Progress: {progress:.1f}% ({frame_count}/{target_frames} frames, time={current_time:.1f}s, speed={current_speed:.1f} KPH, lean={current_lean_angle:+.1f}°)")
    
    finally:
        cap.release()
        out.release()
        cv2.destroyAllWindows()
    
    print(f"Quick test complete: {output_video}")

def main():
    input_video = '/Users/keshav/Documents/trackday 09062025/Session 1/GH010333.MP4'
    telemetry_csv = '/Users/keshav/Downloads/race render.csv'
    output_video = '/Users/keshav/devhome/speedoverlay/quick_test_output.mp4'
    
    # Check if input files exist
    if not os.path.exists(input_video):
        print(f"Error: Input video not found: {input_video}")
        return 1
    
    if not os.path.exists(telemetry_csv):
        print(f"Error: Telemetry CSV not found: {telemetry_csv}")
        return 1
    
    try:
        # Load telemetry data
        print(f"Loading telemetry data from {telemetry_csv}...")
        telemetry_df = load_telemetry_data(telemetry_csv)
        print(f"Loaded {len(telemetry_df)} telemetry points")
        print(f"Speed range: {telemetry_df['speed'].min():.1f} - {telemetry_df['speed'].max():.1f} KPH")
        print(f"Lean angle range: {telemetry_df['lean_angle'].min():.1f} - {telemetry_df['lean_angle'].max():.1f}°")
        print(f"Time range: {telemetry_df['timestamp'].min():.1f} - {telemetry_df['timestamp'].max():.1f} seconds")
        
        # Process short video
        process_short_video(input_video, output_video, telemetry_df, duration_seconds=10)
        
        print("Quick test completed successfully!")
        print(f"Check the output: {output_video}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())