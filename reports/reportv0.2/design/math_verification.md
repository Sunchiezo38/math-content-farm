# Exact arrangement verification

The immutable pieces are polygons with exact integer coordinates. Their shoelace areas are `12 + 5 + 8 + 7 = 32`.

Arrangement A transforms:

- red `(0,0)`; yellow `(8,0)`; green `(8,1)`; blue `(8,3)`
- union equals boundary `[(0,0),(13,0),(13,5),(8,3)]`
- union area 32, gap empty, overlap 0

Arrangement B transforms:

- red `(5,2)`; yellow `(5,0)`; green `(8,0)`; blue `(0,0)`
- outer boundary `[(0,0),(13,0),(13,5),(5,2)]`, area 33
- union area 32, overlap 0
- exact geometric difference is `POLYGON ((10 0, 10 1, 11 1, 11 0, 10 0))`

The red triangle edge rises 3 over run 8; the blue rises 2 over run 5. Thus `3/8 ≠ 2/5`. Reversing their order reverses the bend sign. The computed polygon between the two exact pseudo-hypotenuse polylines is `POLYGON ((5 2, 13 5, 8 3, 0 0, 5 2))`, with shoelace area exactly 1.

The scene imports these arrangements and transforms their polygons directly. It contains no independent target-position list.
