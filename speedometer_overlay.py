#!/usr/bin/env python3
"""
Telemetry Speedometer Video Overlay
Creates a semi-circular speedometer overlay on video using CSV telemetry data
"""

import cv2
import pandas as pd
import numpy as np
import math
from typing import Tuple, Optional
import argparse

class SpeedometerOverlay:
    def __init__(self, max_speed: int = 120, position: str = 'top-right', size: int = 200):
        """
        Initialize speedometer overlay
        
        Args:
            max_speed: Maximum speed on the gauge
            position: Position on video ('top-left', 'top-right', 'bottom-left', 'bottom-right')
            size: Diameter of the speedometer in pixels
        """
        self.max_speed = max_speed
        self.position = position
        self.size = size
        self.radius = size // 2
        self.center = (self.radius, self.radius)
        
        # Speedometer visual settings
        self.gauge_color = (255, 255, 255)  # White
        self.needle_color = (0, 0, 255)     # Red
        self.text_color = (255, 255, 255)   # White
        self.bg_color = (0, 0, 0, 128)      # Semi-transparent black
        
        # Lean angle indicator settings
        self.lean_indicator_height = 60
        self.lean_indicator_width = 200
        self.lean_color = (0, 255, 0)       # Green
        self.lean_center_color = (255, 255, 0)  # Yellow center line
        
    def draw_speedometer(self, frame: np.ndarray, speed: float, lean_angle: float = 0.0) -> np.ndarray:
        """
        Draw semi-circular speedometer and lean angle indicator on frame
        
        Args:
            frame: Video frame to draw on
            speed: Current speed value
            lean_angle: Current lean angle in degrees (positive = right lean, negative = left lean)
            
        Returns:
            Frame with speedometer and lean angle overlay
        """
        # Create combined overlay - speedometer + lean angle indicator
        total_height = self.size + self.lean_indicator_height + 20  # 20px gap
        total_width = max(self.size, self.lean_indicator_width)
        overlay = np.zeros((total_height, total_width, 4), dtype=np.uint8)
        
        # Calculate speedometer position within the combined overlay
        speedo_x = (total_width - self.size) // 2
        speedo_y = 0
        speedo_center = (speedo_x + self.radius, speedo_y + self.radius)
        
        # Draw speedometer background circle (semi-transparent)
        cv2.circle(overlay, speedo_center, self.radius - 10, (*self.bg_color[:3], 180), -1)
        
        # Draw gauge arc (180 degrees - semi circle)
        start_angle = 180  # Start from left
        end_angle = 0      # End at right
        
        # Draw main arc
        cv2.ellipse(overlay, speedo_center, (self.radius - 20, self.radius - 20), 
                   0, start_angle, end_angle, self.gauge_color, 3)
        
        # Draw speed markings
        self._draw_speed_markings(overlay, speedo_center)
        
        # Draw needle
        self._draw_needle(overlay, speed, speedo_center)
        
        # Draw speed text
        self._draw_speed_text(overlay, speed, speedo_center)
        
        # Draw lean angle indicator
        self._draw_lean_angle_indicator(overlay, lean_angle, total_width, self.size + 20)
        
        # Convert overlay to BGR for blending
        overlay_bgr = cv2.cvtColor(overlay, cv2.COLOR_BGRA2BGR)
        
        # Calculate position on frame
        pos_x, pos_y = self._calculate_position(frame.shape, total_width, total_height)
        
        # Blend overlay onto frame
        frame_with_overlay = self._blend_overlay(frame, overlay_bgr, pos_x, pos_y)
        
        return frame_with_overlay
    
    def _draw_speed_markings(self, overlay: np.ndarray, center: Tuple[int, int]):
        """Draw speed markings on the gauge"""
        for i in range(0, self.max_speed + 1, 20):  # Major markings every 20 units
            angle = math.pi * (1 - i / self.max_speed)  # 180° to 0° range
            
            # Calculate marking positions
            inner_radius = self.radius - 35
            outer_radius = self.radius - 25
            
            inner_x = int(center[0] + inner_radius * math.cos(angle))
            inner_y = int(center[1] - inner_radius * math.sin(angle))
            outer_x = int(center[0] + outer_radius * math.cos(angle))
            outer_y = int(center[1] - outer_radius * math.sin(angle))
            
            # Draw marking line
            cv2.line(overlay, (inner_x, inner_y), (outer_x, outer_y), self.gauge_color, 2)
            
            # Draw speed numbers
            if i % 40 == 0:  # Numbers every 40 units
                text_radius = self.radius - 45
                text_x = int(center[0] + text_radius * math.cos(angle))
                text_y = int(center[1] - text_radius * math.sin(angle))
                
                cv2.putText(overlay, str(i), (text_x - 10, text_y + 5), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, self.text_color, 1)
    
    def _draw_needle(self, overlay: np.ndarray, speed: float, center: Tuple[int, int]):
        """Draw the speedometer needle"""
        # Clamp speed to max
        speed = min(speed, self.max_speed)
        
        # Calculate needle angle (180° to 0° range)
        angle = math.pi * (1 - speed / self.max_speed)
        
        # Needle length
        needle_length = self.radius - 30
        
        # Calculate needle tip position
        tip_x = int(center[0] + needle_length * math.cos(angle))
        tip_y = int(center[1] - needle_length * math.sin(angle))
        
        # Draw needle
        cv2.line(overlay, center, (tip_x, tip_y), self.needle_color, 3)
        
        # Draw center dot
        cv2.circle(overlay, center, 5, self.needle_color, -1)
    
    def _draw_speed_text(self, overlay: np.ndarray, speed: float, center: Tuple[int, int]):
        """Draw digital speed readout"""
        speed_text = f"{speed:.0f}"
        font_scale = 0.8
        thickness = 2
        
        # Get text size for centering
        (text_width, text_height), _ = cv2.getTextSize(speed_text, cv2.FONT_HERSHEY_SIMPLEX, 
                                                       font_scale, thickness)
        
        # Position text at bottom of semi-circle
        text_x = center[0] - text_width // 2
        text_y = center[1] + 30
        
        cv2.putText(overlay, speed_text, (text_x, text_y), 
                   cv2.FONT_HERSHEY_SIMPLEX, font_scale, self.text_color, thickness)
        
        # Add "KPH" label (changed from MPH since data is in KPH)
        unit_text = "KPH"
        cv2.putText(overlay, unit_text, (text_x, text_y + 20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, self.text_color, 1)
    
    def _draw_lean_angle_indicator(self, overlay: np.ndarray, lean_angle: float, total_width: int, y_position: int):
        """Draw lean angle indicator bar"""
        # Clamp lean angle to reasonable range (-50 to +50 degrees)
        lean_angle = max(-50, min(50, lean_angle))
        
        # Calculate indicator bar dimensions
        bar_width = self.lean_indicator_width
        bar_height = self.lean_indicator_height
        
        # Center the indicator horizontally
        bar_x = (total_width - bar_width) // 2
        bar_y = y_position
        
        # Draw background for lean indicator
        bg_rect = (bar_x - 5, bar_y - 5, bar_width + 10, bar_height + 10)
        cv2.rectangle(overlay, (bg_rect[0], bg_rect[1]), 
                     (bg_rect[0] + bg_rect[2], bg_rect[1] + bg_rect[3]), 
                     (*self.bg_color[:3], 150), -1)
        
        # Draw center line (upright position)
        center_x = bar_x + bar_width // 2
        cv2.line(overlay, (center_x, bar_y), (center_x, bar_y + bar_height), 
                self.lean_center_color, 2)
        
        # Draw lean angle bar
        # Convert lean angle to pixel position (-50° to +50° maps to full bar width)
        lean_ratio = lean_angle / 50.0  # -1 to +1
        lean_pixel_offset = int(lean_ratio * (bar_width // 2))
        lean_x = center_x + lean_pixel_offset
        
        # Draw lean indicator line
        lean_color = self.lean_color if abs(lean_angle) < 35 else (0, 165, 255)  # Orange for extreme lean
        cv2.line(overlay, (lean_x, bar_y + 5), (lean_x, bar_y + bar_height - 5), 
                lean_color, 4)
        
        # Draw lean angle markings
        for angle in [-40, -20, 0, 20, 40]:
            mark_ratio = angle / 50.0
            mark_x = center_x + int(mark_ratio * (bar_width // 2))
            mark_height = 15 if angle == 0 else 8
            cv2.line(overlay, (mark_x, bar_y + bar_height - mark_height), 
                    (mark_x, bar_y + bar_height), self.gauge_color, 1)
            
            # Add angle labels
            if angle != 0:
                cv2.putText(overlay, f"{abs(angle)}", (mark_x - 8, bar_y + bar_height + 15), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.3, self.text_color, 1)
        
        # Draw digital lean angle value
        lean_text = f"{lean_angle:+.1f}°"
        (text_width, text_height), _ = cv2.getTextSize(lean_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
        text_x = center_x - text_width // 2
        text_y = bar_y - 10
        cv2.putText(overlay, lean_text, (text_x, text_y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.text_color, 1)
        
        # Add "LEAN" label
        cv2.putText(overlay, "LEAN", (bar_x, bar_y - 25), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, self.text_color, 1)
    
    def _calculate_position(self, frame_shape: Tuple[int, int, int], overlay_width: int = None, overlay_height: int = None) -> Tuple[int, int]:
        """Calculate speedometer position on frame"""
        height, width = frame_shape[:2]
        margin = 20
        
        # Use provided overlay dimensions or fall back to speedometer size
        ov_width = overlay_width or self.size
        ov_height = overlay_height or self.size
        
        if self.position == 'top-left':
            return margin, margin
        elif self.position == 'top-right':
            return width - ov_width - margin, margin
        elif self.position == 'bottom-left':
            return margin, height - ov_height - margin
        elif self.position == 'bottom-left-raised':
            # Position above bottom-left corner with extra vertical spacing, moved right
            return margin + 80, height - ov_height - margin - 80
        else:  # bottom-right
            return width - ov_width - margin, height - ov_height - margin
    
    def _blend_overlay(self, frame: np.ndarray, overlay: np.ndarray, 
                      pos_x: int, pos_y: int) -> np.ndarray:
        """Blend overlay onto frame"""
        # Ensure overlay fits within frame bounds
        frame_height, frame_width = frame.shape[:2]
        overlay_height, overlay_width = overlay.shape[:2]
        
        # Adjust if overlay goes beyond frame boundaries
        end_x = min(pos_x + overlay_width, frame_width)
        end_y = min(pos_y + overlay_height, frame_height)
        overlay_end_x = end_x - pos_x
        overlay_end_y = end_y - pos_y
        
        # Blend overlay
        alpha = 0.8
        frame[pos_y:end_y, pos_x:end_x] = cv2.addWeighted(
            frame[pos_y:end_y, pos_x:end_x], 1 - alpha,
            overlay[:overlay_end_y, :overlay_end_x], alpha, 0
        )
        
        return frame

def load_telemetry_data(csv_file: str) -> pd.DataFrame:
    """
    Load telemetry data from CSV file
    
    Expected columns: 'Time' and 'KPH' (or fallback to 'timestamp', 'speed')
    Time should be in seconds (float)
    """
    df = pd.read_csv(csv_file)
    
    # Check for race render CSV format (Time, KPH, LeanAngle)
    if 'Time' in df.columns and 'KPH' in df.columns:
        # Rename columns to standard format
        df = df.rename(columns={'Time': 'timestamp', 'KPH': 'speed'})
        
        # Check if lean angle data is available
        if 'LeanAngle' in df.columns:
            df = df.rename(columns={'LeanAngle': 'lean_angle'})
            print("Detected race render CSV format (Time, KPH, LeanAngle)")
        else:
            # Add default lean angle column if not present
            df['lean_angle'] = 0.0
            print("Detected race render CSV format (Time, KPH) - no lean angle data")
    else:
        # Validate required columns for standard format
        required_columns = ['timestamp', 'speed']
        for col in required_columns:
            if col not in df.columns:
                raise ValueError(f"Required column '{col}' not found in CSV. Expected 'Time'/'KPH' or 'timestamp'/'speed'")
        
        # Add default lean angle column if not present
        if 'lean_angle' not in df.columns:
            df['lean_angle'] = 0.0
    
    # Convert timestamp to seconds if it's in datetime format
    if df['timestamp'].dtype == 'object':
        try:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['timestamp'] = (df['timestamp'] - df['timestamp'].iloc[0]).dt.total_seconds()
        except:
            print("Warning: Could not parse timestamp as datetime. Assuming numeric seconds.")
    
    # Sort by timestamp
    df = df.sort_values('timestamp').reset_index(drop=True)
    
    return df

def get_telemetry_at_time(telemetry_df: pd.DataFrame, time_seconds: float) -> Tuple[float, float]:
    """
    Get speed and lean angle values at specific time using interpolation
    Returns: (speed, lean_angle)
    """
    if time_seconds <= telemetry_df['timestamp'].iloc[0]:
        return telemetry_df['speed'].iloc[0], telemetry_df['lean_angle'].iloc[0]
    
    if time_seconds >= telemetry_df['timestamp'].iloc[-1]:
        return telemetry_df['speed'].iloc[-1], telemetry_df['lean_angle'].iloc[-1]
    
    # Linear interpolation
    speed = np.interp(time_seconds, telemetry_df['timestamp'], telemetry_df['speed'])
    lean_angle = np.interp(time_seconds, telemetry_df['timestamp'], telemetry_df['lean_angle'])
    
    return speed, lean_angle

def get_speed_at_time(telemetry_df: pd.DataFrame, time_seconds: float) -> float:
    """
    Get speed value at specific time using interpolation (backwards compatibility)
    """
    speed, _ = get_telemetry_at_time(telemetry_df, time_seconds)
    return speed

def process_video(input_video: str, output_video: str, telemetry_df: pd.DataFrame,
                 speedometer_config: dict):
    """
    Process video and add speedometer overlay
    """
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
    
    # Setup video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_video, fourcc, fps, (width, height))
    
    # Initialize speedometer
    speedometer = SpeedometerOverlay(**speedometer_config)
    
    frame_count = 0
    
    try:
        while True:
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
            if frame_count % 100 == 0:
                progress = (frame_count / total_frames) * 100
                print(f"Progress: {progress:.1f}% ({frame_count}/{total_frames} frames)")
    
    finally:
        cap.release()
        out.release()
        cv2.destroyAllWindows()
    
    print(f"Video processing complete: {output_video}")

def main():
    parser = argparse.ArgumentParser(description='Add speedometer overlay to video using telemetry data')
    parser.add_argument('input_video', help='Input video file')
    parser.add_argument('telemetry_csv', help='Telemetry CSV file')
    parser.add_argument('output_video', help='Output video file')
    parser.add_argument('--max-speed', type=int, default=120, help='Maximum speed on gauge (default: 120)')
    parser.add_argument('--position', choices=['top-left', 'top-right', 'bottom-left', 'bottom-right'],
                       default='top-right', help='Speedometer position (default: top-right)')
    parser.add_argument('--size', type=int, default=200, help='Speedometer size in pixels (default: 200)')
    
    args = parser.parse_args()
    
    try:
        # Load telemetry data
        print(f"Loading telemetry data from {args.telemetry_csv}...")
        telemetry_df = load_telemetry_data(args.telemetry_csv)
        print(f"Loaded {len(telemetry_df)} telemetry points")
        print(f"Speed range: {telemetry_df['speed'].min():.1f} - {telemetry_df['speed'].max():.1f}")
        print(f"Time range: {telemetry_df['timestamp'].min():.1f} - {telemetry_df['timestamp'].max():.1f} seconds")
        
        # Speedometer configuration
        speedometer_config = {
            'max_speed': args.max_speed,
            'position': args.position,
            'size': args.size
        }
        
        # Process video
        print(f"Processing video {args.input_video}...")
        process_video(args.input_video, args.output_video, telemetry_df, speedometer_config)
        
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
