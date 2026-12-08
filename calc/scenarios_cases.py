"""Tests for calc/scenarios.py. Run: cd calc && python -m pytest -q"""
import pytest

import scenarios as s
from inputs import load

I = load()
R = s.run(I)


def test_same_geometry_mass_is_density_scaled_weighed_mass():
    assert R["mass"]["cast_same_geometry_kg"] == pytest.approx(3.80 * 7197 / 7833, rel=1e-9)


def test_actual_cast_design_heavier_than_same_geometry():
    assert R["mass"]["cast_design_vs_same_geometry_pct"] == pytest.approx(100 * (3.58 / (3.80 * 7197 / 7833) - 1), rel=1e-9)
    assert R["mass"]["cast_design_vs_same_geometry_pct"] > 0


def test_cast_in_forged_geometry_has_lower_allowable_amplitude():
    a = R["fatigue"]["allowable_Sa_1e6_MPa"]
    assert a["cast_same_geometry"] < a["forged"]


def test_cast_same_geometry_kf_uses_forged_kt_and_cast_q():
    assert R["fatigue"]["Kf_cast_same_geometry"] == pytest.approx(1 + 0.92 * (3.94 - 1))


def test_equal_strength_scale_and_mass_bound():
    sc = R["equal_strength"]["linear_scale"]
    assert sc > 1
    m = R["equal_strength"]["cast_mass_upper_bound_kg"]
    assert m == pytest.approx(R["mass"]["cast_same_geometry_kg"] * sc ** 3, rel=1e-9)


def test_life_ratio_at_same_moment_favours_forged():
    assert R["fatigue"]["life_ratio_forged_over_cast_same_geometry_at_630Nm"] > 1


def test_cost_index_forged_100():
    ci = R["cost"]["index_forged_100"]
    assert ci["forged"] == pytest.approx(100)
    assert ci["cast"] == pytest.approx(100 * 38.83 / 45.48, rel=1e-9)


def test_cost_components_sum_to_total():
    # Source Table 5.9 (verified at 300 dpi): the forged factor column sums to
    # 45.57 against a printed total of 45.48 (source rounding/typo, 0.2 %).
    tol = {"cast": 0.02, "forged": 0.10, "microalloy": 0.02, "ADI": 0.02}
    for route in ("cast", "forged", "microalloy", "ADI"):
        parts = R["cost"]["components"][route]
        assert sum(parts.values()) == pytest.approx(R["cost"]["total"][route], abs=tol[route])


def test_variable_plus_fixed_equals_total():
    # Microalloy: printed 26.56 + 11.60 = 38.16 vs total 41.15 (source
    # inconsistency, verified at 300 dpi) -> its fixed/variable split is not used.
    assert "microalloy" not in R["cost"]["fixed_share_pct"]
    for route in ("cast", "forged", "ADI"):
        assert I[f"cost_variable_{route}"] + I[f"cost_fixed_{route}"] == pytest.approx(R["cost"]["total"][route], abs=0.02)


def test_calibrated_cast_kf_lies_inside_williams_bracket():
    k = R["fatigue_calibrated"]["Kf_cast_own_geometry"]
    assert 1.42 < k < 2.93


def test_calibrated_same_geometry_is_stronger_than_peterson_q_case():
    fc = R["fatigue_calibrated"]["allowable_Sa_1e6_MPa"]["cast_same_geometry"]
    assert fc > R["fatigue"]["allowable_Sa_1e6_MPa"]["cast_same_geometry"]


def test_equal_strength_scale_from_calibrated_stress_ratio():
    e = R["equal_strength"]
    assert e["linear_scale"] == pytest.approx(e["stress_ratio"] ** (1 / 3))


def test_calibrated_scenario_uses_fitted_kf_for_both_routes():
    import kf_fit
    import fatigue as fat
    c = R["fatigue_calibrated"]
    k = kf_fit.calibrated(I)
    assert c["Kf_forged"] == pytest.approx(k["forged"])
    sa = fat.allowable_Sa(1e6, I["sf_forged"], I["b_forged"], k["forged"], I["Su_forged"], I["R_ratio"])
    assert c["allowable_Sa_1e6_MPa"]["forged"] == pytest.approx(sa)
    assert c["moment_capacity_1e6_Nm"]["forged"] == pytest.approx(sa * 630 / I["Sa_630_forged"])


def test_calibrated_cast_capacity_consistent_with_williams_trend_value():
    # consistency (not independent): Williams' 316 N m (p. 88) is read from the S-N fit of the same tests
    assert R["fatigue_calibrated"]["moment_capacity_1e6_Nm"]["cast"] == pytest.approx(I["M_1e6_cast_test"], rel=0.03)


def test_model_ratio_is_conservative_for_forged_against_test_ratio():
    c = R["fatigue_calibrated"]["moment_capacity_1e6_Nm"]
    assert 1.0 < c["forged"] / c["cast"] < I["M_1e6_ratio_test"]


def test_component_block_uses_censored_fit():
    import component_sn as csn
    c = R["fatigue_component"]
    assert c["M_1e6_Nm"]["forged"] == pytest.approx(csn.fit_line(csn.load_tests("forged"))["M_1e6_Nm"])
    assert c["M_1e6_Nm"]["cast"] == pytest.approx(csn.fit_line(csn.load_tests("cast"))["M_1e6_Nm"])
    assert c["lr_p_notched_model"]["forged"] < 0.05


def test_equal_strength_ratio_comes_from_component_capacities():
    import component_sn as csn
    e = R["equal_strength"]
    c = R["fatigue_component"]
    kc = R["fatigue_calibrated"]["Kf_cast_own_geometry"]
    assert e["stress_ratio"] == pytest.approx(
        csn.same_geometry_ratio(I, c["M_1e6_Nm"]["forged"], c["M_1e6_Nm"]["cast"], kc), rel=1e-6)
    assert 1.0 < e["stress_ratio_runout_bound"] < e["stress_ratio"]
