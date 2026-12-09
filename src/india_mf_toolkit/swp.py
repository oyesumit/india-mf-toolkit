"""Systematic Withdrawal Plan (SWP) and retirement-corpus sustainability.

All rates are annual decimals (0.10 = 10%). Withdrawals happen at the start of
each month and are stepped up once a year by `inflation` to keep purchasing
power constant. Returns compound monthly at the equivalent monthly rate.

Taxes and exit loads are NOT modelled in v0.1; results are pre-tax.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import List, Optional, Sequence


def _monthly_rate(annual: float) -> float:
    return (1.0 + annual) ** (1.0 / 12.0) - 1.0


@dataclass
class YearRow:
    year: int
    opening_corpus: float
    withdrawn: float
    growth: float
    closing_corpus: float


@dataclass
class SWPResult:
    sustained: bool
    months_lasted: int
    final_corpus: float
    total_withdrawn: float
    schedule: List[YearRow] = field(default_factory=list)


def simulate_swp(
    corpus: float,
    monthly_withdrawal: float,
    annual_return: float,
    years: int,
    inflation: float = 0.06,
    annual_returns: Optional[Sequence[float]] = None,
) -> SWPResult:
    """Simulate an inflation-indexed SWP month by month.

    Pass `annual_returns` (one value per year) to use a return sequence instead
    of a constant `annual_return`; this is how sequence-of-returns risk is tested.
    """
    if corpus <= 0 or monthly_withdrawal < 0 or years <= 0:
        raise ValueError("corpus and years must be positive, withdrawal non-negative")
    if annual_returns is not None and len(annual_returns) < years:
        raise ValueError("annual_returns must have at least `years` values")

    balance = corpus
    withdrawal = monthly_withdrawal
    total_withdrawn = 0.0
    months = 0
    schedule: List[YearRow] = []

    for y in range(years):
        r = _monthly_rate(annual_returns[y] if annual_returns is not None else annual_return)
        opening, withdrawn_y, growth_y = balance, 0.0, 0.0
        for _ in range(12):
            take = min(withdrawal, balance)
            balance -= take
            withdrawn_y += take
            if take < withdrawal:  # ran out mid-month
                schedule.append(YearRow(y + 1, opening, withdrawn_y, growth_y, 0.0))
                return SWPResult(False, months, 0.0, total_withdrawn + withdrawn_y, schedule)
            g = balance * r
            balance += g
            growth_y += g
            months += 1
        total_withdrawn += withdrawn_y
        schedule.append(YearRow(y + 1, opening, withdrawn_y, growth_y, balance))
        withdrawal *= 1.0 + inflation

    return SWPResult(True, months, balance, total_withdrawn, schedule)


def max_sustainable_withdrawal(
    corpus: float,
    annual_return: float,
    years: int,
    inflation: float = 0.06,
    tol: float = 1.0,
) -> float:
    """Largest starting monthly withdrawal that lasts exactly `years` (to within `tol` rupees)."""
    lo, hi = 0.0, corpus
    while hi - lo > tol:
        mid = (lo + hi) / 2
        if simulate_swp(corpus, mid, annual_return, years, inflation).sustained:
            lo = mid
        else:
            hi = mid
    return lo


def required_corpus(
    monthly_withdrawal: float,
    annual_return: float,
    years: int,
    inflation: float = 0.06,
    tol: float = 100.0,
) -> float:
    """Smallest corpus that funds the given starting monthly withdrawal for `years`."""
    lo, hi = monthly_withdrawal, monthly_withdrawal * 12 * years * 10
    while hi - lo > tol:
        mid = (lo + hi) / 2
        if simulate_swp(mid, monthly_withdrawal, annual_return, years, inflation).sustained:
            hi = mid
        else:
            lo = mid
    return hi


def monte_carlo_success_rate(
    corpus: float,
    monthly_withdrawal: float,
    mean_return: float,
    volatility: float,
    years: int,
    inflation: float = 0.06,
    runs: int = 5000,
    seed: Optional[int] = None,
) -> float:
    """Share of simulated paths (normal annual returns) in which the corpus lasts `years`.

    A simple model: annual returns are independent draws from
    Normal(mean_return, volatility), floored at -95%. Real markets have fatter
    tails and autocorrelation, so treat the output as indicative.
    """
    rng = random.Random(seed)
    ok = 0
    for _ in range(runs):
        seq = [max(-0.95, rng.gauss(mean_return, volatility)) for _ in range(years)]
        if simulate_swp(corpus, monthly_withdrawal, mean_return, years, inflation, seq).sustained:
            ok += 1
    return ok / runs
