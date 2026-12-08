"""Tests for calc/decision.py. Run: cd calc && python -m pytest -q decision_cases.py"""
import numpy as np
import pytest

import decision as d
import energy
import fatigue as fat
from inputs import load

I = load()
C = d.criteria(I)
FOUR = {k: v for k, v in C.items() if k not in d.SCREEN}


def test_moment_capacity_from_censored_component_fit():
    import component_sn as csn
    f, c = C["fatigue_moment_Nm"]["forged"], C["fatigue_moment_Nm"]["cast"]
    assert f == pytest.approx(csn.fit_line(csn.load_tests("forged"))["M_1e6_Nm"])
    assert c == pytest.approx(csn.fit_line(csn.load_tests("cast"))["M_1e6_Nm"])
    assert f > c


def test_run_reports_three_criteria_without_energy():
    r = d.run(I)
    w = r["win_fraction_three_criteria_no_energy"]
    assert w["forged"] + w["cast"] == pytest.approx(1)


def test_default_energy_is_midpoint_of_same_boundary_ranges():
    E = energy.per_part(I)
    assert C["energy_MJ"]["forged"] == pytest.approx(0.5 * (E["forged"]["lo"] + E["forged"]["hi"]))
    assert C["energy_MJ"]["cast"] == pytest.approx(0.5 * (E["cast"]["lo"] + E["cast"]["hi"]))


def test_criteria_directions_and_screen():
    assert d.BENEFIT == {"fatigue_moment_Nm": True, "charpy_J": True, "mass_kg": False,
                         "cost_index": False, "energy_MJ": False}
    assert d.SCREEN == ("charpy_J",)


def test_normalised_scores_best_is_one():
    s = d.normalise(C)
    for k in C:
        assert max(s[k].values()) == pytest.approx(1.0)


def test_equal_weights_total_is_mean_of_scores():
    s = d.normalise(FOUR)
    tot = d.total(s, {k: 0.25 for k in FOUR})
    for r in d.ROUTES:
        assert tot[r] == pytest.approx(np.mean([s[k][r] for k in FOUR]))


def test_crossover_gives_tie():
    x = d.crossover_weight(C, "fatigue_moment_Nm", exclude=d.SCREEN)
    s = d.normalise(C)
    others = [k for k in FOUR if k != "fatigue_moment_Nm"]
    w = {k: (1 - x) / len(others) for k in others}
    w["fatigue_moment_Nm"] = x
    w["charpy_J"] = 0.0
    tot = d.total(s, w)
    assert tot["forged"] == pytest.approx(tot["cast"], abs=1e-9)


def test_win_fraction_is_a_reproducible_probability():
    a = d.win_fraction(FOUR, n=2000, seed=1)
    assert a == d.win_fraction(FOUR, n=2000, seed=1)
    assert a["forged"] + a["cast"] == pytest.approx(1)


def test_sampled_with_degenerate_ranges_equals_fixed_case():
    ef, ec = C["energy_MJ"]["forged"], C["energy_MJ"]["cast"]
    a = d.win_fraction_sampled(I, (ef, ef), (ec, ec), n=3000, seed=3)
    assert a["forged"] == pytest.approx(d.win_fraction(FOUR, n=3000, seed=3)["forged"])


def test_higher_cast_energy_never_helps_cast():
    lo = d.win_fraction_sampled(I, (40, 40), (40, 50), n=3000, seed=4)
    hi = d.win_fraction_sampled(I, (40, 40), (90, 100), n=3000, seed=4)
    assert hi["forged"] >= lo["forged"]


def test_conservative_williams_bound_needs_more_fatigue_weight():
    # Williams' 1.36 (431/316, a lower bound) is below the censored-fit ratio, so forged needs more weight
    r = d.run(I)
    assert 0 < r["fatigue_crossover_four_criteria"] < r["fatigue_crossover_four_criteria_williams_bound"] < 1


def test_base_case_samples_same_boundary_energy_ranges():
    r = d.run(I)
    E = energy.per_part(I)
    assert r["energy_ranges_MJ"]["forged"] == (E["forged"]["lo"], E["forged"]["hi"])
    w = r["win_fraction_four_criteria"]
    assert w["forged"] + w["cast"] == pytest.approx(1)
