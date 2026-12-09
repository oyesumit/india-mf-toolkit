# Contributing

Thanks for helping! This project aims to be a reliable, well-tested core for Indian mutual fund analytics.

## Setup

```bash
git clone https://github.com/oyesumit/india-mf-toolkit
cd india-mf-toolkit
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## Guidelines

- Keep the core **dependency-free** (standard library only) unless discussed in an issue first.
- Every new function needs tests and a docstring stating units (annual decimals, ₹, % weights).
- Financial assumptions must be explicit and documented. No hidden defaults.
- Small, focused pull requests are easier to review.

## Good places to start

Look for issues labelled `good first issue`, or pick an item from the Roadmap in the README.
