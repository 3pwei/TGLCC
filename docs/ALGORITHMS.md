# Algorithms and numerical assumptions

- Class codes: historical seven-class scheme 1 forest, 2 grass, 4 agriculture, 8 built-up, 13 water, 26 bare soil, 52 irrigated agriculture. The historical four-class grouping combines 2/4/52 and 8/26; it is not universal.
- Neighborhood prevalence: count class matches in a centered 3x3 window. Divide by nine (fixed) or recognized valid cells (valid). Zero padding prevents opposite-edge leakage. These are local prevalence scores, not calibrated probabilities.
- Temporal aggregation: weighted mean over finite scores, with per-cell weight normalization.
- Spatial assignment: each fine coordinate belongs to one coarse rectangle using intervals (lower, upper]; unmatched points use -1. Grouped counts conserve the number of recognized assigned cells.
- Allocation: rank candidates by descending destination score, then source, destination and row-major index. Apply at most one transition per original cell and stop at each quota. Report shortfalls. Greedy allocation can be suboptimal and does not enforce area conservation across unequal-size cells.

The package does not infer projection, area conversion, missing transition values, climate scenarios or temporal weights. Scientific assumptions require independent review.
