# Loop design

The animation begins at angle 0 and targets angle 4π. Since a Reuleaux triangle has 120° rotational symmetry, their modulo-120° difference is zero. Exact-model support translations agree within floating-point noise (`<1e-15`). Text finishes fading 0.25 seconds before the endpoint. The encoded last frame is one sampling step before the ideal terminal state, documented in `qa/loop_metrics.json` and the side-by-side image.

