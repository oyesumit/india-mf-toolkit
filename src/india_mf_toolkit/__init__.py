"""india-mf-toolkit: open-source analytics for Indian mutual fund investors and advisors."""
from .amfi import SchemeNAV, fetch_latest_navs, parse_nav_all, search
from .portfolio import look_through, overlap, overlap_matrix
from .swp import (
    SWPResult,
    max_sustainable_withdrawal,
    monte_carlo_success_rate,
    required_corpus,
    simulate_swp,
)
from .xirr import xirr

__version__ = "0.1.0"

__all__ = [
    "xirr",
    "simulate_swp",
    "max_sustainable_withdrawal",
    "required_corpus",
    "monte_carlo_success_rate",
    "SWPResult",
    "overlap",
    "overlap_matrix",
    "look_through",
    "parse_nav_all",
    "fetch_latest_navs",
    "search",
    "SchemeNAV",
]
