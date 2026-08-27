# Rendered visual QA

The QA layer samples decoded video frames, not scene-source assumptions. Outputs include
`visual_motion_metrics.json`, `frame_occupancy_metrics.json`, and `layout_metrics.json`.
Checks cover black frames, first-second motion, flagged near-static intervals, timeline
distinctness, hero occupancy, semantic safe-area containment, zero-size bounds, and
title/equation separation. Real timeline contact sheets and cadence motion strips are
created from the same production video used by QA.
