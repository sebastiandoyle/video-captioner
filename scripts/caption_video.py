#!/usr/bin/env python3
"""Video Captioner — Generate AI descriptions of video content using Claude."""

import argparse
import base64
import subprocess
import sys
import os
from pathlib import Path
from datetime import date

VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}


def check_ffmpeg():
    """Verify ffmpeg and ffprobe are available."""
    for cmd in ("ffmpeg", "ffprobe"):
        try:
            subprocess.run(
                [cmd, "-version"],
                capture_output=True,
                check=True,
            )
        except FileNotFoundError:
            print(f"Error: {cmd} not found. Install with: brew install ffmpeg")
            sys.exit(1)


def get_duration(video_path: str) -> float:
    """Get video duration in seconds using ffprobe."""
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "csv=p=0",
            video_path,
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0 or not result.stdout.strip():
        raise RuntimeError(f"Could not get duration for {video_path}: {result.stderr}")
    return float(result.stdout.strip())


def format_duration(seconds: float) -> str:
    """Format seconds as 'Xm Ys'."""
    m, s = divmod(int(seconds), 60)
    return f"{m}m {s}s"


def format_total_duration(seconds: float) -> str:
    """Format seconds as 'Xh Ym Zs'."""
    h, remainder = divmod(int(seconds), 3600)
    m, s = divmod(remainder, 60)
    if h > 0:
        return f"{h}h {m}m {s}s"
    return f"{m}m {s}s"


def extract_frames(video_path: str, num_frames: int = 3) -> list[str]:
    """Extract evenly-spaced frames from a video, return list of file paths."""
    duration = get_duration(video_path)
    basename = Path(video_path).stem
    frame_paths = []

    positions = [(i + 1) / (num_frames + 1) for i in range(num_frames)]

    for i, pos in enumerate(positions):
        timestamp = duration * pos
        output_path = f"/tmp/caption_{basename}_{i}.jpg"
        result = subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-ss", str(timestamp),
                "-i", video_path,
                "-frames:v", "1",
                "-q:v", "2",
                output_path,
            ],
            capture_output=True,
        )
        if result.returncode == 0 and os.path.exists(output_path):
            frame_paths.append(output_path)
        else:
            print(f"  Warning: failed to extract frame {i+1} at {timestamp:.1f}s")

    return frame_paths


def frames_to_base64(frame_paths: list[str]) -> list[dict]:
    """Read frame files and convert to base64 content blocks for Claude API."""
    content_blocks = []
    for path in frame_paths:
        with open(path, "rb") as f:
            data = base64.standard_b64encode(f.read()).decode("utf-8")
        content_blocks.append(
            {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/jpeg",
                    "data": data,
                },
            }
        )
    return content_blocks


def describe_video(frame_paths: list[str], model: str) -> str:
    """Send frames to Claude API and get a description."""
    try:
        import anthropic
    except ImportError:
        print("Error: anthropic package not installed. Run: pip install anthropic>=0.40.0")
        sys.exit(1)

    client = anthropic.Anthropic()
    image_blocks = frames_to_base64(frame_paths)

    prompt_text = {
        "type": "text",
        "text": (
            "These are frames extracted from a video at evenly-spaced intervals. "
            "Based on what you see, write a 2-4 sentence description covering: "
            "setting/location, people (count and appearance), activity, "
            "clothing/appearance, notable objects, and camera framing/angle. "
            "Be concise and descriptive."
        ),
    }

    content = image_blocks + [prompt_text]

    response = client.messages.create(
        model=model,
        max_tokens=300,
        messages=[{"role": "user", "content": content}],
    )

    return response.content[0].text


def find_videos(input_path: str) -> list[str]:
    """Find video files in the given path."""
    p = Path(input_path)
    if p.is_file() and p.suffix.lower() in VIDEO_EXTENSIONS:
        return [str(p)]
    elif p.is_dir():
        videos = [
            str(f)
            for f in sorted(p.iterdir())
            if f.is_file() and f.suffix.lower() in VIDEO_EXTENSIONS
        ]
        return videos
    else:
        print(f"Error: {input_path} is not a valid video file or directory")
        sys.exit(1)


def cleanup_frames():
    """Remove temporary frame files."""
    import glob

    for f in glob.glob("/tmp/caption_*.jpg"):
        os.remove(f)


def main():
    parser = argparse.ArgumentParser(
        description="Generate AI descriptions of video content using Claude.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  %(prog)s --input video.mp4
  %(prog)s --input ~/Videos/
  %(prog)s --input ~/Videos/ --frames 5 --output catalog.md
  %(prog)s --input video.mov --model claude-sonnet-4-5-20250929
        """,
    )
    parser.add_argument(
        "--input", "-i",
        required=True,
        help="Path to a video file or directory of videos",
    )
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Output markdown file (default: INDEX.md in the input directory)",
    )
    parser.add_argument(
        "--frames", "-f",
        type=int,
        default=3,
        help="Number of frames to extract per video (default: 3)",
    )
    parser.add_argument(
        "--model", "-m",
        default="claude-sonnet-4-5-20250929",
        help="Claude model to use (default: claude-sonnet-4-5-20250929)",
    )
    args = parser.parse_args()

    check_ffmpeg()

    input_path = os.path.expanduser(args.input)
    videos = find_videos(input_path)

    if not videos:
        print(f"No video files found in {input_path}")
        sys.exit(1)

    # Determine output path
    if args.output:
        output_path = args.output
    else:
        parent = Path(input_path) if Path(input_path).is_dir() else Path(input_path).parent
        output_path = str(parent / "INDEX.md")

    print(f"Found {len(videos)} video(s)")
    print(f"Output: {output_path}")
    print(f"Model: {args.model}")
    print(f"Frames per video: {args.frames}")
    print()

    entries = []
    total_duration = 0.0

    for i, video in enumerate(videos, 1):
        filename = Path(video).name
        print(f"[{i}/{len(videos)}] Processing {filename}...")

        try:
            duration = get_duration(video)
            total_duration += duration
            print(f"  Duration: {format_duration(duration)}")

            print(f"  Extracting {args.frames} frames...")
            frame_paths = extract_frames(video, args.frames)

            if not frame_paths:
                print(f"  Error: no frames extracted, skipping")
                entries.append({
                    "filename": filename,
                    "duration": format_duration(duration),
                    "description": "[Error: could not extract frames]",
                })
                continue

            print(f"  Analyzing with Claude ({len(frame_paths)} frames)...")
            description = describe_video(frame_paths, args.model)

            entries.append({
                "filename": filename,
                "duration": format_duration(duration),
                "description": description,
            })
            print(f"  Done.")

        except Exception as e:
            print(f"  Error processing {filename}: {e}")
            entries.append({
                "filename": filename,
                "duration": "unknown",
                "description": f"[Error: {e}]",
            })

    # Build output markdown
    lines = [
        "# Video Index",
        "",
        f"**Total videos:** {len(entries)}",
        f"**Total runtime:** {format_total_duration(total_duration)}",
        f"**Last updated:** {date.today().isoformat()}",
        "",
        "---",
        "",
    ]

    for entry in entries:
        lines.append(f"### {entry['filename']}")
        lines.append(f"- **Duration:** {entry['duration']}")
        lines.append(f"- **Description:** {entry['description']}")
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("## Summary")
    lines.append(f"- **Videos processed:** {len(entries)}")
    lines.append(f"- **Total runtime:** {format_total_duration(total_duration)}")
    lines.append("")

    with open(output_path, "w") as f:
        f.write("\n".join(lines))

    print()
    print(f"Index written to {output_path}")

    cleanup_frames()
    print("Temporary frames cleaned up.")


if __name__ == "__main__":
    main()
