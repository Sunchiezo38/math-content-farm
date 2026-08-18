# Missing-square math verification

Coordinates are local to each immutable piece:

- red triangle: `(0,0), (8,0), (8,3)`; area `12`
- blue triangle: `(0,0), (5,0), (5,2)`; area `5`
- yellow piece: `(0,0), (5,0), (5,1), (3,1), (3,2), (0,2)`; area `8`
- green piece: `(0,0), (2,0), (2,1), (5,1), (5,2), (0,2)`; area `7`

Areas are calculated by the exact shoelace formula using `Fraction`. Total immutable piece area is `32 unit²` in either arrangement. The apparent `13 × 5` outline suggests `32.5 unit²`, but it is not a triangle.

The two triangular edges have slopes `2/5 = 0.4` and `3/8 = 0.375`, so they cannot form one straight hypotenuse. Reversing their order changes a shallow concave kink to a shallow convex kink. The accumulated region between these pseudo-hypotenuses has area `1 unit²`, represented by the hole and by the sliver-to-unit-square payoff.

Automated assertions cover exact piece areas, total area invariance, unit hole, slope inequality, shape reuse, and storyboard serialization.
