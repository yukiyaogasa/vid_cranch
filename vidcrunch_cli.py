#!/usr/bin/env python3
"""
VidCrunch CLI - Crunch your videos from the command line
"""

import sys
import argparse
from pathlib import Path

from vidcrunch_core import (
    VideoConverter,
    check_ffmpeg,
    get_video_files,
    get_file_size_mb,
    DEFAULT_TARGET_SIZE_MB,
)


def main():
    parser = argparse.ArgumentParser(
        description='Compress videos to a target size (default: 100MB)'
    )
    parser.add_argument('input_dir', help='Directory containing videos to compress')
    parser.add_argument('output_dir', help='Directory to save compressed videos')
    parser.add_argument(
        '-s', '--size', type=float, default=DEFAULT_TARGET_SIZE_MB,
        help=f'Target size in MB (default: {DEFAULT_TARGET_SIZE_MB})'
    )

    args = parser.parse_args()

    if not check_ffmpeg():
        print("Error: ffmpeg is not installed.")
        print("Install with: brew install ffmpeg")
        sys.exit(1)

    input_dir = Path(args.input_dir).resolve()
    output_dir = Path(args.output_dir).resolve()

    if not input_dir.exists():
        print(f"Error: Input directory does not exist: {input_dir}")
        sys.exit(1)

    if not input_dir.is_dir():
        print(f"Error: Input path is not a directory: {input_dir}")
        sys.exit(1)

    video_files = get_video_files(input_dir)
    if not video_files:
        print(f"No video files found in {input_dir}")
        sys.exit(0)

    print(f"Input:  {input_dir}")
    print(f"Output: {output_dir}")
    print(f"Target: {args.size}MB")
    print(f"Found {len(video_files)} video(s) to process\n")

    def on_file_start(index, total, file_path, original_size):
        print(f"[{index}/{total}] Processing: {file_path.name}")
        print(f"  Original size: {original_size:.1f}MB")

    def on_file_progress(message):
        print(f"  {message}")

    def on_file_complete(file_path, original_size, new_size, success):
        if success:
            if new_size < original_size:
                reduction = (1 - new_size / original_size) * 100
                print(f"  Compressed: {original_size:.1f}MB -> {new_size:.1f}MB ({reduction:.0f}% reduction)")
            else:
                print(f"  Copied (already under target)")
        else:
            print(f"  Failed to compress {file_path.name}")
        print()

    def on_complete(success_count, skip_count):
        print(f"Completed: {success_count} compressed, {skip_count} copied (already small)")

    converter = VideoConverter()
    converter.process_directory(
        input_dir, output_dir, args.size,
        on_file_start=on_file_start,
        on_file_progress=on_file_progress,
        on_file_complete=on_file_complete,
        on_complete=on_complete,
    )


if __name__ == '__main__':
    main()
