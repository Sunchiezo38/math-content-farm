# Reuleaux Silent Full Short v0.1

The selected Reuleaux hook is now a complete 11.4-second silent-first production short. It uses one continuous exact Reuleaux object: paradoxical rotation, fixed-width evidence, equilateral construction, three equal-radius arcs, the one-radius support explanation, and a return to motion.

Final delivery: H.264, 1080×1920, 60 fps, no audio stream. Frame zero is meaningful. The final transition is text-free and ends at 4π, equivalent to the starting boundary under 120° symmetry.

Rendered QA finds fixed rail centers at x=128 and x=951 px (823 px spacing) with 0 px measured drift across all mandated samples. The hero’s saturated blue bbox is 806–814 px wide across those samples. Exact-model width error over 720 orientations is 8.882e-16 model units.

Three preview passes were completed: production story, construction/timing repair, and portrait composition/pacing. The final render adds only the safe-area typography repair identified in pass 3.

Known limitations: the final encoded frame precedes the mathematical endpoint by one frame, producing a small visible sub-degree difference in the loop comparison; mean absolute geometry-region pixel difference is 3.82/255. The construction phase intentionally retains fixed support dots while temporary yellow construction vertices may also be visible.

## Commands

```text
python -m app.main create --content reuleaux --no-voice --preview
python -m app.main create --content reuleaux --no-voice --job-id reuleaux_silent_final_001
pytest -q
```

