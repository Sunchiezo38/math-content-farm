# Construction geometry

Each boundary arc is derived from one exact `ARC_SPECS` entry: center vertex, two endpoint vertices, radius `SIDE`, and signed minor 60° sweep. The construction beat pulses each center and draws its corresponding arc in 0.25 seconds.

The proof does not infer the active center from a rendered sample index. It analytically chooses the support vertex, identifies the canonical arc centered there, and constructs its diametrically opposite rail-normal contact at distance `SIDE`.

