"""Read AMFI's daily NAV file (https://www.amfiindia.com/spages/NAVAll.txt).

Format: semicolon-separated rows
    Scheme Code;ISIN Div Payout/ISIN Growth;ISIN Div Reinvestment;Scheme Name;Net Asset Value;Date
interleaved with fund-house and category heading lines.
"""
from __future__ import annotations

import urllib.request
from dataclasses import dataclass
from datetime import date, datetime
from typing import Dict, List, Optional

NAV_ALL_URL = "https://www.amfiindia.com/spages/NAVAll.txt"


@dataclass(frozen=True)
class SchemeNAV:
    scheme_code: str
    isin_growth: Optional[str]
    isin_reinvest: Optional[str]
    name: str
    nav: float
    nav_date: date
    amc: Optional[str]
    category: Optional[str]


def parse_nav_all(text: str) -> List[SchemeNAV]:
    """Parse the contents of NAVAll.txt. Rows with a non-numeric NAV are skipped."""
    out: List[SchemeNAV] = []
    amc = category = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("Scheme Code"):
            continue
        parts = line.split(";")
        if len(parts) < 6:
            # Heading line: categories look like "Open Ended Schemes(Equity Scheme - Mid Cap Fund)"
            if "Scheme" in line and "(" in line:
                category = line
            else:
                amc = line
            continue
        code, isin_g, isin_r, name, nav_s, date_s = (p.strip() for p in parts[:6])
        try:
            nav = float(nav_s)
            nav_date = datetime.strptime(date_s, "%d-%b-%Y").date()
        except ValueError:
            continue
        out.append(
            SchemeNAV(code, isin_g if isin_g not in ("", "-") else None,
                      isin_r if isin_r not in ("", "-") else None,
                      name, nav, nav_date, amc, category)
        )
    return out


def fetch_latest_navs(timeout: float = 30.0) -> List[SchemeNAV]:
    """Download and parse today's NAVAll.txt from AMFI (needs internet access)."""
    with urllib.request.urlopen(NAV_ALL_URL, timeout=timeout) as resp:
        return parse_nav_all(resp.read().decode("utf-8", errors="replace"))


def search(navs: List[SchemeNAV], query: str) -> List[SchemeNAV]:
    """Case-insensitive scheme-name search, e.g. search(navs, "mid cap direct growth")."""
    words = query.lower().split()
    return [n for n in navs if all(w in n.name.lower() for w in words)]


def by_code(navs: List[SchemeNAV]) -> Dict[str, SchemeNAV]:
    return {n.scheme_code: n for n in navs}
