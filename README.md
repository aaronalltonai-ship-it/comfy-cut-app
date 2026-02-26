# Comfy Cut App

Intelligent video cutting pipeline that removes low‑quality moments, adds smooth transitions, and supports lip‑sync.

## What it does
1. Detects silence / dead‑air segments with ffmpeg.
2. Optionally detects “slop” segments from a JSON marker file or Whisper transcript.
3. Cuts and merges the remaining segments.
4. Adds smooth cross‑fade transitions.
5. Runs an optional lip‑sync pass (ComfyUI workflow or external tool).

## Quick Start
1. Install Python 3.10+.
2. Install ffmpeg and make sure `ffmpeg`/`ffprobe` are on PATH.
3. Install deps:
   - `pip install -r requirements.txt`
4. Run:
   - `python -m app.main --input "input.mp4" --output "output.mp4"`

## Optional: ComfyUI integration
1. Start ComfyUI locally (default `http://127.0.0.1:8188`).
2. Create or edit the workflows in `workflows/`.
3. Run with:
   - `python -m app.main --input input.mp4 --output output.mp4 --lipsync comfy`

## Optional: Slop markers
If you already have “bad moment” timestamps (e.g., from a model), provide a JSON file:
```json
[
  {"start": 12.0, "end": 18.5, "reason": "ramble"},
  {"start": 44.2, "end": 49.0, "reason": "filler"}
]
```
Then run:
`python -m app.main --input input.mp4 --output output.mp4 --slop-json markers.json`

## Output
All intermediate files are stored in `outputs/` by default.
