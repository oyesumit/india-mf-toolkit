"""XIRR: annualised return for irregular cash flows (SIPs, lump sums, SWPs).

Sign convention: money you invest is negative, money you receive (redemptions,
current value) is positive.
"""
from __future__ import annotations

from datetime import date
from typing import Iterable, Sequence, Tuple

CashFlow = Tuple[date, float]


def _npv(rate: float, flows: Sequence[CashFlow], t0: date) -> float:
    return sum(amt / (1.0 + rate) ** ((d - t0).days / 365.0) for d, amt in flows)


def xirr(cashflows: Iterable[CashFlow], tol: float = 1e-9, max_iter: int = 200) -> float:
    """Return the annualised internal rate of return (e.g. 0.12 for 12%).

    Uses bisection on a bracketed interval, which is slower than Newton's
    method but never diverges.

    Raises ValueError if the flows don't contain both an outflow and an inflow.
    """
    flows = sorted(cashflows, key=lambda cf: cf[0])
    if len(flows) < 2:
        raise ValueError("Need at least two cash flows")
    if not (any(a < 0 for _, a in flows) and any(a > 0 for _, a in flows)):
        raise ValueError("Cash flows must include at least one negative and one positive amount")

    t0 = flows[0][0]
    lo, hi = -0.9999, 1.0
    f_lo = _npv(lo, flows, t0)
    f_hi = _npv(hi, flows, t0)
    # Widen the upper bound for very high returns.
    while f_lo * f_hi > 0 and hi < 1e6:
        hi *= 2
        f_hi = _npv(hi, flows, t0)
    if f_lo * f_hi > 0:
        raise ValueError("Could not bracket a solution for XIRR")

    for _ in range(max_iter):
        mid = (lo + hi) / 2
        f_mid = _npv(mid, flows, t0)
        if abs(f_mid) < tol or (hi - lo) / 2 < tol:
            return mid
        if f_lo * f_mid < 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / 2
