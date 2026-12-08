"""Tests for cad/equal_strength.py. Run: cd cad && python -m pytest -q equal_strength_cases.py"""
import math

import pytest

import equal_strength as es
import fig45

P0 = fig45.Params()


def test_hollow_section_modulus_formula():
    D, d = 40.0, 20.0
    assert es.z_hollow(D, d) == pytest.approx(math.pi * (D ** 4 - d ** 4) / (32 * D))


def test_required_diameter_meets_ratio():
    D = es.required_pin_d(1.2, P0.d_pin, P0.d_pin_bore)
    assert es.z_hollow(D, P0.d_pin_bore) / es.z_hollow(P0.d_pin, P0.d_pin_bore) == pytest.approx(1.2, rel=1e-9)


def test_ratio_one_leaves_geometry_unchanged():
    r = es.grow(1.0)
    assert r["d_pin"] == pytest.approx(P0.d_pin)
    assert r["w_cw"] == pytest.approx(P0.w_cw, abs=0.05)


R = es.grow(1.134)


def test_counterweight_restores_first_moment():
    assert R["first_moment_kgmm"] == pytest.approx(R["first_moment_base_kgmm"], rel=0.005)


def test_local_growth_mass_between_same_geometry_and_whole_scaling():
    m0 = R["mass_base_iron_kg"]
    assert m0 < R["mass_iron_kg"] < m0 * 1.134


def test_web_margin_around_pin_is_kept():
    assert R["w_web_pin"] - R["d_pin"] == pytest.approx(P0.w_web_pin - P0.d_pin)


def test_cad_pin_section_reproduces_williams_analytical_nominal_stress():
    # Williams & Fatemi (2007) Table 4.1: Mc/I = 134.7 MPa at 630 N m (FEA 140.3 MPa)
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "calc"))
    from inputs import load
    s = 630e3 / es.z_hollow(P0.d_pin, P0.d_pin_bore)
    assert s == pytest.approx(load()["sigma_nom_analytical_630_forged"], rel=0.01)
