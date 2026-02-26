from dataclasses import dataclass
import os


@dataclass
class AppConfig:
    ffmpeg: str = os.environ.get("FFMPEG_PATH", "ffmpeg")
    ffprobe: str = os.environ.get("FFPROBE_PATH", "ffprobe")
    comfy_url: str = os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188")
    comfy_dir: str = os.environ.get("COMFYUI_DIR", r"D:\workspace\ComfyUI-official")
    workspace: str = os.environ.get("CUT_APP_WORKSPACE", "outputs")
    lipsync_cmd: str = os.environ.get("LIPSYNC_CMD", "")
