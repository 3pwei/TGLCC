"""Deterministic experimental allocation of explicit integer transition quotas."""
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike, NDArray

from .suitability import _codes, _raster

Transition = tuple[int, int]


@dataclass(frozen=True)
class AllocationResult:
    """Allocated raster and transparent fulfilled/unfulfilled transition counts."""
    raster: NDArray
    fulfilled: dict[Transition, int]
    unfulfilled: dict[Transition, int]


def allocate_transitions(
    values: ArrayLike, suitability: ArrayLike, codes: Sequence[int],
    quotas: Mapping[Transition, int], *, mask: ArrayLike | None = None,
) -> AllocationResult:
    """Apply a single deterministic greedy scenario step.

    Candidate cells are ranked by destination suitability, descending;
    ties use source code, destination code and row-major cell index.
    Each cell changes at most once, based on its original source class.
    Quotas are integer cell counts, not LUH2 area fractions. Missing
    scores and masked cells are ineligible. Unmet quotas are reported.
    The greedy solution is not guaranteed globally optimal.
    """
    original = _raster(values)
    codes = _codes(codes)
    scores = np.asarray(suitability, dtype=float)
    if scores.shape != (len(codes), *original.shape):
        raise ValueError("Suitability must have one layer per class.")
    domain = np.ones(original.shape, dtype=bool) if mask is None else np.asarray(mask)
    if domain.shape != original.shape or domain.dtype != np.bool_:
        raise ValueError("Mask must be boolean and match the raster.")
    for (source, target), count in quotas.items():
        if source not in codes or target not in codes or source == target:
            raise ValueError("Transitions must connect distinct known classes.")
        if not isinstance(count, (int, np.integer)) or isinstance(count, (bool, np.bool_)) or count < 0:
            raise ValueError("Quotas must be nonnegative integers.")
    fulfilled = {key: 0 for key in quotas}
    candidates = []
    for (source, target), count in quotas.items():
        if not count:
            continue
        layer = scores[codes.index(target)]
        eligible = domain & (original == source) & np.isfinite(layer)
        for index in np.flatnonzero(eligible):
            candidates.append((-float(layer.flat[index]), source, target, int(index)))
    candidates.sort()
    output = original.copy()
    used = np.zeros(original.size, dtype=bool)
    for _, source, target, index in candidates:
        key = (source, target)
        if not used[index] and fulfilled[key] < quotas[key]:
            output.flat[index] = target
            used[index] = True
            fulfilled[key] += 1
    return AllocationResult(output, fulfilled, {key: int(quotas[key]-value)
                                                 for key, value in fulfilled.items()})
