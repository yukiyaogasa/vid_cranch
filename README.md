# VidCrunch

![macOS](https://img.shields.io/badge/macOS-000000?style=flat&logo=apple&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)
![Price](https://img.shields.io/badge/price-free-brightgreen)

Crunch your videos down to size. A simple tool to compress videos to a target file size.

<!-- TODO: Add demo GIF here -->
<!-- ![Demo](demo.gif) -->

## Why I Built This

I record a lot of videos on my iPhone. The problem? My storage was constantly full, and uploading gigabytes of footage to the cloud took forever.

VidCrunch compresses videos to a target file size (default: 100MB) while maintaining reasonable quality.

**Perfect for:**
- iPhone / smartphone videos
- Action camera footage (GoPro, DJI, Insta360)
- Anyone drowning in high-bitrate video files

## Example

| | Before | After |
|---|--------|-------|
| File | 5 min iPhone video | Compressed |
| Size | ~800 MB | ~95 MB |
| Quality | Original | Good enough for reviewing |

## Features

- Set target file size (default: 100MB)
- Two-pass H.264 encoding for optimal quality
- Batch processing - compress a whole folder at once
- Drag & drop support
- Real-time progress tracking
- Simple GUI and CLI interfaces

## Download

<!-- TODO: Add release link -->
<!-- [Download for macOS (.dmg)](https://github.com/yourusername/vidcrunch/releases/latest) -->

**Coming soon** - DMG release for easy installation.

For now, see [Usage](#usage) below to run from source.

## Requirements

- macOS (tested on macOS 12+)
- FFmpeg

### Install FFmpeg

```bash
brew install ffmpeg
```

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

## Contributing

Feedback and contributions welcome! Feel free to open an issue or PR.

## License

MIT License
