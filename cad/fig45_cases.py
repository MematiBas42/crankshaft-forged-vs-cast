"""Tests for the measured single-cylinder forged crankshaft model
(Montazersadgh & Fatemi, 2007, Report II, Fig. 4.5, PDF p. 118).

Run: cd cad && python -m pytest fig45_cases.py -q
"""
import math

import pytest

import fig45 as m

P = m.Params()


@pytest.fixture(scope="module")
def part():
    return m.build(P)


def test_mass_matches_weighed_forged_part(part):
    # Report II p. 77: forged crankshaft weighed 3.80 kg; acceptance +/-5 %
    mass = part.volume * m.RHO["forged_steel"] * 1e-9
    assert abs(mass - 3.80) / 3.80 <= 0.05


def test_same_geometry_mass_ratio_is_density_ratio(part):
    ms = part.volume * m.RHO["forged_steel"]
    mc = part.volume * m.RHO["ductile_iron"]
    assert mc / ms == pytest.approx(7197 / 7833, rel=1e-12)


def test_crank_radius_matches_drawing_and_table_3_2():
    assert P.crank_r == pytest.approx(36.98, abs=0.01)  # Fig. 4.5; Table 3.2: 37 mm


def test_axial_chain_matches_drawing():
    # collar-to-collar span scaled from Fig. 4.5 = 104.9 mm (+/-1.5 mm)
    span = P.l_collar_l + 2 * P.t_web + P.l_pin + P.l_collar_r
    assert span == pytest.approx(104.9, abs=1.5)
    # right-hand chain from the drawing: 18.80+12.19+6.73+29.08+23.88+3.81
    chain = sum(l for _, l in P.right_steps) + P.l_taper + sum(l for _, l in P.tail_steps)
    assert chain == pytest.approx(94.49, abs=0.01)


def test_web_taper_removes_material_on_pin_side():
    plain = m.build(m.Params(taper_slope=(0.0, 0.0)))
    tapered = m.build(P)
    assert plain.volume > tapered.volume
    assert tapered.center().Z < plain.center().Z


def test_flank_slots_remove_analytic_volume():
    a = m.build(m.Params(slot_depth=0.0)).volume
    b = m.build(P).volume
    zlo, zhi = P.slot_z[0], min(P.slot_z[1], 0.0)  # flank exists only below the main axis
    expect = 4 * (P.t_web - P.slot_wall) * P.slot_depth * (zhi - zlo)
    assert a - b == pytest.approx(expect, rel=0.03)


def test_pin_bore_removes_analytic_volume():
    # taper off so the wedge cut does not overlap the bore
    solid = m.build(m.Params(d_pin_bore=0.0, taper_slope=(0.0, 0.0))).volume
    hollow = m.build(m.Params(taper_slope=(0.0, 0.0))).volume
    expect = math.pi / 4 * P.d_pin_bore ** 2 * P.l_pin_bore
    assert solid - hollow == pytest.approx(expect, rel=0.03)


def test_centre_of_mass_near_axis_on_counterweight_side(part):
    # Report II p. 77: CG "very close" to the main bearing centre line; the
    # balance holes drilled in the counterweights (not modelled) bring it onto
    # the axis, so the undrilled model sits slightly on the counterweight side.
    c = part.center()
    assert abs(c.Y) < 1e-6
    assert -5.0 < c.Z <= 0.0


def test_cylinder_modulus_sanity():
    assert m.cylinder_modulus(40.0, 1e6) == pytest.approx(10.0, rel=1e-4)
