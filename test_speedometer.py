#!/usr/bin/env python3
"""
Test script for speedometer overlay using trackday data
"""

import os
import sys
from speedometer_overlay import load_telemetry_data, process_video

def main():
    # Test file paths
    input_video = '/Users/keshav/Documents/trackday 09062025/Session 1/GH010333.MP4'
    telemetry_csv = '/Users/keshav/Downloads/race render.csv'
    output_video = '/Users/keshav/devhome/speedoverlay/test_output.mp4'
    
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
        print(f"Time range: {telemetry_df['timestamp'].min():.1f} - {telemetry_df['timestamp'].max():.1f} seconds")
        
        # Speedometer configuration - adjusted for KPH data
        max_speed_kph = int(telemetry_df['speed'].max() * 1.2)  # 20% higher than max recorded
        speedometer_config = {
            'max_speed': max_speed_kph,
            'position': 'bottom-left-raised',
            'size': 500  # Doubled size for better visibility
        }
        
        print(f"Speedometer settings: max_speed={max_speed_kph} KPH, position=bottom-left-raised, size=500px")
        
        # Process video
        print(f"Processing video {input_video}...")
        print(f"Output will be saved to: {output_video}")
        process_video(input_video, output_video, telemetry_df, speedometer_config)
        
        print("Test completed successfully!")
        
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())