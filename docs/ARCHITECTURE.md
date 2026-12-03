# Architecture

The original WP1 data, WP2 notebooks and functions remain unchanged. The modern package separates categorical raster processing, neighborhood prevalence, coordinate membership and experimental allocation.

The original neighborhood code uses negative indices that wrap across the raster edge. Convolution with constant-zero padding prevents this unintended behavior. Fixed and valid-neighbor denominators are explicit. Historical snapshot weights are caller supplied; the modern API normalizes by the actual available weight sum rather than reproducing inconsistent hard-coded divisors.

Coarse membership uses binary search on explicit rectilinear edges rather than scanning all fine points for each coarse cell. Class counts use grouped integer accumulation. Coordinates must already be aligned in the same CRS. Equal cell counts are not physical area measurements.

The allocator ranks eligible original-source cells against destination scores and enforces one change per cell. It accepts explicit integer quotas and reports unmet demand. This is a new deterministic greedy baseline, not a faithful reproduction of the historical multi-year LUH2 simulation. Converting gross area transitions into local cell quotas requires a separate, scientifically validated area and transition policy.
