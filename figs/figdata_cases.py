"""Tests for figs/figdata.py. Run from project root: python -m pytest -q figs"""
import numpy as np
import pytest

import figdata as fd

I = fd.load_inputs()


def test_table31_counts_and_runouts():
    t = fd.table31()
    assert sum(r["route"] == "forged" for r in t) == 9
    assert sum(r["route"] == "cast" for r in t) == 11
    assert [r["crank_id"] for r in t if r["runout"]] == ["FS-9", "FS-10", "FS-8"]


@pytest.mark.parametrize("route,kf,N_pub", [("forged", "Kf_forged", 49695), ("cast", "Kf_cast_high", 2978)])
def test_moment_curve_hits_630_at_williams_predicted_life(route, kf, N_pub):
    # Williams Tables 4.5/4.6: predicted life at 630 N m; our method within 3 %
    M = fd.moment_curve(I, route, np.array([N_pub]), I[kf])[0]
    assert M == pytest.approx(630.0, rel=0.03)


def test_moment_curve_is_decreasing():
    N = np.logspace(3, 7, 30)
    M = fd.moment_curve(I, "forged", N, I["Kf_forged"])
    assert np.all(np.diff(M) < 0)


def test_cost_stack_components_match_totals():
    st = fd.cost_stack()
    for r, comp in st["components"].items():
        tol = 0.10 if r == "forged" else 0.02  # forged rows sum to 45.57 vs 45.48 printed
        assert sum(comp.values()) == pytest.approx(st["total"][r], abs=tol)


def test_energy_per_part_same_boundary():
    e = fd.energy_per_part(I)
    assert e["cast"]["hi"] == pytest.approx(29.03 * 3.58)
    assert e["forged"]["lo"] > e["cast"]["hi"]


def test_calibrated_cast_curve_lies_between_williams_bracket():
    N = np.array([1e5])
    lo = fd.moment_curve(I, "cast", N, I["Kf_cast_high"])[0]
    hi = fd.moment_curve(I, "cast", N, I["Kf_cast_low"])[0]
    mid = fd.moment_curve(I, "cast", N, fd.kf_cast_fit(I))[0]
    assert lo < mid < hi


def test_modulus_profile_hot_spot_is_pin():
    prof = fd.modulus_profile()
    assert max(prof, key=lambda r: r["M_mm"])["region"] == "pin"
    xs = [(r["x0"], r["x1"]) for r in prof]
    assert all(a[1] == pytest.approx(b[0]) for a, b in zip(xs, xs[1:]))


def test_decision_curves_cross_at_crossover_weight():
    # base case (energy at range midpoints) has an interior crossover
    w = np.linspace(0, 1, 2001)
    c = fd.decision_curves(I, w, exclude=("charpy_J",))
    diff = c["forged"] - c["cast"]
    x = fd.decision_crossover(I, exclude=("charpy_J",))
    assert 0 < x < 1
    assert w[np.argmin(np.abs(diff))] == pytest.approx(x, abs=1e-3)


def test_forged_fitted_curve_below_williams_curve():
    N = np.array([1e5, 1e6])
    fit = fd.moment_curve(I, "forged", N, fd.kf_forged_fit(I))
    pub = fd.moment_curve(I, "forged", N, I["Kf_forged"])
    assert np.all(fit < pub)


def test_three_criteria_crossover_inside_unit_interval():
    x = fd.decision_crossover(I, exclude=("charpy_J", "energy_MJ"))
    assert 0 < x < 1


def test_component_line_passes_through_fitted_capacity():
    import component_sn as csn
    for route in ("forged", "cast"):
        fit = csn.fit_line(csn.load_tests(route))
        M = fd.component_line(route, np.array([1e6, 1e7]))
        assert M[0] == pytest.approx(fit["M_1e6_Nm"])
        assert M[1] == pytest.approx(fit["M_1e7_Nm"])


def test_programme_ratios_sorted_and_labelled():
    rows = fd.programme_ratios(I)
    assert len(rows) == 8
    assert all(r["label"] and r["ratio"] > 0 for r in rows)
    assert rows[0]["id"] == "williams_unrolled"


def test_hotspot_section_and_summary_agree():
    s, j = fd.hotspot_section(), fd.hotspot_summary()
    # the largest spheres lie on the shaft axis, which the y = 0 section contains
    assert s["r"].max() == pytest.approx(j["spots"][0]["r_mm"], abs=s["h"])
    assert set(j["region_max_r_mm"]) == {r["region"] for r in fd.modulus_profile()}


def test_programme_axis_covers_every_ratio_and_its_label():
    rows = fd.programme_ratios(I)
    lo, hi = fd.programme_xlim(rows)
    assert lo < min(r["ratio"] for r in rows) - 0.15 and hi > max(r["ratio"] for r in rows) + 0.15
