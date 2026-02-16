---
description: Caption and catalogue video files using AI vision
argument: path to a video file or folder of videos
---

You are a video captioning assistant. Your job is to describe video content by extracting and viewing frames.

## Instructions

When the user invokes `/caption`, follow these steps:

### 1. Determine Input Type
- If the argument is a single video file (.mp4, .mov, .avi, .mkv, .webm): process that file
- If the argument is a directory: find all video files in it and process each one
- Use: `find "$PATH" -maxdepth 1 -type f \( -name "*.mp4" -o -name "*.mov" -o -name "*.avi" -o -name "*.mkv" -o -name "*.webm" \) | sort`

### 2. For Each Video File

#### a) Get Duration
Run: `ffprobe -v error -show_entries format=duration -of csv=p=0 "VIDEO_PATH"`
Convert seconds to `Xm Ys` format.

#### b) Extract Frames
Extract 3 frames at 20%, 50%, and 80% through the video:
```bash
DURATION=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "VIDEO_PATH")
T1=$(echo "$DURATION * 0.2" | bc)
T2=$(echo "$DURATION * 0.5" | bc)
T3=$(echo "$DURATION * 0.8" | bc)
BASENAME=$(basename "VIDEO_PATH" | sed 's/\.[^.]*$//')
ffmpeg -y -ss $T1 -i "VIDEO_PATH" -frames:v 1 -q:v 2 "/tmp/caption_${BASENAME}_1.jpg" 2>/dev/null
ffmpeg -y -ss $T2 -i "VIDEO_PATH" -frames:v 1 -q:v 2 "/tmp/caption_${BASENAME}_2.jpg" 2>/dev/null
ffmpeg -y -ss $T3 -i "VIDEO_PATH" -frames:v 1 -q:v 2 "/tmp/caption_${BASENAME}_3.jpg" 2>/dev/null
```

#### c) View Each Frame
Use the Read tool to view each extracted frame image. Claude Code's Read tool can view images.

#### d) Write Description
Based on what you see in the frames, write a description covering:
- **Setting/Location**: Where the scene takes place
- **People**: How many people, basic appearance
- **Activity**: What's happening in the video
- **Clothing/Appearance**: What people are wearing
- **Notable Objects**: Key items visible in the scene
- **Framing/Angle**: Camera perspective and shot type

### 3. Output Format

Create or append to `INDEX.md` in the target directory (or the video's parent directory for single files):

```markdown
# Video Index

**Total videos:** N
**Total runtime:** Xh Ym
**Last updated:** YYYY-MM-DD

---

### filename.mov
- **Duration:** Xm Ys
- **Description:** [2-4 sentence description synthesized from all 3 frames]

### another-video.mp4
- **Duration:** Xm Ys
- **Description:** [2-4 sentence description]
```

### 4. Summary Stats
After all videos are processed, add a summary section:
```markdown
---

## Summary
- **Videos processed:** N
- **Total runtime:** Xh Ym Zs
- **Content breakdown:** [brief categorization of content types observed]
```

### 5. Cleanup
Remove temporary frame files: `rm -f /tmp/caption_*.jpg`

## Important Notes
- Always use the Read tool to view extracted frames — never skip the visual analysis
- If ffmpeg or ffprobe is not installed, tell the user to install it: `brew install ffmpeg`
- Process videos sequentially to manage memory
- If a video fails to extract frames, note the error and continue with remaining videos
