"""Tests for calc/component_sn.py. Run: cd calc && python -m pytest -q component_sn_cases.py"""
import math

import numpy as np
import pytest
from scipy.stats import chi2

import component_sn as c
from inputs import load

I = load()


def _synthetic(m6=400.0, k=-8.0, cens=1.2e6):
    M = [600, 600, 600, 500, 500, 500, 420, 420, 380, 380]
    eps = [0.06, -0.05, 0.0, 0.04, -0.06, 0.02, -0.03, 0.05, 0.0, 0.0]
    d = []
    for m, e in zip(M, eps):
        n = 10 ** (6 + k * (math.log10(m) - math.log10(m6)) + e)
        d.append({"Ma_Nm": m, "N": min(n, cens), "runout": n > cens})
    return d


def test_synthetic_line_with_censoring_is_recovered():
    d = _synthetic()
    assert any(r["runout"] for r in d)
    r = c.fit_line(d)
    assert r["M_1e6_Nm"] == pytest.approx(400.0, rel=0.03)
    assert r["k"] == pytest.approx(-8.0, rel=0.15)


def test_without_runouts_mle_equals_least_squares():
    d = c.load_tests("cast")
    assert not any(r["runout"] for r in d)
    r = c.fit_line(d)
    k, a = np.polyfit(np.log10([x["Ma_Nm"] for x in d]), np.log10([x["N"] for x in d]), 1)
    assert r["k"] == pytest.approx(k, rel=1e-4)
    assert r["M_1e6_Nm"] == pytest.approx(10 ** ((6 - a) / k), rel=1e-4)


def test_runout_term_is_survival_probability():
    # a run-out far above the median costs nothing, one far below costs a lot
    assert c.point_nll(z=-6.0, runout=True, sigma=0.2) == pytest.approx(0.0, abs=1e-6)
    assert c.point_nll(z=+4.0, runout=True, sigma=0.2) > 9.0


def test_forged_data_include_three_runouts():
    d = c.load_tests("forged")
    assert sum(r["runout"] for r in d) == 3 and len(d) == 9


def test_cast_capacity_reproduces_williams_316():
    # Williams & Fatemi (2007, p. 88) read 316 N-m at 1e6 cycles from the cast tests
    assert c.fit_line(c.load_tests("cast"))["M_1e6_Nm"] == pytest.approx(316, rel=0.05)


def test_forged_capacity_respects_runouts():
    # two forged crankshafts survived > 2e6 cycles at 431 N-m
    assert c.fit_line(c.load_tests("forged"))["M_1e6_Nm"] > 431


def test_profile_interval_brackets_estimate():
    r = c.fit_line(c.load_tests("cast"), ci=True)
    lo, hi = r["M_1e6_ci95"]
    assert lo < r["M_1e6_Nm"] < hi


def test_likelihood_ratio_p_value():
    assert c.lr_p(10.0, 8.0, df=1) == pytest.approx(chi2.sf(4.0, 1))


def test_notched_model_nll_uses_fitted_cast_kf():
    # cast tests have no run-outs: censored notched fit must give the LS K_f (2.51)
    r = c.fit_notched(I, "cast")
    assert r["Kf"] == pytest.approx(2.509, abs=0.01)


def test_same_geometry_stress_ratio():
    out = c.same_geometry_ratio(I, m_forged=469.0, m_cast=308.0, kf_cast=2.509)
    q = (2.509 - 1) / (I["Kt_cast"] - 1)
    kf_same = 1 + q * (I["Kt_forged"] - 1)
    sf = 469.0 * I["Sa_630_forged"] / 630
    sc = 308.0 * I["Sa_630_cast"] / 630 * 2.509 / kf_same
    assert out == pytest.approx(sf / sc)


def test_least_squares_forged_model_breaks_every_runout():
    r = c.run(I)["forged"]["ls_model_at_runouts"]
    assert len(r) == 3
    assert all(x["predicted"] < x["survived"] for x in r)


def test_non_nested_models_compared_by_aic():
    r = c.run(I)
    # line: a, k, sigma (3); notched: K_f, sigma (2); dAIC = AIC_notched - AIC_line
    for route in ("forged", "cast"):
        d = r[route]
        assert d["dAIC_notched_minus_line"] == pytest.approx(
            2 * (d["notched"]["nll"] - d["line"]["nll"]) + 2 * (2 - 3))
    assert r["forged"]["dAIC_notched_minus_line"] > 4
    assert 0 < r["cast"]["dAIC_notched_minus_line"] < 4
