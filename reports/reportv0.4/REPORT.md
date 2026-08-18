# STATUS

PARTIAL

# RESULT

The 72° portrait-cinematic rebuild is complete, mathematically exact, visually continuous, silent, and fully QA'd. Height and UI-safety requirements pass. The required 800 px colored width cannot be met simultaneously with the required 68°–75° angle, 1150 px height, uncropped canonical triangle, and 9:16 frame.

# ACTUAL PIXEL METRICS

| Beat | Time | BBox px | Width | Height |
|---|---:|---:|---:|---:|
| Opening | 0.05 | 508×1488 | FAIL | PASS |
| Hole | 1.80 | 529×1548 | FAIL | PASS |
| Same pieces | 2.50 | 506×1442 | FAIL | PASS |
| Replay | 11.10 | 506×1473 | FAIL | PASS |
| Final | 12.60 | 943×1582 | PASS* | PASS |

`*` Final width includes yellow headline pixels matched by the known yellow piece-color detector; the puzzle itself remains approximately 508 px wide.

# THRESHOLD CONFLICT

The task's fit formula uses the bounding 13×5 rectangle, but the colored canonical puzzle is triangular and does not occupy two rectangle corners. At 72°, the rectangle is 8.773×13.909 world units while the actual colored polygon is only 4.755×13.909. Fitting the rectangle safely predicts roughly 515 px colored width, matching the measured 508 px. Candidate evidence for every 65°–78° angle is in `qa/orientation_metrics.json`.

Achieving 800 px width would require at least one scope decision: allow an angle near 50°, permit cropping, use nonuniform scaling that breaks distance preservation, or relax the width threshold. None was authorized.

# IMPLEMENTED

- Shared 72° scale→rotation→anchor presentation transform for all geometry.
- Portrait puzzle, rotated exact grid, safe real hole, contextual slopes/boundaries.
- Compact circular magnifier instead of a classroom inset.
- Exact sliver morph into the rotated 1×1 hole.
- Three portrait preview passes and one 1080×1920 final.

# VERIFIED

- tests: 28 passed
- final: 13.283 s, H.264, 1080×1920, 60 FPS
- audio: none
- hole center at reveal: x=844 px; 236 px from right edge, outside 130 px exclusion zone
- exact geometry, zero overlap, unit hole, and unit sliver remain unchanged
- main merged: NO

# REVIEW

Open `media/poster_frame.jpg`, `media/contact_sheet.jpg`, the portrait motion strips, `qa/screen_space_metrics.json`, and `qa/orientation_metrics.json`, then watch `media/final.mp4`.

# STOP CONDITION

Task stopped after reportv0.4 generation. Awaiting external decision on the incompatible angle/width constraints.
