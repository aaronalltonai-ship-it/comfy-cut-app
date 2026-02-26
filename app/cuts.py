from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class Segment:
    start: float
    end: float
    reason: str = "unspecified"


def merge_segments(segments: List[Segment], pad: float = 0.0) -> List[Segment]:
    if not segments:
        return []
    sorted_segments = sorted(segments, key=lambda s: s.start)
    merged = [Segment(sorted_segments[0].start - pad, sorted_segments[0].end + pad, sorted_segments[0].reason)]
    for seg in sorted_segments[1:]:
        last = merged[-1]
        seg_start = seg.start - pad
        seg_end = seg.end + pad
        if seg_start <= last.end:
            last.end = max(last.end, seg_end)
            last.reason = f"{last.reason},{seg.reason}"
        else:
            merged.append(Segment(seg_start, seg_end, seg.reason))
    for seg in merged:
        seg.start = max(0.0, seg.start)
        seg.end = max(seg.start, seg.end)
    return merged


def invert_segments(total_duration: float, remove_segments: List[Segment]) -> List[Segment]:
    if total_duration <= 0:
        return []
    if not remove_segments:
        return [Segment(0.0, total_duration, "keep")]
    remove_segments = merge_segments(remove_segments, pad=0.0)
    keeps = []
    cursor = 0.0
    for seg in remove_segments:
        if seg.start > cursor:
            keeps.append(Segment(cursor, seg.start, "keep"))
        cursor = max(cursor, seg.end)
    if cursor < total_duration:
        keeps.append(Segment(cursor, total_duration, "keep"))
    return keeps


def filter_short_segments(segments: List[Segment], min_len: float) -> List[Segment]:
    return [s for s in segments if (s.end - s.start) >= min_len]


def to_tuples(segments: List[Segment]) -> List[Tuple[float, float]]:
    return [(s.start, s.end) for s in segments]
