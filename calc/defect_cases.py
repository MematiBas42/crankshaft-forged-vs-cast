"""Tests for calc/defect.py. Run: cd calc && python -m pytest -q defect_cases.py"""
import math

import pytest

import defect as df
from inputs import load

I = load()
R = df.run(I)


def test_eq1_smooth_fatigue_limit():
    assert df.sigma_w0(658) == pytest.approx(0.25 * 658 + 110)


def test_eq3_and_its_inverse():
    s = df.sigma_w(658, 300.0, 1.43, -0.13, 0.557)
    assert s == pytest.approx(1.43 * (0.34 * 658 + 170) / 300 ** (1 / 6) * ((1 + 0.13) / 2) ** 0.557)
    assert df.allowable_sqrt_area(s, -0.13, 658, 1.43, 0.557) == pytest.approx(300.0)


def test_harmless_size_at_R_minus_1_close_to_deguchi_80um():
    assert R["sqrt_area0_um"] == pytest.approx(80, rel=0.15)


def test_lefm_size_from_threshold():
    a = df.lefm_sqrt_area(110.0, 13.3)
    assert a == pytest.approx(((13.3 / (2 * 0.65 * 110.0)) ** 2 / math.pi) * 1e6)


def test_service_allowable_defect_is_millimetre_scale_and_methods_agree():
    s = R["service"]
    assert 1000 < s["eq3_um"] < 5000 and 1000 < s["lefm_um"] < 5000
    assert s["eq3_um"] == pytest.approx(s["lefm_um"], rel=0.25)


def test_tolerance_scales_with_sixth_power_of_stress():
    s = R["service"]
    assert s["eq3_um_at_1p5x_stress"] == pytest.approx(s["eq3_um"] / 1.5 ** 6)


def test_smooth_limit_lies_in_specimen_runout_failure_bracket():
    # Deguchi's limit is defined at 1e7 cycles; compare with the specimen bracket, not a 1e6 fit value
    assert I["spec_runout_cast"] < R["sigma_w0_MPa"] < I["spec_fail_min_cast"]


def test_eq3_tolerance_is_beyond_validated_region_so_lefm_is_reported():
    s = R["service"]
    assert s["eq3_um"] > I["deg_sqrt_area_region2_max"]
    assert s["beyond_eq3_validation"] is True
