# Geometry debug record

- Coordinate system: integer lattice, x span 0–13, y span 0–5.
- Screen map: `screen = OFFSET + 0.48 × (x,y)`.
- Main puzzle width: `13 × 0.48 = 6.24`, or 87.8% of the 7.11-unit vertical frame width.
- Hole bounds are read from `ARRANGEMENT_B.expected_hole`; only its outline is animated. No filled decorative hole is placed over a piece.
- Kink edges are `(0,0)→(5,2)` and `(5,2)→(13,5)` from arrangement B.
- Boundary overlay uses A polyline `(0,0)→(8,3)→(13,5)` and B polyline `(0,0)→(5,2)→(13,5)`.
- Sliver is computed as `B outer boundary − A outer boundary`, not hand-authored.
- A deliberate one-unit translation mutation is covered by a failing-geometry regression test.
