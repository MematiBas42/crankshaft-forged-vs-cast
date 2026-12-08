"""Tests for cad/chvorinov.py (regional casting modulus of the Fig 4.5 geometry).
Run: cd cad && python -m pytest -q chvorinov_cases.py -W ignore"""
import math

import build123d as bd
import pytest

import chvorinov as ch
import fig45

P = ch.as_cast_params()
PART = fig45.build(P)
REG = ch.regions(P, PART)


def test_whole_cube_modulus_is_side_over_six():
    # Weber et al. (2023): 150 mm cube <-> casting modulus 2.5 cm
    cube = bd.Box(150, 150, 150, align=(bd.Align.MIN,) * 3)
    m = ch.slab_modulus(cube, -1, 151)
    assert m["M_mm"] == pytest.approx(25.0, rel=1e-6)


def test_interior_slab_of_long_bar_excludes_cut_faces():
    bar = fig45._cyl(40.0, 200.0, 0.0)
    m = ch.slab_modulus(bar, 50.0, 150.0)
    assert m["M_mm"] == pytest.approx(40.0 / 4, rel=1e-3)


def test_regions_partition_the_volume():
    assert sum(r["V_mm3"] for r in REG.values()) == pytest.approx(PART.volume, rel=2e-3)


def test_relative_time_is_square_of_modulus_ratio():
    t = ch.relative_times(REG, ref="pin")
    for k, r in REG.items():
        assert t[k] == pytest.approx((r["M_mm"] / REG["pin"]["M_mm"]) ** 2)


def test_hot_spot_is_region_with_largest_modulus():
    hs = ch.hot_spot(REG)
    assert REG[hs]["M_mm"] == max(r["M_mm"] for r in REG.values())


def test_as_cast_envelope_has_no_bores():
    assert P.d_pin_bore == 0 and P.d_ctr_bore == 0


def test_pin_region_modulus_equals_bar_value():
    # solid pin between the webs is cooled on its lateral surface only -> d/4
    assert REG["pin"]["M_mm"] == pytest.approx(P.d_pin / 4, rel=0.01)


def test_cooling_areas_sum_to_part_surface():
    # every mould-contact face is owned by exactly one region (EPS slivers aside)
    assert sum(r["A_cool_mm2"] for r in REG.values()) == pytest.approx(PART.area, rel=5e-3)


def test_whole_part_modulus():
    assert ch.slab_modulus(PART, -1, 400)["M_mm"] == pytest.approx(PART.volume / PART.area, rel=1e-6)
