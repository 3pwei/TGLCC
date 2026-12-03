# Benchmark protocol

Run python benchmarks/compare.py. The synthetic reference explicitly clips a 3x3 window at each edge; the vectorized implementation uses convolution with constant padding. Numerical agreement is checked before times are printed. This comparison measures only neighborhood computation and uses a corrected reference, not the exact buggy historical loop or the complete research simulation.

Record hardware, dependency versions and repeated timings before publishing performance conclusions. No measured speedup is claimed here.
