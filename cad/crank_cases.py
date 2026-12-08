"""Tests for the parametric inline-4 crankshaft model (cad/crank.py).

Run: python -m pytest cad/crank_cases.py -q
"""
import math

import pytest

import crank


@pytest.fixture(scope="module")
def base():
    p = crank.Params()
    return p, crank.build(p)


def test_web_thickness_fills_pitch(base):
    p, _ = base
    # main journal + crankpin + two webs = one cylinder pitch
    assert math.isclose(p.l_main + p.l_pin + 2 * p.t_web, p.pitch)


def test_volume_bounds_from_primitives(base):
    """Solid volume must exceed the bare journals+pins and stay below the
    sum of all primitives (webs and counterweights overlap the journals)."""
    p, part = base
    v = part.volume
    v_journals = 5 * math.pi / 4 * p.d_main**2 * p.l_main
    v_pins = 4 * math.pi / 4 * p.d_pin**2 * p.l_pin
    assert v > v_journals + v_pins
    assert v < v_journals + v_pins + 8 * crank.web_profile_area(p) * p.t_web + 1e-6 + 2 * p.nose_len * math.pi / 4 * p.d_nose**2 + p.flange_t * math.pi / 4 * p.d_flange**2


def test_centre_of_mass_on_axis(base):
    """A flat-plane I4 crank (0-180-180-0) is statically balanced."""
    _, part = base
    c = part.center()
    assert abs(c.Y) < 0.05 and abs(c.Z) < 0.05


def test_pin_offset_equals_half_stroke():
    p = crank.Params()
    pins = crank.pin_centres(p)
    assert len(pins) == 4
    for (_, y, z) in pins:
        assert math.isclose(math.hypot(y, z), p.stroke / 2)
    # firing-order phasing 0-180-180-0
    assert [round(z) for (_, _, z) in pins] == [40, -40, -40, 40]


def test_hollow_pins_remove_expected_volume():
    p = crank.Params()
    solid = crank.build(p).volume
    hollow = crank.build(crank.Params(d_pin_bore=20.0)).volume
    expected = 4 * math.pi / 4 * 20.0**2 * p.l_pin
    assert math.isclose(solid - hollow, expected, rel_tol=0.02)


def test_mass_scales_with_density(base):
    _, part = base
    m = crank.masses(part.volume)
    assert math.isclose(m["GJS"] / m["steel"], crank.RHO["GJS"] / crank.RHO["steel"])


def test_pin_modulus_is_quarter_diameter():
    p = crank.Params()
    # long cylinder: V/A (lateral) = D/4
    assert math.isclose(crank.feature_moduli(p)["crankpin"], p.d_pin / 4)
