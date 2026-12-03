# Geospatial Land-Use Change Simulation (TGLCC)

Research-oriented geospatial computing utilities derived from historical Taiwan / Global Land-Cover Change analysis using LUH2 scenarios and classified land-cover maps.

## Technical highlights

- Seven-to-four-class land-cover reclassification.
- Vectorized 3x3 neighborhood prevalence with explicit boundary and missing-data policies.
- Weighted aggregation of historical suitability layers.
- Coarse-to-fine spatial membership and grouped class counts.
- Deterministic experimental transition allocation with explicit quotas and shortfall reporting.
- Synthetic visualization, numerical tests and a reproducible performance harness.

```mermaid
flowchart TD
 A[Classified land-cover snapshots] --> B[Reclassification and neighborhood scores]
 B --> C[Weighted suitability]
 D[Fine and coarse coordinates] --> E[Spatial membership and class counts]
 C --> F[Experimental quota allocation]
 G[Explicit transition quotas] --> F
 F --> H[Scenario raster and unmet demand]
 E --> I[Spatial summary]
```

## Quick start

Python 3.10 or later:

```bash
python -m pip install -e ".[test]"
python -m pytest
python examples/demo.py
python benchmarks/compare.py
```

The demonstration writes demo_output/scenario.png and allocation.json using synthetic data, not a Taiwan forecast.

```python
from tglcc_modern import neighborhood_suitability, allocate_transitions

raster = [[1, 1, 2], [1, 8, 2]]
scores = neighborhood_suitability(raster, [1, 2, 8])
result = allocate_transitions(raster, scores, [1, 2, 8], {(1, 8): 1})
print(result.raster, result.unfulfilled)
```

## Repository layout

| Path | Purpose |
| --- | --- |
| [src/tglcc_modern/](src/tglcc_modern/) | Modern raster, spatial and allocation modules |
| [tests/](tests/) | Synthetic numerical and boundary validation |
| [examples/demo.py](examples/demo.py) | Synthetic scenario visualization |
| [benchmarks/compare.py](benchmarks/compare.py) | Reference-loop comparison |
| [WP1/](WP1/) | Historical research data |
| [WP2/](WP2/) | Original research notebooks |
| [functions/](functions/) | Original land-use functions |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Design and behavior changes |
| [docs/ALGORITHMS.md](docs/ALGORITHMS.md) | Numerical definitions |
| [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md) | Data permissions and reproducibility |
| [docs/BENCHMARKS.md](docs/BENCHMARKS.md) | Benchmark methodology |

## Historical and modern implementations

The original research files are retained unchanged. The 2026 package modernizes selected reusable algorithms and introduces an experimental single-step allocator; it does not reproduce the complete multi-year LUH2 scenario workflow. The historical boundary wrap, fixed dimensions and inconsistent weight denominators are not reproduced. Coordinate alignment, physical area conversion, scientific calibration and real-data validation remain outside the synthetic demonstration.

GitHub Actions is configured to run tests, demo and benchmark. No measured speedup or forecast accuracy is claimed without verification.

## Author

Wade Huang — spatial modeling, scientific computing and data engineering. [Professional portfolio](https://milespapa.com/).
