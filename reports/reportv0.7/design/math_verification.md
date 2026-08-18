# Mathematical verification

The canonical Reuleaux triangle remains three exact 60° circular arcs of radius `SIDE=2`, centered at equilateral-triangle vertices. Constant width sampled at 720 orientations has maximum absolute error `8.881784197001252e-16`.

`active_support_pair(theta)` classifies the vertex on one horizontal support extreme. Its opposite point is constructed by adding or subtracting exactly `SIDE` along the rail normal. The corresponding highlighted arc is the canonical arc centered at that vertex. Across 24 proof samples, radius-length, support-span, arc-center, and rail-contact errors are all zero. Degenerate switch orientations use deterministic lowest-index tie breaking without claiming uniqueness.

