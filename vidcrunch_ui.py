#!/usr/bin/env python3
"""
VidCrunch - Crunch your videos down to size
"""

import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    HAS_DND = True
except ImportError:
    HAS_DND = False

from vidcrunch_core import VideoConverter, check_ffmpeg, get_video_files_from_input


class VidCrunchApp:
    def __init__(self, root):
        self.root = root
        self.root.title("VidCrunch")
        self.root.geometry("600x560")
        self.root.resizable(True, True)

        self.converter = VideoConverter()
        self.setup_ui()

    def setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = ttk.Label(main_frame, text="VidCrunch", font=('Helvetica', 24, 'bold'))
        title_label.pack(pady=(0, 5))

        subtitle_label = ttk.Label(main_frame, text="Crunch your videos down to size", font=('Helvetica', 12))
        subtitle_label.pack(pady=(0, 20))

        # Input (file or directory)
        input_label_text = "Input"
        if HAS_DND:
            input_label_text += " (drop file/folder)"
        input_frame = ttk.LabelFrame(main_frame, text=input_label_text, padding="10")
        input_frame.pack(fill=tk.X, pady=(0, 10))

        self.input_var = tk.StringVar()
        self.input_entry = ttk.Entry(input_frame, textvariable=self.input_var)
        self.input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        input_file_btn = ttk.Button(input_frame, text="File", command=self.browse_input_file)
        input_file_btn.pack(side=tk.RIGHT, padx=(5, 0))

        input_dir_btn = ttk.Button(input_frame, text="Folder", command=self.browse_input_dir)
        input_dir_btn.pack(side=tk.RIGHT)

        # Output directory
        output_label_text = "Output Directory"
        if HAS_DND:
            output_label_text += " (drop folder here)"
        output_frame = ttk.LabelFrame(main_frame, text=output_label_text, padding="10")
        output_frame.pack(fill=tk.X, pady=(0, 10))

        self.output_var = tk.StringVar()
        self.output_entry = ttk.Entry(output_frame, textvariable=self.output_var)
        self.output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        output_btn = ttk.Button(output_frame, text="Browse...", command=self.browse_output)
        output_btn.pack(side=tk.RIGHT)

        # Setup drag and drop if available
        if HAS_DND:
            self.setup_dnd()

        # Target size
        size_frame = ttk.LabelFrame(main_frame, text="Target Size", padding="10")
        size_frame.pack(fill=tk.X, pady=(0, 10))

        size_inner = ttk.Frame(size_frame)
        size_inner.pack(fill=tk.X)

        self.size_var = tk.StringVar(value="100")
        size_entry = ttk.Entry(size_inner, textvariable=self.size_var, width=10)
        size_entry.pack(side=tk.LEFT)

        ttk.Label(size_inner, text="MB (max file size)").pack(side=tk.LEFT, padx=(5, 0))

        # Progress section
        progress_frame = ttk.LabelFrame(main_frame, text="Progress", padding="10")
        progress_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.progress_var = tk.DoubleVar()
        progress_inner = ttk.Frame(progress_frame)
        progress_inner.pack(fill=tk.X, pady=(0, 10))

        self.progress_bar = ttk.Progressbar(progress_inner, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.progress_label = ttk.Label(progress_inner, text="0%", width=5)
        self.progress_label.pack(side=tk.RIGHT, padx=(10, 0))

        self.status_var = tk.StringVar(value="Ready")
        status_label = ttk.Label(progress_frame, textvariable=self.status_var)
        status_label.pack(anchor=tk.W)

        # Log area
        self.log_text = tk.Text(progress_frame, height=8, state=tk.DISABLED, font=('Courier', 11))
        self.log_text.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        scrollbar = ttk.Scrollbar(self.log_text, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)

        # Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))

        self.start_btn = ttk.Button(btn_frame, text="Crunch!", command=self.start_processing)
        self.start_btn.pack(side=tk.LEFT)

        self.stop_btn = ttk.Button(btn_frame, text="Stop", command=self.stop_processing, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=(10, 0))

    def browse_input_file(self):
        filetypes = [("Video files", "*.mp4 *.mov *.avi *.mkv *.m4v *.mts *.m2ts"), ("All files", "*.*")]
        file = filedialog.askopenfilename(title="Select Video File", filetypes=filetypes)
        if file:
            self.input_var.set(file)

    def browse_input_dir(self):
        directory = filedialog.askdirectory(title="Select Input Directory")
        if directory:
            self.input_var.set(directory)

    def browse_output(self):
        directory = filedialog.askdirectory(title="Select Output Directory")
        if directory:
            self.output_var.set(directory)

    def setup_dnd(self):
        self.input_entry.drop_target_register(DND_FILES)
        self.input_entry.dnd_bind('<<Drop>>', self.on_input_drop)
        self.output_entry.drop_target_register(DND_FILES)
        self.output_entry.dnd_bind('<<Drop>>', self.on_output_drop)

    def parse_drop_path(self, event):
        path = event.data
        # Handle paths wrapped in braces (macOS/Linux with spaces)
        if path.startswith('{') and path.endswith('}'):
            path = path[1:-1]
        return Path(path)

    def on_input_drop(self, event):
        path = self.parse_drop_path(event)
        if path.exists():
            self.input_var.set(str(path))

    def on_output_drop(self, event):
        path = self.parse_drop_path(event)
        if path.is_dir():
            self.output_var.set(str(path))
        elif path.is_file():
            self.output_var.set(str(path.parent))

    def log(self, message: str):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def clear_log(self):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.progress_label.config(text="0%")

    def start_processing(self):
        input_path = self.input_var.get().strip()
        output_dir = self.output_var.get().strip()

        if not input_path:
            messagebox.showerror("Error", "Please select input file or folder")
            return

        if not output_dir:
            messagebox.showerror("Error", "Please select an output directory")
            return

        if not Path(input_path).exists():
            messagebox.showerror("Error", "Input does not exist")
            return

        try:
            target_size = float(self.size_var.get())
            if target_size <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid target size")
            return

        # Check for videos
        video_files = get_video_files_from_input(Path(input_path))
        if not video_files:
            messagebox.showinfo("Info", "No video files found")
            return

        self.start_btn.config(state=tk.DISABLED, text="Crunching...")
        self.stop_btn.config(state=tk.NORMAL)
        self.clear_log()
        self.progress_var.set(0)

        self.log(f"Found {len(video_files)} video(s)")

        thread = threading.Thread(
            target=self.run_converter,
            args=(Path(input_path), Path(output_dir), target_size),
            daemon=True
        )
        thread.start()

    def stop_processing(self):
        self.converter.stop()
        self.status_var.set("Stopping...")
        self.log("\nStopping... please wait")

    def update_progress(self, percent: float):
        self.progress_var.set(percent)
        self.progress_label.config(text=f"{percent:.0f}%")

    def run_converter(self, input_path: Path, output_dir: Path, target_size: float):
        self.current_file_index = 0
        self.total_files = 0

        def on_file_start(index, total, file_path, original_size):
            self.current_file_index = index
            self.total_files = total
            progress = ((index - 1) / total) * 100
            self.root.after(0, lambda p=progress: self.update_progress(p))
            self.root.after(0, lambda: self.status_var.set(f"Processing: {file_path.name}"))
            self.root.after(0, lambda: self.log(f"\n[{index}/{total}] {file_path.name}"))
            self.root.after(0, lambda: self.log(f"  Input: {original_size:.1f}MB"))
            self.root.after(0, lambda: self.log(f"  Target: {target_size:.0f}MB"))

        def on_file_progress(message):
            self.root.after(0, lambda: self.log(f"  {message}"))
            # Update overall progress based on encoding progress
            # Each file has 2 passes, so we divide by 2
            match = None
            if "Pass 1/2:" in message and "%" in message:
                try:
                    pct = int(message.split(":")[1].strip().replace("%", ""))
                    # Pass 1 = 0-50% of this file's work
                    file_progress = pct * 0.5
                    match = True
                except:
                    pass
            elif "Pass 2/2:" in message and "%" in message:
                try:
                    pct = int(message.split(":")[1].strip().replace("%", ""))
                    # Pass 2 = 50-100% of this file's work
                    file_progress = 50 + (pct * 0.5)
                    match = True
                except:
                    pass

            if match and self.total_files > 0:
                # Overall progress: completed files + current file progress
                base = ((self.current_file_index - 1) / self.total_files) * 100
                current = (file_progress / 100) * (100 / self.total_files)
                overall = base + current
                self.root.after(0, lambda p=overall: self.update_progress(p))

        def on_file_complete(file_path, original_size, new_size, success):
            if success and new_size > 0:
                if new_size < original_size:
                    reduction = (1 - new_size / original_size) * 100
                    self.root.after(0, lambda: self.log(f"  Output: {new_size:.1f}MB ({reduction:.0f}% smaller)"))
                    self.root.after(0, lambda: self.log(f"  Status: Completed"))
                else:
                    self.root.after(0, lambda: self.log(f"  Status: Copied (already under target)"))
            else:
                self.root.after(0, lambda: self.log(f"  Status: Failed"))

        def on_complete(success_count, skip_count):
            self.root.after(0, lambda: self.update_progress(100))
            self.root.after(0, lambda: self.log(f"\n{'='*40}"))
            self.root.after(0, lambda: self.log(f"All done! {success_count} compressed, {skip_count} copied"))
            self.root.after(0, self.processing_complete)

        self.converter.process_input(
            input_path, output_dir, target_size,
            on_file_start=on_file_start,
            on_file_progress=on_file_progress,
            on_file_complete=on_file_complete,
            on_complete=on_complete,
        )

    def processing_complete(self):
        self.start_btn.config(state=tk.NORMAL, text="Crunch!")
        self.stop_btn.config(state=tk.DISABLED)
        if self.converter.should_stop:
            self.status_var.set("Stopped")
        else:
            self.status_var.set("Done!")


def main():
    if not check_ffmpeg():
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "FFmpeg Not Found",
            "FFmpeg is required but not installed.\n\nInstall with: brew install ffmpeg"
        )
        return

    if HAS_DND:
        root = TkinterDnD.Tk()
    else:
        root = tk.Tk()
    app = VidCrunchApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
