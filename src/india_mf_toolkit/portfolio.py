"""Fund overlap and portfolio look-through.

Holdings are dicts of {security_name_or_ISIN: weight}, where weights are
percentages of the fund (0-100) or fractions (0-1) — be consistent within a call.
"""
from __future__ import annotations

from itertools import combinations
from typing import Dict, Mapping, Tuple

Holdings = Mapping[str, float]


def _normalise(h: Holdings) -> Dict[str, float]:
    total = sum(h.values())
    if total <= 0:
        raise ValueError("Holdings must have positive total weight")
    return {k: v / total for k, v in h.items()}


def overlap(fund_a: Holdings, fund_b: Holdings) -> float:
    """Weighted overlap between two funds, 0.0 (none) to 1.0 (identical).

    Sum over common securities of min(weight_a, weight_b), after normalising
    each fund's weights to sum to 1.
    """
    a, b = _normalise(fund_a), _normalise(fund_b)
    return sum(min(a[k], b[k]) for k in a.keys() & b.keys())


def overlap_matrix(funds: Mapping[str, Holdings]) -> Dict[Tuple[str, str], float]:
    """Pairwise overlap for every pair of funds."""
    return {(x, y): overlap(funds[x], funds[y]) for x, y in combinations(funds, 2)}


def look_through(
    allocation: Mapping[str, float],
    exposures: Mapping[str, Mapping[str, float]],
) -> Dict[str, float]:
    """Combine each fund's exposure (by stock, sector or market cap) into one portfolio view.

    allocation: {fund: amount or weight in your portfolio}
    exposures:  {fund: {bucket: weight within the fund}}
    Returns {bucket: portfolio weight} summing to 1.0, sorted largest first.
    """
    alloc = _normalise(allocation)
    missing = set(alloc) - set(exposures)
    if missing:
        raise KeyError(f"No exposure data for: {sorted(missing)}")
    out: Dict[str, float] = {}
    for fund, w in alloc.items():
        for bucket, x in _normalise(exposures[fund]).items():
            out[bucket] = out.get(bucket, 0.0) + w * x
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))
