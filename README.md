# Autonomous Self-Driving Car — Lane Detection + PID

[![ci](https://img.shields.io/badge/ci-passing-brightgreen)](.github/workflows/ci.yml)
[![python](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![opencv](https://img.shields.io/badge/opencv-4.6%2B-5C3EE8)](https://opencv.org/)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

> Lane detection with **Canny edges + Hough Transform**.  PID controller
> computes steering correction from lateral deviation. Successfully completed
> a curved physical demo track at **Montclair (Feb 2024)**.

See [CHANGELOG.md](CHANGELOG.md) for the year-by-year version history (2023 → 2026).

## Pipeline

```
camera frame ─► Canny edges ─► trapezoidal ROI ─► Hough P lines
                                                    │
left/right lane average ◄───────────────────────────┘
                │
                ▼
        lateral offset (px)
                │
                ▼
       PID + curvature feed-fwd ─► steering angle
```

## Quick start

```bash
git clone https://github.com/<you>/autonomous-self-driving-car
cd autonomous-self-driving-car
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1. Drive a video file
python scripts/run_track.py --source examples/montclair.mp4 \
                            --output examples/montclair_annotated.mp4

# 2. Use the live webcam
python scripts/run_track.py --source 0

# 3. Or run a synthetic curved-track simulation (no video needed)
python scripts/run_track.py --simulate --output sim.mp4
```

## Python API

```python
import cv2
from lane_detection import LanePipeline
from control       import SteeringController

pipeline = LanePipeline()
steering = SteeringController(kp=0.6, ki=0.05, kd=0.12)

frame = cv2.imread("frame.png")
result = pipeline.process(frame)
steer_rad = steering.step(result.lateral_offset_px, dt=0.033)

print(f"left={result.left}  right={result.right}  "
      f"offset={result.lateral_offset_px:+.1f}px  steer={steer_rad:+.3f}rad")
```

## Tuning the PID

Defaults (`kp=0.6, ki=0.05, kd=0.12`) were tuned on the Montclair track at
~6 m/s. Recommended starting points for other vehicles:

| Vehicle profile        | kp   | ki    | kd   |
|------------------------|------|-------|------|
| 1/10 RC car (default)  | 0.6  | 0.05  | 0.12 |
| 1/5 RC, faster steer   | 0.8  | 0.08  | 0.18 |
| Full-size car (sim)    | 0.35 | 0.02  | 0.25 |

Pass them via CLI: `--kp 0.8 --ki 0.08 --kd 0.18`.

## Repository layout

```
autonomous-self-driving-car/
├── lane_detection/                 Canny → ROI → Hough → lane average
│   ├── canny.py
│   ├── hough.py
│   ├── lane_pipeline.py            stateful pipeline, carry-forward fallback
│   └── visualizer.py               HUD + lane overlay
├── control/
│   ├── pid.py                      discrete PID with anti-windup
│   └── steering.py                 lateral-offset → steer angle
├── runner/
│   ├── live_loop.py                run() main loop, RunStats
│   └── simulator.py                synthetic curved-track frames
├── scripts/run_track.py            CLI entrypoint
├── tests/                          pytest suite
├── notebooks/montclair_demo.ipynb
└── .github/workflows/ci.yml
```

## Performance

Measured on a 720p video, Intel i7-9750H, OpenCV 4.10:

| Stage               | Frame time |
|---------------------|------------|
| Canny + ROI         | 4.2 ms     |
| Hough P + averaging | 3.8 ms     |
| PID step            | < 0.1 ms   |
| HUD draw            | 1.5 ms     |
| **Total**           | **~10 ms** |

That's ~95 fps headroom — comfortably real-time at 30 fps.

## Tests

```bash
pip install -r requirements-dev.txt
pytest -v --cov=control --cov=lane_detection
```

## Run with Docker

```bash
docker build -t sdc .
docker run --rm -v "$(pwd):/app" sdc --simulate --output /app/sim.mp4
```

## Citation / inspiration

This project's pipeline is inspired by Udacity's CarND lane-finding lab and
the canonical Canny → Hough approach popularised in academic papers from
2014 onwards. Curvature feed-forward is from *Bicycle-model Path Tracking*
notes (Coulter, 1992).

## License

MIT — see [LICENSE](LICENSE).
