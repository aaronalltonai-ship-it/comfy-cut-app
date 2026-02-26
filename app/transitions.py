from typing import List
from .ffmpeg_utils import run_cmd, get_duration_seconds


def concat_with_xfade(
    ffmpeg: str,
    ffprobe: str,
    clip_paths: List[str],
    output_path: str,
    transition: str = "fade",
    duration: float = 0.25,
) -> None:
    if not clip_paths:
        raise ValueError("No clips to merge.")

    if len(clip_paths) == 1:
        run_cmd([ffmpeg, "-y", "-i", clip_paths[0], "-c", "copy", output_path])
        return

    inputs = []
    for clip in clip_paths:
        inputs.extend(["-i", clip])

    durations = [get_duration_seconds(ffprobe, clip) for clip in clip_paths]
    filter_parts = []
    v_prev = "[0:v]"
    a_prev = "[0:a]"
    offset = max(0.0, durations[0] - duration)

    for i in range(1, len(clip_paths)):
        v_out = f"[v{i}]"
        a_out = f"[a{i}]"
        filter_parts.append(
            f"{v_prev}[{i}:v]xfade=transition={transition}:duration={duration}:offset={offset:.3f}{v_out}"
        )
        filter_parts.append(
            f"{a_prev}[{i}:a]acrossfade=d={duration}{a_out}"
        )
        offset += max(0.0, durations[i] - duration)
        v_prev = v_out
        a_prev = a_out

    filter_complex = ";".join(filter_parts)
    cmd = [ffmpeg, "-y"] + inputs + ["-filter_complex", filter_complex, "-map", v_prev, "-map", a_prev, output_path]
    run_cmd(cmd)
