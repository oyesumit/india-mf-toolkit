from datetime import date

import pytest

from india_mf_toolkit import (
    look_through,
    max_sustainable_withdrawal,
    monte_carlo_success_rate,
    overlap,
    overlap_matrix,
    parse_nav_all,
    required_corpus,
    search,
    simulate_swp,
    xirr,
)


# ---------- XIRR ----------
def test_xirr_simple_one_year_doubling():
    r = xirr([(date(2024, 1, 1), -100), (date(2025, 1, 1), 200)])
    assert r == pytest.approx(1.0, abs=0.01)  # 366-day leap year -> slightly under 100%


def test_xirr_ten_percent():
    r = xirr([(date(2023, 1, 1), -1000), (date(2024, 1, 1), 1100)])
    assert r == pytest.approx(0.10, abs=1e-4)


def test_xirr_monthly_sip():
    flows = [(date(2024, m, 1), -10000) for m in range(1, 13)]
    flows.append((date(2025, 1, 1), 126000))
    r = xirr(flows)
    assert 0.08 < r < 0.12


def test_xirr_rejects_one_sided():
    with pytest.raises(ValueError):
        xirr([(date(2024, 1, 1), -1), (date(2025, 1, 1), -1)])


# ---------- SWP ----------
def test_swp_zero_return_zero_inflation_lasts_exactly():
    res = simulate_swp(1_200_000, 10_000, 0.0, 10, inflation=0.0)
    assert res.sustained and res.final_corpus == pytest.approx(0.0, abs=1e-6)
    assert res.total_withdrawn == pytest.approx(1_200_000)


def test_swp_runs_out():
    res = simulate_swp(1_000_000, 50_000, 0.0, 5, inflation=0.0)
    assert not res.sustained
    assert res.months_lasted == 20


def test_max_sustainable_and_required_corpus_are_consistent():
    w = max_sustainable_withdrawal(10_000_000, 0.09, 30, inflation=0.06)
    assert simulate_swp(10_000_000, w, 0.09, 30, 0.06).sustained
    c = required_corpus(w, 0.09, 30, 0.06)
    assert c == pytest.approx(10_000_000, rel=0.001)


def test_sequence_of_returns_matters():
    good_first = [0.25] * 5 + [0.0] * 20
    bad_first = list(reversed(good_first))
    a = simulate_swp(5_000_000, 30_000, 0, 25, 0.06, good_first)
    b = simulate_swp(5_000_000, 30_000, 0, 25, 0.06, bad_first)
    assert a.months_lasted > b.months_lasted


def test_monte_carlo_bounds_and_seed():
    p1 = monte_carlo_success_rate(10_000_000, 40_000, 0.10, 0.15, 25, runs=500, seed=1)
    p2 = monte_carlo_success_rate(10_000_000, 40_000, 0.10, 0.15, 25, runs=500, seed=1)
    assert 0.0 <= p1 <= 1.0 and p1 == p2


# ---------- Portfolio ----------
def test_overlap():
    a = {"HDFC Bank": 10, "ICICI Bank": 8, "Infosys": 6, "Other A": 76}
    b = {"HDFC Bank": 6, "ICICI Bank": 9, "TCS": 5, "Other B": 80}
    assert overlap(a, b) == pytest.approx(0.06 + 0.08)
    assert overlap(a, a) == pytest.approx(1.0)
    assert overlap_matrix({"A": a, "B": b})[("A", "B")] == pytest.approx(0.14)


def test_look_through():
    alloc = {"Flexi": 60, "Mid": 40}
    sectors = {
        "Flexi": {"Financials": 30, "IT": 20, "Other": 50},
        "Mid": {"Financials": 10, "Industrials": 40, "Other": 50},
    }
    out = look_through(alloc, sectors)
    assert out["Financials"] == pytest.approx(0.22)
    assert out["Industrials"] == pytest.approx(0.16)
    assert sum(out.values()) == pytest.approx(1.0)


def test_look_through_missing_fund():
    with pytest.raises(KeyError):
        look_through({"X": 1}, {})


# ---------- AMFI ----------
SAMPLE = """Scheme Code;ISIN Div Payout/ ISIN Growth;ISIN Div Reinvestment;Scheme Name;Net Asset Value;Date

Open Ended Schemes(Equity Scheme - Mid Cap Fund)

Example Mutual Fund

123456;INF000A01234;-;Example Mid Cap Fund - Direct Plan - Growth;98.7654;05-Dec-2026
123457;INF000A01235;INF000A01236;Example Mid Cap Fund - Regular Plan - IDCW;N.A.;05-Dec-2026
"""


def test_parse_nav_all():
    navs = parse_nav_all(SAMPLE)
    assert len(navs) == 1
    n = navs[0]
    assert n.scheme_code == "123456" and n.nav == pytest.approx(98.7654)
    assert n.nav_date == date(2026, 12, 5)
    assert n.amc == "Example Mutual Fund" and "Mid Cap" in n.category
    assert n.isin_reinvest is None
    assert search(navs, "mid cap direct") == navs
