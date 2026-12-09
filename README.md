# india-mf-toolkit

Open-source Python analytics for **Indian mutual fund investors, distributors (MFDs) and advisors**.

Most retirement and portfolio tools are US-centric or locked inside paid platforms. This library gives developers and advisors a small, tested, dependency-free core they can build calculators, dashboards and client reports on.

> ⚠️ Educational tool, not investment advice. Results are pre-tax and depend entirely on your assumptions.

## Features (v0.1)

| Module | What it does |
|---|---|
| `xirr` | Annualised return for SIPs, lump sums and redemptions on irregular dates |
| `swp` | Inflation-indexed SWP simulation, max sustainable withdrawal, required corpus, Monte Carlo success rate, sequence-of-returns testing |
| `portfolio` | Weighted fund overlap, overlap matrix, sector / market-cap / stock look-through |
| `amfi` | Parse and fetch AMFI's daily `NAVAll.txt`, search schemes |

No third-party dependencies. Python 3.10+.

## Install

```bash
pip install git+https://github.com/oyesumit/india-mf-toolkit
```

## Quick start

```python
from datetime import date
from india_mf_toolkit import (
    xirr, simulate_swp, max_sustainable_withdrawal, required_corpus,
    monte_carlo_success_rate, overlap, look_through, fetch_latest_navs, search,
)

# XIRR of a SIP
flows = [(date(2025, m, 5), -10_000) for m in range(1, 13)] + [(date(2026, 1, 5), 128_000)]
print(f"XIRR: {xirr(flows):.2%}")

# Retirement: ₹2 crore corpus, 9% return, 6% inflation, 30 years
print(max_sustainable_withdrawal(20_000_000, 0.09, 30, inflation=0.06))  # starting ₹/month
print(required_corpus(75_000, 0.09, 30, inflation=0.06))                # corpus needed

res = simulate_swp(20_000_000, 80_000, 0.09, 30, inflation=0.06)
print(res.sustained, res.months_lasted, round(res.final_corpus))

# Probability the plan survives volatile markets
print(monte_carlo_success_rate(20_000_000, 80_000, 0.10, 0.16, 30, runs=5000, seed=42))

# Overlap between two funds' holdings (% weights)
print(overlap({"HDFC Bank": 9, "ICICI Bank": 7, "Infosys": 5},
              {"HDFC Bank": 6, "ICICI Bank": 8, "TCS": 4}))

# Portfolio sector look-through
print(look_through({"Flexi Cap": 60, "Mid Cap": 40},
                   {"Flexi Cap": {"Financials": 30, "IT": 15, "Other": 55},
                    "Mid Cap": {"Financials": 12, "Industrials": 25, "Other": 63}}))

# Latest NAVs from AMFI
navs = fetch_latest_navs()
for n in search(navs, "mid cap direct growth")[:5]:
    print(n.scheme_code, n.name, n.nav, n.nav_date)
```

## How the SWP model works

- Withdrawals are taken at the **start of each month**, then the rest grows at the monthly equivalent of the annual return.
- The withdrawal is **stepped up once a year** by inflation, so purchasing power stays constant.
- Pass `annual_returns=[...]` to test a specific return sequence. Bad years early on hurt far more than bad years late (sequence-of-returns risk).
- Monte Carlo draws independent normal annual returns. Real markets have fatter tails, so treat it as indicative.

## Roadmap

- [ ] Capital gains tax on SWP redemptions (equity / debt, FIFO units)
- [ ] Bucket strategy (liquid / hybrid / equity) with refill rules
- [ ] Historical NAV loader and rolling returns
- [ ] Risk metrics: Sharpe, Sortino, max drawdown, upside/downside capture
- [ ] Portfolio holdings importers (CAS statements)
- [ ] Hindi and regional-language docs

Good first issues are labelled — contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT © Sumit Aggarwal
