"""Assign fine-grid centers to nonoverlapping rectilinear coarse cells."""
from collections.abc import Sequence

import numpy as np
from numpy.typing import ArrayLike, NDArray

from .suitability import _codes, _raster


def _edges(values: ArrayLike) -> NDArray:
    """Validate strictly increasing finite grid boundaries."""
    edges = np.asarray(values, dtype=float)
    if edges.ndim != 1 or edges.size < 2 or not np.isfinite(edges).all() or np.any(np.diff(edges) <= 0):
        raise ValueError("Grid edges must be finite and strictly increasing.")
    return edges


def coarse_membership(
    latitude: ArrayLike, longitude: ArrayLike,
    latitude_edges: ArrayLike, longitude_edges: ArrayLike,
) -> NDArray[np.int64]:
    """Map fine centers to flattened coarse IDs, with -1 outside the domain.

    Intervals are (lower, upper], matching the historical notebook's
    boundary convention. Coordinates must already use the same CRS.
    No spherical area weighting or longitude wrapping is performed.
    """
    lat, lon = _raster(latitude), _raster(longitude)
    if lat.shape != lon.shape:
        raise ValueError("Fine coordinates must have matching shapes.")
    ye, xe = _edges(latitude_edges), _edges(longitude_edges)
    row = np.searchsorted(ye, lat, side="left") - 1
    col = np.searchsorted(xe, lon, side="left") - 1
    valid = (np.isfinite(lat) & np.isfinite(lon) &
             (row >= 0) & (row < ye.size-1) & (col >= 0) & (col < xe.size-1))
    return np.where(valid, row*(xe.size-1)+col, -1).astype(np.int64)


def coarse_class_counts(values: ArrayLike, membership: ArrayLike,
                        coarse_shape: tuple[int, int], codes: Sequence[int]) -> NDArray:
    """Count fine cells per class and coarse cell without repeated spatial scans."""
    raster = _raster(values)
    groups = np.asarray(membership)
    codes = _codes(codes)
    if len(coarse_shape) != 2 or any(not isinstance(n, (int, np.integer)) or n <= 0 for n in coarse_shape):
        raise ValueError("Coarse shape must contain two positive integers.")
    total = coarse_shape[0]*coarse_shape[1]
    if groups.shape != raster.shape or groups.dtype.kind not in "iu":
        raise ValueError("Membership must be an integer raster of matching shape.")
    if np.any((groups < -1) | (groups >= total)):
        raise ValueError("Membership ID outside the coarse grid.")
    counts = []
    for code in codes:
        valid = (groups >= 0) & (raster == code)
        counts.append(np.bincount(groups[valid].astype(np.int64), minlength=total).reshape(coarse_shape))
    return np.stack(counts)
