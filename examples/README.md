# Examples

Drop a road-facing video here (e.g. `montclair.mp4`) and run:

```bash
python scripts/run_track.py --source examples/montclair.mp4 --output examples/montclair_annotated.mp4
```

The repo intentionally ships without sample videos to keep the clone small.
For a quick preview without recording anything, use `--simulate`:

```bash
python scripts/run_track.py --simulate --output examples/sim.mp4
```
