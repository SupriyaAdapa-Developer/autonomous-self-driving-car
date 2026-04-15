# Changelog

## [2.1.0] — 2026-04-15
### Changed
- README rewritten with the Montclair demo notes, perf table, deploy guide.
- Replaced legacy `cv2.cv` constant lookups with the modern attribute access
  required by OpenCV 4.10+.

## [2.0.0] — 2025-12-05
### Added
- Type hints throughout, dataclasses for `Lane`, `FrameResult`, `RunStats`.
- pytest suite with unit tests for PID, Canny, and SteeringController.
- GitHub Actions CI matrix (Python 3.9 / 3.10 / 3.11).
- `runner/simulator.py` for testing without a real video.

### Changed
- **Breaking**: `LanePipeline.process()` now returns a `FrameResult`
  dataclass instead of a 4-tuple. Migration: `result.left, result.right`.

## [1.2.0] — 2025-03-18
### Added
- CLAHE preprocessing (`CannyConfig.use_clahe`) for night-driving footage.
  ~25% more detected lanes on dim Montclair runs.

## [1.1.0] — 2024-09-30
### Added
- Curvature feed-forward in `SteeringController` — anticipates the bend
  instead of relying purely on lateral-deviation feedback.
- Conditional anti-windup in PID (`integral` only accumulates if the
  resulting output stays inside `output_limits`).

### Fixed
- Carry-forward of last-good lane no longer triggers when both sides
  are missing simultaneously (used to lock the steering at a stale value).

## [1.0.0] — 2024-02-14
### Added
- **Montclair demo track completed (curved physical track).**
- End-to-end pipeline: video frame → Canny + ROI → Hough → average lanes
  → lateral offset → PID → steering angle.
- CLI `scripts/run_track.py`.
- Dockerfile.

## [0.3.0] — 2023-11-22
### Added
- PID controller with output clamp.

## [0.2.0] — 2023-10-08
### Added
- Hough-line averaging into single left/right lanes.

## [0.1.0] — 2023-09-15
### Added
- Initial commit: Canny edge detection over a trapezoidal ROI.
