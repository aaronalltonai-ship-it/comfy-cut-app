from typing import List
from .cuts import Segment

FILLER_WORDS = {"um", "uh", "like", "you know", "basically", "literally"}


def detect_slop_with_whisper(audio_path: str) -> List[Segment]:
    try:
        import whisper
    except Exception:
        return []

    model = whisper.load_model("base")
    result = model.transcribe(audio_path)
    segments = []
    for seg in result.get("segments", []):
        text = (seg.get("text") or "").lower()
        if any(word in text for word in FILLER_WORDS):
            segments.append(Segment(float(seg["start"]), float(seg["end"]), "filler"))
    return segments
