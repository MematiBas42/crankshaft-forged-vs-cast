"""Tests for calc/fatigue.py. Run: cd calc && python -m pytest -q fatigue_cases.py"""
import pytest

import fatigue as f
from inputs import load

I = load()


def test_inputs_all_sourced():
    for name, row in I.rows.items():
        assert row["source"], name


def test_basquin_reproduces_table_2_4_strength_at_1e6():
    # 1 % tolerance: b is tabulated to 3 decimals (357.3 vs 359 MPa for steel)
    assert f.basquin_S(I["sf_forged"], I["b_forged"], 1e6) == pytest.approx(359, rel=0.01)
    assert f.basquin_S(I["sf_cast"], I["b_cast"], 1e6) == pytest.approx(263, rel=0.01)


def test_notched_exponent_matches_report_eq_4_7_4_8():
    assert f.notched_b(I["sf_forged"], I["b_forged"], I["Kf_forged"]) == pytest.approx(-0.1704, abs=0.0015)
    assert f.notched_b(I["sf_cast"], I["b_cast"], I["Kf_cast_high"]) == pytest.approx(-0.1611, abs=0.0015)


@pytest.mark.parametrize("Sa,N", [(140.3, 49_695), (115.0, 182_710), (95.9, 585_600)])
def test_life_reproduces_table_4_5_forged(Sa, N):
    got = f.life_notched_goodman(Sa, I["sf_forged"], I["b_forged"], I["Kf_forged"], I["Su_forged"], I["R_ratio"])
    assert got == pytest.approx(N, rel=0.03)


@pytest.mark.parametrize("Sa,N", [(185.6, 2_978), (152.1, 13_219), (126.8, 49_125), (103.1, 210_216)])
def test_life_reproduces_table_4_6_cast(Sa, N):
    got = f.life_notched_goodman(Sa, I["sf_cast"], I["b_cast"], I["Kf_cast_high"], I["Su_cast"], I["R_ratio"])
    assert got == pytest.approx(N, rel=0.03)


def test_mean_to_alternating_ratio_for_R_minus_0_2():
    assert f.mean_over_amp(-0.2) == pytest.approx(0.667, abs=1e-3)


def test_kf_from_q():
    assert f.kf(3.09, 0.92) == pytest.approx(2.93, abs=0.01)
    assert f.kf(3.09, 0.2) == pytest.approx(1.42, abs=0.01)


def test_allowable_amplitude_inverse_of_life():
    args = (I["sf_forged"], I["b_forged"], I["Kf_forged"], I["Su_forged"], I["R_ratio"])
    Sa = f.allowable_Sa(1e6, *args)
    assert f.life_notched_goodman(Sa, *args) == pytest.approx(1e6, rel=1e-6)


def test_section_scale_for_equal_strength_is_cube_root():
    assert f.section_scale(100.0, 80.0) == pytest.approx((100 / 80) ** (1 / 3))
