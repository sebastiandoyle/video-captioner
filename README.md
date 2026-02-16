# Video Captioner

> AI-powered video description and cataloguing tool — works as a Claude Code skill or standalone CLI.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## What It Does

Point it at a folder of videos. It extracts frames, sends them to Claude's vision model, and generates a structured markdown index with descriptions of every video.

Perfect for:
- Content creators cataloguing large video libraries
- Media teams needing searchable video descriptions
- Anyone with hundreds of videos and no metadata

## Installation

### Option 1: Claude Code Skill (Recommended)

1. Copy the skill to your Claude Code commands:
```bash
# From the repo root
cp -r .claude/commands/caption.md ~/.claude/commands/
```

2. In any Claude Code session:
```
/caption ~/Videos/my-collection/
```

### Option 2: Standalone Python CLI

```bash
pip install -r scripts/requirements.txt
export ANTHROPIC_API_KEY=your-key-here
python scripts/caption_video.py --input ~/Videos/my-collection/
```

### Option 3: Just the Frame Extraction

```bash
chmod +x scripts/extract_frames.sh
./scripts/extract_frames.sh video.mp4 3 ./frames/
```

## Requirements

- **ffmpeg** and **ffprobe**: `brew install ffmpeg` (macOS) or `apt install ffmpeg` (Linux)
- **Claude Code** (for the skill) or **Anthropic API key** (for the CLI)

## Usage

### Claude Code Skill

```
# Caption all videos in a folder
/caption ~/Videos/vacation-2025/

# Caption a single video
/caption ~/Videos/presentation.mp4
```

### Python CLI

```bash
# Basic usage
python scripts/caption_video.py --input ~/Videos/

# Custom output file
python scripts/caption_video.py --input ~/Videos/ --output catalog.md

# More frames for longer videos
python scripts/caption_video.py --input ~/Videos/ --frames 5
```

## Example Output

```markdown
# Video Index

**Total videos:** 5
**Total runtime:** 1h 23m
**Last updated:** 2026-02-16

---

### cooking-class-italian.mp4
- **Duration:** 24m 12s
- **Description:** Indoor cooking class in a professional kitchen. One instructor demonstrates pasta-making techniques to a small group. Stainless steel countertops, commercial equipment visible. Shot from a fixed tripod at counter height.

### morning-run-central-park.mov
- **Duration:** 8m 45s
- **Description:** POV footage of a morning jog through Central Park. Autumn foliage, other joggers visible on the path. Starts at the reservoir, passes the boathouse. GoPro chest-mount perspective with slight bounce.
```

See [examples/sample-output.md](examples/sample-output.md) for a full example with 8 videos.

## How It Works

1. **Find videos** — Scans the target directory for .mp4, .mov, .avi, .mkv, .webm files
2. **Extract frames** — Uses ffmpeg to capture frames at 20%, 50%, and 80% through each video
3. **Describe with AI** — Sends frames to Claude's vision model for detailed scene description
4. **Build index** — Compiles descriptions into a structured, searchable markdown file

## Contributing

PRs welcome. To add support for new video formats or output styles, see the skill file at `.claude/commands/caption.md`.

## License

MIT — see [LICENSE](LICENSE).

---

Built by [Sebastian Doyle](https://sebastiandoyle.me) — AI Systems Engineer.
