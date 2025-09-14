# Telemetry Renderer

A Python tool for adding speedometer and lean angle overlays to videos using CSV telemetry data.

## Features

- Semi-circular speedometer display
- Lean angle indicator bar
- Customizable position and size
- Support for multiple CSV formats
- Real-time overlay rendering

## Requirements

- Python 3.7+
- OpenCV
- Pandas
- NumPy

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python speedometer_overlay.py input_video.mp4 telemetry.csv output_video.mp4
```

### Options

- `--max-speed`: Maximum speed on gauge (default: 120)
- `--position`: Speedometer position: `top-left`, `top-right`, `bottom-left`, `bottom-right` (default: `top-right`)
- `--size`: Speedometer size in pixels (default: 200)

### CSV Format

The tool accepts two CSV formats:

1. **Race Render Format**: `Time`, `KPH`, `LeanAngle` (optional)
2. **Standard Format**: `timestamp`, `speed`, `lean_angle` (optional)

Time should be in seconds, speed in KPH.

## Example

```bash
python speedometer_overlay.py track_video.mp4 telemetry.csv output_with_gauge.mp4 --max-speed 150 --position bottom-right
```