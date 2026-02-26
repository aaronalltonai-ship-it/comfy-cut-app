import json
import os
from typing import List

from .config import AppConfig
from .ffmpeg_utils import (
    ensure_dir,
    extract_audio,
    detect_silence,
    cut_segment,
    get_duration_seconds,
)
from .cuts import Segment, merge_segments, invert_segments, filter_short_segments
from .transitions import concat_with_xfade
from .lipsync import apply_lipsync
from .slop import detect_slop_with_whisper


def load_slop_json(path: str) -> List[Segment]:
    if not path:
        return []
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    segments = []
    for item in data:
        segments.append(Segment(float(item["start"]), float(item["end"]), item.get("reason", "slop")))
    return segments


def process_video(
    input_video: str,
    output_video: str,
    config: AppConfig,
    slop_json: str = "",
    silence_db: str = "-30dB",
    silence_min: float = 0.35,
    pad: float = 0.05,
    min_keep: float = 0.5,
    transition: str = "fade",
    transition_duration: float = 0.25,
    lipsync_mode: str = "none",
    lipsync_workflow: str = "workflows/lipsync.json",
    auto_slop: bool = False,
) -> str:
    ensure_dir(config.workspace)
    audio_path = os.path.join(config.workspace, "audio.wav")
    extract_audio(config.ffmpeg, input_video, audio_path)

    total = get_duration_seconds(config.ffprobe, input_video)
    silence = detect_silence(config.ffmpeg, audio_path, noise_db=silence_db, min_silence=silence_min)
    silence_segments = [Segment(s, e, "silence") for s, e in silence]

    slop_segments = load_slop_json(slop_json)
    if auto_slop:
        slop_segments.extend(detect_slop_with_whisper(audio_path))

    remove_segments = merge_segments(silence_segments + slop_segments, pad=pad)
    keep_segments = invert_segments(total, remove_segments)
    keep_segments = filter_short_segments(keep_segments, min_keep)

    clips = []
    for idx, seg in enumerate(keep_segments):
        clip_path = os.path.join(config.workspace, f"clip_{idx:03d}.mp4")
        cut_segment(config.ffmpeg, input_video, seg.start, seg.end, clip_path)
        clips.append(clip_path)

    merged_path = os.path.join(config.workspace, "merged.mp4")
    concat_with_xfade(
        config.ffmpeg,
        config.ffprobe,
        clips,
        merged_path,
        transition=transition,
        duration=transition_duration,
    )

    final_path = apply_lipsync(
        merged_path,
        output_video,
        lipsync_mode,
        config.comfy_url,
        lipsync_workflow,
        lipsync_cmd=config.lipsync_cmd,
    )
    return final_path
