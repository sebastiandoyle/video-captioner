# Video Captioner

AI-powered video description and cataloguing tool.

## Quick Start
Use the `/caption` slash command: `/caption path/to/videos/`

## Dependencies
- ffmpeg and ffprobe (install: `brew install ffmpeg`)
- Claude Code (for the slash command) OR Anthropic API key (for the Python CLI)

## Structure
- `.claude/commands/caption.md` — Claude Code slash command skill
- `scripts/caption_video.py` — Standalone Python CLI
- `scripts/extract_frames.sh` — Frame extraction helper
- `docs/` — GitHub Pages landing page

## How It Works
1. Finds video files in the target directory
2. Extracts frames at 20%, 50%, 80% through each video using ffmpeg
3. Sends frames to Claude's vision model for description
4. Outputs a structured markdown INDEX.md with descriptions and metadata
