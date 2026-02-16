#!/bin/bash
# Extract evenly-spaced frames from a video file
# Usage: ./extract_frames.sh <video_path> [num_frames] [output_dir]

set -euo pipefail

VIDEO_PATH="${1:?Usage: $0 <video_path> [num_frames] [output_dir]}"
NUM_FRAMES="${2:-3}"
OUTPUT_DIR="${3:-/tmp}"

if ! command -v ffmpeg &>/dev/null || ! command -v ffprobe &>/dev/null; then
    echo "Error: ffmpeg and ffprobe are required. Install with: brew install ffmpeg"
    exit 1
fi

if [[ ! -f "$VIDEO_PATH" ]]; then
    echo "Error: file not found: $VIDEO_PATH"
    exit 1
fi

BASENAME=$(basename "$VIDEO_PATH" | sed 's/\.[^.]*$//')
DURATION=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VIDEO_PATH")

if [[ -z "$DURATION" ]]; then
    echo "Error: could not determine duration for $VIDEO_PATH"
    exit 1
fi

echo "Video: $VIDEO_PATH"
echo "Duration: ${DURATION}s"
echo "Extracting $NUM_FRAMES frames to $OUTPUT_DIR/"

mkdir -p "$OUTPUT_DIR"

for i in $(seq 1 "$NUM_FRAMES"); do
    # Position frames evenly: at 1/(n+1), 2/(n+1), ..., n/(n+1)
    TIMESTAMP=$(echo "scale=2; $DURATION * $i / ($NUM_FRAMES + 1)" | bc)
    OUTPUT_FILE="${OUTPUT_DIR}/caption_${BASENAME}_${i}.jpg"

    ffmpeg -y -ss "$TIMESTAMP" -i "$VIDEO_PATH" -frames:v 1 -q:v 2 "$OUTPUT_FILE" 2>/dev/null

    if [[ -f "$OUTPUT_FILE" ]]; then
        echo "  Frame $i: ${TIMESTAMP}s -> $OUTPUT_FILE"
    else
        echo "  Frame $i: FAILED at ${TIMESTAMP}s"
    fi
done

echo "Done."
