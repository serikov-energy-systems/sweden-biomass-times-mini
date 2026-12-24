"""Checks on the saved model results (no GAMS needed)."""
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def winter_premium(run):
    p = pd.read_csv(ROOT / "results/csv/rep_h2price.csv")
    p = p[(p.run == run) & (p["T"] == 2045)].set_index("uni")["value"]
    return p["WI"] - p[["SP", "SU", "FA"]].max()


@pytest.mark.parametrize("run, expected", [("electrons_win_ontime", 58), ("forest_first_ontime", 86),
                                           ("scarce_forest_ontime", 86)])
def test_hydrogen_winter_premium_quoted_in_readme(run, expected):
    assert winter_premium(run) == pytest.approx(expected, abs=0.6)


def test_protocol_checks_all_pass():
    text = (ROOT / "results/iamc/checks.md").read_text(encoding="utf-8")
    rows = [r for r in text.splitlines() if "| pass |" in r or "| fail |" in r]
    assert len(rows) == 7 and not any("| fail |" in r for r in rows)


def test_iamc_export_net_zero_and_unique_rows():
    d = pd.read_csv(ROOT / "results/iamc/sweden_times_mini_iamc.csv")
    d.columns = [str(c).lower() for c in d.columns]
    years = [c for c in d.columns if c.isdigit()]
    assert not d.duplicated(["scenario", "variable"]).any()
    net = d[d.variable == "Emissions|CO2"]
    if len(net):
        assert (net[[y for y in years if int(y) >= 2045]] <= 1e-6).all().all()
