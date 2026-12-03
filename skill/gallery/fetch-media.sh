#!/usr/bin/env bash
# Download the motion-preview MP4s from the gallery-media release into
# gallery/media/ so reference clips are available locally. They are not tracked
# in git — assemble-media.py pulls the bulk gallery-media.zip plus any single
# mp4 uploaded after it.
set -euo pipefail
cd "$(dirname "$0")"
python3 assemble-media.py media --repo Vincentwei1021/video-shotcraft
echo "done: $(ls media/*.mp4 | wc -l | tr -d ' ') clips in gallery/media/"
