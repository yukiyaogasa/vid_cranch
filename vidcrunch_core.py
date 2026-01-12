"""
VidCrunch Core - Video compression engine using FFmpeg
"""

import subprocess
import os
import re
import shutil
from pathlib import Path
from typing import Callable, Optional

VIDEO_EXTENSIONS = {'.mp4', '.mov', '.avi', '.mkv', '.m4v', '.mts', '.m2ts'}
DEFAULT_TARGET_SIZE_MB = 100

# Common paths where ffmpeg might be installed
FFMPEG_SEARCH_PATHS = [
    '/opt/homebrew/bin',      # Homebrew on Apple Silicon
    '/usr/local/bin',         # Homebrew on Intel Mac / manual install
    '/usr/bin',               # System install
    '/opt/local/bin',         # MacPorts
]

# Cache for found ffmpeg/ffprobe paths
_ffmpeg_path: Optional[str] = None
_ffprobe_path: Optional[str] = None


def _find_executable(name: str) -> Optional[str]:
    """Find executable in common paths or PATH."""
    # First check if it's in PATH
    try:
        result = subprocess.run(['which', name], capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass

    # Search in common paths
    for search_path in FFMPEG_SEARCH_PATHS:
        exe_path = Path(search_path) / name
        if exe_path.exists() and os.access(exe_path, os.X_OK):
            return str(exe_path)

    return None


def get_ffmpeg_path() -> Optional[str]:
    """Get path to ffmpeg executable."""
    global _ffmpeg_path
    if _ffmpeg_path is None:
        _ffmpeg_path = _find_executable('ffmpeg')
    return _ffmpeg_path


def get_ffprobe_path() -> Optional[str]:
    """Get path to ffprobe executable."""
    global _ffprobe_path
    if _ffprobe_path is None:
        _ffprobe_path = _find_executable('ffprobe')
    return _ffprobe_path


def check_ffmpeg() -> bool:
    """Check if ffmpeg is installed."""
    return get_ffmpeg_path() is not None and get_ffprobe_path() is not None


def get_video_duration(file_path: Path) -> float:
    """Get video duration in seconds using ffprobe."""
    ffprobe = get_ffprobe_path()
    if not ffprobe:
        raise RuntimeError("ffprobe not found")
    cmd = [
        ffprobe, '-v', 'error',
        '-show_entries', 'format=duration',
        '-of', 'default=noprint_wrappers=1:nokey=1',
        str(file_path)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {result.stderr}")
    return float(result.stdout.strip())


def get_file_size_mb(file_path: Path) -> float:
    """Get file size in MB."""
    return file_path.stat().st_size / (1024 * 1024)


def is_video_file(path: Path) -> bool:
    """Check if path is a video file."""
    return path.is_file() and path.suffix.lower() in VIDEO_EXTENSIONS


def get_video_files(directory: Path) -> list[Path]:
    """Get all video files in a directory."""
    return [
        f for f in directory.iterdir()
        if f.is_file() and f.suffix.lower() in VIDEO_EXTENSIONS
    ]


def get_video_files_from_input(input_path: Path) -> list[Path]:
    """Get video files from a file or directory path."""
    if input_path.is_file():
        if is_video_file(input_path):
            return [input_path]
        return []
    elif input_path.is_dir():
        return get_video_files(input_path)
    return []


def parse_ffmpeg_time(time_str: str) -> float:
    """Parse FFmpeg time string (HH:MM:SS.ms) to seconds."""
    match = re.match(r'(\d+):(\d+):(\d+\.?\d*)', time_str)
    if match:
        h, m, s = match.groups()
        return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0


def run_ffmpeg_with_progress(
    cmd: list[str],
    duration: float,
    phase: str,
    on_progress: Optional[Callable[[str], None]] = None,
    should_stop: Optional[Callable[[], bool]] = None
) -> bool:
    """
    Run FFmpeg command and report progress.

    Args:
        cmd: FFmpeg command list
        duration: Total video duration in seconds
        phase: Phase name (e.g., "Pass 1/2", "Pass 2/2")
        on_progress: Callback for progress updates
        should_stop: Callback to check if we should stop

    Returns:
        True if successful, False otherwise
    """
    def log(msg: str):
        if on_progress:
            on_progress(msg)

    process = subprocess.Popen(
        cmd,
        stderr=subprocess.PIPE,
        stdout=subprocess.PIPE,
        universal_newlines=True
    )

    last_percent = -1

    try:
        for line in process.stderr:
            # Check if we should stop
            if should_stop and should_stop():
                process.terminate()
                process.wait(timeout=5)
                log("Stopped by user")
                return False

            # Parse time= from FFmpeg output
            time_match = re.search(r'time=(\d+:\d+:\d+\.?\d*)', line)
            if time_match and duration > 0:
                current_time = parse_ffmpeg_time(time_match.group(1))
                percent = min(100, int((current_time / duration) * 100))

                # Report every 5% to avoid too many updates
                if percent >= last_percent + 5:
                    last_percent = percent
                    log(f"{phase}: {percent}%")

        process.wait()
        return process.returncode == 0
    except Exception:
        process.terminate()
        return False


def compress_video(
    input_path: Path,
    output_path: Path,
    target_size_mb: float,
    on_progress: Optional[Callable[[str], None]] = None,
    should_stop: Optional[Callable[[], bool]] = None
) -> bool:
    """
    Compress video to target size using two-pass encoding.

    Args:
        input_path: Source video file
        output_path: Destination path for compressed video
        target_size_mb: Target file size in MB
        on_progress: Optional callback for progress updates
        should_stop: Optional callback to check if we should stop

    Returns:
        True if successful, False otherwise.
    """
    import tempfile

    def log(msg: str):
        if on_progress:
            on_progress(msg)

    try:
        duration = get_video_duration(input_path)
    except Exception as e:
        log(f"Error getting duration: {e}")
        return False

    # Calculate target bitrate (in kbps)
    audio_bitrate_kbps = 128
    target_size_bits = target_size_mb * 8 * 1024 * 1024
    total_bitrate_kbps = (target_size_bits / duration) / 1000
    video_bitrate_kbps = max(500, int(total_bitrate_kbps - audio_bitrate_kbps))

    # Format duration as mm:ss
    mins, secs = divmod(int(duration), 60)
    log(f"Duration: {mins}m {secs}s")
    log(f"Video bitrate: {video_bitrate_kbps} kbps")
    log(f"Audio bitrate: {audio_bitrate_kbps} kbps")

    # Create output directory if needed
    output_path.parent.mkdir(parents=True, exist_ok=True)

    null_output = '/dev/null' if os.name != 'nt' else 'NUL'

    ffmpeg = get_ffmpeg_path()
    if not ffmpeg:
        log("ffmpeg not found")
        return False

    # Use temp directory for pass log files (fixes issue with DMG app)
    passlog_path = Path(tempfile.gettempdir()) / f"ffmpeg2pass-{input_path.stem}"

    # Pass 1
    log("Pass 1/2 (analyzing):")
    pass1_cmd = [
        ffmpeg, '-y', '-i', str(input_path),
        '-c:v', 'libx264', '-preset', 'medium',
        '-b:v', f'{video_bitrate_kbps}k',
        '-pass', '1',
        '-passlogfile', str(passlog_path),
        '-an', '-f', 'null', null_output
    ]

    if not run_ffmpeg_with_progress(pass1_cmd, duration, "Pass 1/2", on_progress, should_stop):
        log("Pass 1 failed")
        return False

    # Check stop before pass 2
    if should_stop and should_stop():
        log("Stopped by user")
        return False

    # Pass 2
    log("Pass 2/2 (compressing):")
    pass2_cmd = [
        ffmpeg, '-y', '-i', str(input_path),
        '-c:v', 'libx264', '-preset', 'medium',
        '-b:v', f'{video_bitrate_kbps}k',
        '-pass', '2',
        '-passlogfile', str(passlog_path),
        '-c:a', 'aac', '-b:a', f'{audio_bitrate_kbps}k',
        str(output_path)
    ]

    if not run_ffmpeg_with_progress(pass2_cmd, duration, "Pass 2/2", on_progress, should_stop):
        log("Pass 2 failed")
        return False

    # Clean up pass log files
    for f in Path(tempfile.gettempdir()).glob(f'ffmpeg2pass-{input_path.stem}*'):
        try:
            f.unlink()
        except Exception:
            pass

    return True


class VideoConverter:
    """Video converter with progress callbacks and stop support."""

    def __init__(self):
        self.should_stop = False

    def stop(self):
        """Request stop processing."""
        self.should_stop = True

    def process_input(
        self,
        input_path: Path,
        output_dir: Path,
        target_size_mb: float = DEFAULT_TARGET_SIZE_MB,
        on_file_start: Optional[Callable[[int, int, Path, float], None]] = None,
        on_file_progress: Optional[Callable[[str], None]] = None,
        on_file_complete: Optional[Callable[[Path, float, float, bool], None]] = None,
        on_complete: Optional[Callable[[int, int], None]] = None,
    ):
        """
        Process video file(s) from input path (file or directory).

        Args:
            input_path: Source file or directory
            output_dir: Destination directory for compressed videos
            target_size_mb: Target file size in MB
            on_file_start: Callback(index, total, file_path, original_size_mb)
            on_file_progress: Callback(message) for compression progress
            on_file_complete: Callback(file_path, original_size, new_size, success)
            on_complete: Callback(success_count, skip_count)
        """
        self.should_stop = False

        video_files = get_video_files_from_input(input_path)
        if not video_files:
            if on_complete:
                on_complete(0, 0)
            return

        output_dir.mkdir(parents=True, exist_ok=True)

        success_count = 0
        skip_count = 0

        for i, video_file in enumerate(video_files):
            if self.should_stop:
                break

            original_size = get_file_size_mb(video_file)

            if on_file_start:
                on_file_start(i + 1, len(video_files), video_file, original_size)

            output_path = output_dir / video_file.with_suffix('.mp4').name

            # Skip if already under target size
            if original_size <= target_size_mb:
                shutil.copy2(video_file, output_path)
                skip_count += 1
                if on_file_complete:
                    on_file_complete(video_file, original_size, original_size, True)
                continue

            # Compress
            success = compress_video(
                video_file, output_path, target_size_mb,
                on_progress=on_file_progress,
                should_stop=lambda: self.should_stop
            )

            if success and output_path.exists():
                new_size = get_file_size_mb(output_path)
                success_count += 1
            else:
                new_size = 0

            if on_file_complete:
                on_file_complete(video_file, original_size, new_size, success)

        if on_complete:
            on_complete(success_count, skip_count)
