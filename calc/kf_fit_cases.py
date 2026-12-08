"""Tests for calc/kf_fit.py. Run: cd calc && python -m pytest -q kf_fit_cases.py"""
import numpy as np
import pytest

import fatigue as f
import kf_fit as kfit
from inputs import load

I = load()


def test_recovers_known_kf_from_synthetic_data():
    Ma = np.array([630, 630, 517, 517, 431])
    sa = Ma * I["Sa_630_cast"] / 630
    N = [f.life_notched_goodman(s, I["sf_cast"], I["b_cast"], 2.2, I["Su_cast"], I["R_ratio"]) for s in sa]
    data = [{"Ma_Nm": m, "Nf": n} for m, n in zip(Ma, N)]
    assert kfit.fit_kf(I, "cast", data)["Kf"] == pytest.approx(2.2, rel=1e-4)


def test_runouts_are_excluded():
    d = kfit.failures("forged")
    assert len(d) == 6 and all(r["Ma_Nm"] >= 517 for r in d)


def test_forged_fit_validates_method_against_williams_kf():
    # Williams derived Kf = 3.78 from FEA Kt and Peterson q, not from the tests;
    # the test-calibrated value must agree within 10 % for the method to be trusted
    assert kfit.fit_kf(I, "forged")["Kf"] == pytest.approx(I["Kf_forged"], rel=0.10)


def test_bootstrap_interval_contains_point_estimate():
    r = kfit.fit_kf(I, "cast", n_boot=300, seed=2)
    assert r["ci95"][0] <= r["Kf"] <= r["ci95"][1]


def test_q_from_fit_and_same_geometry_kf():
    r = kfit.run(I)
    q = (r["cast"]["Kf"] - 1) / (I["Kt_cast"] - 1)
    assert r["q_cast_fit"] == pytest.approx(q)
    assert r["Kf_cast_same_geometry_fit"] == pytest.approx(1 + q * (I["Kt_forged"] - 1))


def test_calibrated_returns_both_routes_and_is_cached():
    a = kfit.calibrated(I)
    assert a["forged"] == pytest.approx(kfit.fit_kf(I, "forged")["Kf"])
    assert a["cast"] == pytest.approx(kfit.fit_kf(I, "cast")["Kf"])
    assert kfit.calibrated(I) is a
