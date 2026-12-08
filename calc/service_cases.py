"""Tests for calc/service.py. Run: cd calc && python -m pytest -q service_cases.py"""
import pytest

import component_sn as csn
import service as sv
from inputs import load

I = load()
R = sv.run(I)


def test_local_amplitude_from_max_and_R():
    assert sv.local_amplitude(186.0, -0.12) == pytest.approx(186 * 1.12 / 2)


def test_equivalent_moment_uses_local_stress_per_moment():
    # Williams: nominal 140.3 MPa at 630 N m, local = Kt x nominal
    per_nm = I["Sa_630_forged"] / 630 * I["Kt_forged"]
    a = sv.local_amplitude(I["sigmax_service_forged"], I["R_service_forged"])
    assert R["forged"]["M_eq_Nm"] == pytest.approx(a / per_nm * R["forged"]["mean_stress_factor"])


def test_mean_stress_shift_to_test_ratio_is_small():
    for r in ("forged", "cast"):
        assert R[r]["mean_stress_factor"] == pytest.approx(1.0, abs=0.01)


def test_service_range_matches_montazersadgh_210_mpa():
    # Montazersadgh (p. 137): operating stress range at location 2 of the forged part = 210 MPa
    rng = I["sigmax_service_forged"] * (1 - I["R_service_forged"])
    assert rng == pytest.approx(210, rel=0.02)


def test_safety_factor_is_capacity_over_service_moment():
    for r in ("forged", "cast"):
        fit = csn.fit_line(csn.load_tests(r))
        assert R[r]["SF"]["1e6"] == pytest.approx(fit["M_1e6_Nm"] / R[r]["M_eq_Nm"])
        assert R[r]["SF"]["1e7"] == pytest.approx(fit["M_1e7_Nm"] / R[r]["M_eq_Nm"])


def test_safety_factor_falls_with_life_and_forged_keeps_more_margin():
    for r in ("forged", "cast"):
        s = R[r]["SF"]
        assert s["1e6"] > s["1e7"] > s["design_car"] > 0
    assert R["forged"]["SF"]["design_car"] > R["cast"]["SF"]["design_car"]


def test_direct_fea_route_agrees_with_kt_route():
    # local stress per unit moment straight from Williams Tables 4.3-4.4
    a = sv.run(I)
    assert a["cast"]["SF_direct_fea"]["1e7"] == pytest.approx(a["cast"]["SF"]["1e7"], rel=0.01)
    assert a["forged"]["SF_direct_fea"]["1e7"] == pytest.approx(a["forged"]["SF"]["1e7"], rel=0.04)
    assert a["forged"]["SF_direct_fea"]["1e7"] < a["forged"]["SF"]["1e7"]
