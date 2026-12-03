# Geospatial Land-Use Change Simulation (TGLCC)

Research code for downscaling global land-use change scenarios to Taiwan and exploring future spatial land-cover transitions.

## Overview

TGLCC (Taiwan / Global Land-Cover Change) combines Land-Use Harmonization 2 (LUH2) scenario data with higher-resolution classified land-cover maps. The research notebooks explore the relationship between coarse-scale transition information and local spatial allocation.

## Technical highlights

- NetCDF and multidimensional array processing with Xarray and NumPy.
- Spatial mapping between approximately 25 km scenario grids and 500 m classified grids.
- Land-use state and transition data processing across SSP scenarios.
- Neighborhood-based land-use suitability calculations using a 3 × 3 window.
- Seven-class land-cover representation and experimental future land-use allocation.
- Research visualization with Matplotlib.

## Workflow

```mermaid
flowchart TD
 A[LUH2 scenario states and transitions] --> C[Coarse-to-fine spatial mapping]
 B[High-resolution land-cover maps] --> C
 B --> D[Neighborhood suitability]
 C --> E[Experimental land-use allocation]
 D --> E
 E --> F[Future land-cover analysis]
```

## Repository structure

| Path | Purpose |
| --- | --- |
| [WP1/](WP1/) | Historical land-cover and LUH2 scenario inputs |
| [WP2/](WP2/) | Experimental notebooks for future land-use and potential change maps |
| [functions/PLC.py](functions/PLC.py) | Neighborhood-based potential land-use change calculation |
| [functions/LU_info.py](functions/LU_info.py) | Land-use information helper |

## Reproduction and limitations

The notebooks use Python, NumPy, Xarray, Matplotlib and PyShp. Some required inputs are referenced through historical absolute paths and are not included. Inspect notebook inputs and obtain authorized datasets before attempting reproduction.

This is a historical research prototype, not an operational forecasting service. The neighborhood implementation requires explicit boundary tests because negative NumPy indices can wrap to the opposite edge. Fixed dimensions, missing-value handling and spatial alignment also require validation. No current accuracy or performance benchmark is claimed.

## Data and attribution

LUH2 information: [Land-Use Harmonization](https://luh.umd.edu/). Check the provenance, terms and institutional permissions of each included or external dataset before reuse. No new license is granted by this README.

## Author

Wade Huang — spatial modeling, scientific computing and data engineering. [Professional portfolio](https://milespapa.com/).
