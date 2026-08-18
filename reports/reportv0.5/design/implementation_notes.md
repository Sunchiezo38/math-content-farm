# Implementation notes

The experiment is isolated under `experiments/geometry_hook_lab`. Shared code is limited to portrait camera/style helpers. Preview pass 001 established geometry and layout; preview pass 002 repaired composition and polished motion. Final 001 rendered all hooks; Pythagorean final 002 changes only the terminal hold from 0.75 to 0.90 seconds to satisfy the duration floor.

Screen-space QA samples encoded frames, detects the saturated geometry against the neutral background, and reports frame-zero plus sampled extent statistics. Contact sheets contain 12 uniformly spaced timestamped frames. Motion strips sample every 0.3 seconds.
