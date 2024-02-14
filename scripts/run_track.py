"""CLI: drive a video file (or webcam) through the lane + PID pipeline.

Usage:
    python scripts/run_track.py --source montclair.mp4 --output annotated.mp4
    python scripts/run_track.py --source 0   # webcam index 0
    python scripts/run_track.py --simulate
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from control import SteeringController
from lane_detection import LanePipeline
from runner import run, simulated_track


def main() -> int:
    p = argparse.ArgumentParser(description="Self-driving-car lane + PID pipeline")
    p.add_argument("--source", help="video file path OR webcam index (0,1,...)")
    p.add_argument("--output", help="optional .mp4 output for annotated frames")
    p.add_argument("--simulate", action="store_true",
                   help="run on synthetic frames (no source needed)")
    p.add_argument("--frames", type=int, default=240, help="num synthetic frames")
    p.add_argument("--fps", type=float, default=30.0)
    p.add_argument("--kp", type=float, default=0.6)
    p.add_argument("--ki", type=float, default=0.05)
    p.add_argument("--kd", type=float, default=0.12)
    p.add_argument("--clahe", action="store_true",
                   help="enable CLAHE preprocessing for night driving")
    args = p.parse_args()
    logging.basicConfig(level=logging.INFO)

    pipeline = LanePipeline()
    pipeline.canny.use_clahe = args.clahe
    steering = SteeringController(kp=args.kp, ki=args.ki, kd=args.kd)

    if args.simulate:
        # write simulated frames to a temp video then drive through it
        import cv2
        tmp = "_sim_track.mp4"
        first = next(simulated_track(args.frames))
        h, w = first.shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(tmp, fourcc, args.fps, (w, h))
        writer.write(first)
        for f in simulated_track(args.frames):
            writer.write(f)
        writer.release()
        stats = run(tmp, output_path=args.output, pipeline=pipeline,
                    steering=steering, target_fps=args.fps)
    else:
        if args.source is None:
            print("error: --source required (or use --simulate)", file=sys.stderr)
            return 1
        try:
            src = int(args.source)
        except ValueError:
            src = args.source
        stats = run(src, output_path=args.output, pipeline=pipeline,
                    steering=steering, target_fps=args.fps)

    pct = (stats.completed / stats.frames * 100.0) if stats.frames else 0.0
    print(f"frames={stats.frames}  completed={stats.completed} ({pct:.1f}%) "
          f"avg|offset|={stats.avg_offset_px:.1f}px")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
