# Geometry Hook Lab v0.1

Three independent silent portrait hooks were prototyped for external comparison. No winner is selected here.

| Hook | Duration | Frame-zero primary bbox (x1,y1,x2,y2) | Math QA | Clipping | Known visual defect |
|---|---:|---|---|---|---|
| A — Circle slices | 3.867 s | 170,264,910,1006 (740×742) | PASS | None observed | The N=16 result intentionally retains visibly wavy long edges. |
| B — Pythagorean | 3.667 s | 112,446,968,1302 (856×856) | PASS | None observed | The four-piece transition is visually dense at mid-motion. |
| C — Reuleaux | 4.200 s | 120,498,960,1304 (840×806) | PASS | None observed | The support-correction wobble is deliberately subtle. |

All masters are H.264, 1080×1920, 60 fps, and contain no audio stream. Frame zero is meaningful in all three. Sampling and visual inspection found no dead interval longer than 0.45 s. Each hook had two preview passes before its final render; B received a final timing-only correction to meet the minimum duration.

The primary bbox is measured from saturated geometry pixels on the rendered frame. The per-hook JSON files provide the method and sampled min/max dimensions. Review sheets and motion strips are derived from the final encoded masters.

## Commands

```text
python -m experiments.geometry_hook_lab.render --all
python -m experiments.geometry_hook_lab.render --hook circle_slices
python -m experiments.geometry_hook_lab.render --hook pythagorean
python -m experiments.geometry_hook_lab.render --hook reuleaux
pytest -q
```

