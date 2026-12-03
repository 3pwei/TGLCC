"""Categorical raster processing and neighborhood-based suitability."""
from collections.abc import Mapping, Sequence

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.ndimage import convolve

SEVEN_CLASSES = (1, 2, 4, 8, 13, 26, 52)
FOUR_CLASS_MAPPING = {1: 1, 2: 2, 4: 2, 8: 8, 13: 13, 26: 8, 52: 2}


def _raster(values: ArrayLike) -> NDArray[np.float64]:
    """Convert a nonempty two-dimensional numeric raster."""
    array = np.asarray(values, dtype=float)
    if array.ndim != 2 or not array.size:
        raise ValueError("Expected a nonempty two-dimensional raster.")
    return array


def _codes(codes: Sequence[int]) -> tuple[int, ...]:
    """Require unique, nonempty integer class codes."""
    result = tuple(codes)
    if not result or len(set(result)) != len(result) or not all(
        isinstance(c, (int, np.integer)) and not isinstance(c, (bool, np.bool_))
        for c in result
    ):
        raise ValueError("Expected unique integer class codes.")
    return result


def class_counts(values: ArrayLike, codes: Sequence[int] = SEVEN_CLASSES) -> dict[int, int]:
    """Count specified classes, including zero counts for absent classes."""
    raster = _raster(values)
    return {code: int(np.count_nonzero(raster == code)) for code in _codes(codes)}


def reclassify(values: ArrayLike, mapping: Mapping[int, int] | None = None) -> NDArray:
    """Map historical seven classes to four; unknown cells become NaN.

    The historical grouping combines grass and agriculture, and groups
    bare soil with built-up land. This is a study-specific convention.
    """
    raster = _raster(values)
    result = np.full(raster.shape, np.nan)
    for source, target in (FOUR_CLASS_MAPPING if mapping is None else mapping).items():
        result[raster == source] = target
    return result


def neighborhood_suitability(
    values: ArrayLike, codes: Sequence[int] = SEVEN_CLASSES,
    *, normalization: str = "fixed", mask: ArrayLike | None = None,
) -> NDArray:
    """Return class prevalence percentages with shape (classes, rows, cols).

    A 3x3 window includes the center. The fixed denominator is nine,
    matching the intended historical calculation. The valid denominator
    counts only recognized, unmasked cells. Out-of-raster neighbors
    contribute zero, never wrap across edges. Masked output cells are NaN.
    These prevalence scores are not calibrated transition probabilities.
    """
    raster = _raster(values)
    codes = _codes(codes)
    if normalization not in ("fixed", "valid"):
        raise ValueError("Normalization must be fixed or valid.")
    domain = np.ones(raster.shape, dtype=bool)
    if mask is not None:
        domain = np.asarray(mask)
        if domain.dtype != np.bool_ or domain.shape != raster.shape:
            raise ValueError("Mask must be boolean and match the raster.")
    kernel = np.ones((3, 3), dtype=np.int16)
    recognized = domain & np.isin(raster, codes)
    denominator = (9 if normalization == "fixed" else
                   convolve(recognized.astype(np.int16), kernel, mode="constant", cval=0))
    result = []
    for code in codes:
        counts = convolve((domain & (raster == code)).astype(np.int16),
                          kernel, mode="constant", cval=0)
        score = np.divide(counts * 100.0, denominator,
                          out=np.full(raster.shape, np.nan), where=np.asarray(denominator) > 0)
        result.append(np.where(domain, score, np.nan))
    return np.stack(result)


def weighted_suitability(scores: ArrayLike, weights: ArrayLike) -> NDArray:
    """Combine historical score cubes using explicit nonnegative time weights.

    The first axis represents snapshots. Missing scores are excluded
    locally from the denominator; all-missing cells remain NaN.
    """
    data = np.asarray(scores, dtype=float)
    w = np.asarray(weights, dtype=float)
    if data.ndim != 4 or w.shape != (data.shape[0],) or not w.size:
        raise ValueError("Expected (snapshots, classes, rows, cols) and matching weights.")
    if not np.isfinite(w).all() or np.any(w < 0) or not np.any(w > 0):
        raise ValueError("Weights must be finite, nonnegative and not all zero.")
    w = w.reshape((-1, 1, 1, 1))
    valid = np.isfinite(data)
    denominator = np.where(valid, w, 0).sum(axis=0)
    numerator = (np.where(valid, data, 0) * w).sum(axis=0)
    return np.divide(numerator, denominator, out=np.full(denominator.shape, np.nan),
                     where=denominator > 0)
