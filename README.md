# VidCrunch

Crunch your videos down to size. A simple tool to compress videos to a target file size.

Perfect for DJI Action cameras, GoPro footage, and any other high-bitrate video files that need to be smaller for sharing or storage.

## Features

- Compress videos to a target file size (default: 100MB)
- Two-pass H.264 encoding for optimal quality at target size
- Real-time progress tracking with percentage display
- Batch processing - compress multiple videos at once
- Simple GUI and CLI interfaces
- Stop/cancel compression at any time

## Requirements

- Python 3.9+
- FFmpeg

### Install FFmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH.

## Installation

```bash
git clone https://github.com/yodog712/vidcrunch.git
cd vidcrunch
```

No additional Python dependencies required - uses only standard library.

## Usage

### GUI

```bash
python3 vidcrunch_ui.py
```

1. Select input directory containing videos
2. Select output directory for compressed videos
3. Set target size in MB (default: 100MB)
4. Click "Crunch!"

### CLI

```bash
python3 vidcrunch_cli.py <input_dir> <output_dir> [-s SIZE]
```

**Examples:**

```bash
# Compress all videos to 100MB (default)
python3 vidcrunch_cli.py ~/Movies/Raw ~/Movies/Compressed

# Compress to 50MB
python3 vidcrunch_cli.py ~/Movies/Raw ~/Movies/Compressed -s 50
```

## Supported Formats

**Input:** `.mp4`, `.mov`, `.avi`, `.mkv`, `.m4v`, `.mts`, `.m2ts`

**Output:** `.mp4` (H.264 + AAC)

## How It Works

1. Analyzes video duration
2. Calculates optimal bitrate to hit target file size
3. Uses two-pass encoding for best quality:
   - Pass 1: Analyzes video complexity
   - Pass 2: Encodes with optimal bitrate distribution
4. Audio is encoded at 128kbps AAC

## File Structure

```
vidcrunch/
├── vidcrunch_ui.py     # GUI application
├── vidcrunch_cli.py    # Command-line interface
├── vidcrunch_core.py   # Core compression engine
└── README.md
```

## License

MIT License
