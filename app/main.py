import argparse
from .config import AppConfig
from .pipeline import process_video


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Comfy Cut App")
    parser.add_argument("--input", required=True, help="Input video path")
    parser.add_argument("--output", required=True, help="Output video path")
    parser.add_argument("--slop-json", default="", help="JSON file of slop segments")
    parser.add_argument("--silence-db", default="-30dB", help="Silence threshold")
    parser.add_argument("--silence-min", type=float, default=0.35, help="Minimum silence length")
    parser.add_argument("--pad", type=float, default=0.05, help="Pad around cut segments")
    parser.add_argument("--min-keep", type=float, default=0.5, help="Minimum keep segment length")
    parser.add_argument("--transition", default="fade", help="Transition type")
    parser.add_argument("--transition-duration", type=float, default=0.25, help="Transition duration")
    parser.add_argument("--lipsync", choices=["none", "comfy", "external"], default="none", help="Lip sync mode")
    parser.add_argument("--lipsync-workflow", default="workflows/lipsync.json", help="ComfyUI lipsync workflow")
    parser.add_argument("--auto-slop", action="store_true", help="Use Whisper to detect filler segments")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    config = AppConfig()
    process_video(
        input_video=args.input,
        output_video=args.output,
        config=config,
        slop_json=args.slop_json,
        silence_db=args.silence_db,
        silence_min=args.silence_min,
        pad=args.pad,
        min_keep=args.min_keep,
        transition=args.transition,
        transition_duration=args.transition_duration,
        lipsync_mode=args.lipsync,
        lipsync_workflow=args.lipsync_workflow,
        auto_slop=args.auto_slop,
    )


if __name__ == "__main__":
    main()
