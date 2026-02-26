import subprocess
import json
import os
from typing import List, Tuple


def run_cmd(cmd: List[str], capture_output: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        check=True,
        capture_output=capture_output,
        text=True,
    )


def ensure_dir(path: str) -> None:
    if path and not os.path.exists(path):
        os.makedirs(path, exist_ok=True)


def get_duration_seconds(ffprobe: str, video_path: str) -> float:
    result = run_cmd(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            video_path,
        ]
    )
    data = json.loads(result.stdout)
    return float(data["format"]["duration"])


def extract_audio(ffmpeg: str, video_path: str, output_wav: str) -> None:
    run_cmd(
        [
            ffmpeg,
            "-y",
            "-i",
            video_path,
            "-ac",
            "1",
            "-ar",
            "16000",
            output_wav,
        ]
    )


def detect_silence(
    ffmpeg: str,
    audio_path: str,
    noise_db: str = "-30dB",
    min_silence: float = 0.35,
) -> List[Tuple[float, float]]:
    cmd = [
        ffmpeg,
        "-i",
        audio_path,
        "-af",
        f"silencedetect=noise={noise_db}:d={min_silence}",
        "-f",
        "null",
        "-",
    ]
    result = run_cmd(cmd, capture_output=True)
    lines = (result.stderr or "").splitlines()
    silence_segments = []
    start_time = None
    for line in lines:
        if "silence_start" in line:
            start_time = float(line.split("silence_start:")[1].strip())
        if "silence_end" in line and start_time is not None:
            end_part = line.split("silence_end:")[1]
            end_time = float(end_part.split("|")[0].strip())
            silence_segments.append((start_time, end_time))
            start_time = None
    return silence_segments


def cut_segment(ffmpeg: str, input_path: str, start: float, end: float, output_path: str) -> None:
    duration = max(0.01, end - start)
    run_cmd(
        [
            ffmpeg,
            "-y",
            "-ss",
            f"{start:.3f}",
            "-i",
            input_path,
            "-t",
            f"{duration:.3f}",
            "-c",
            "copy",
            output_path,
        ]
    )
