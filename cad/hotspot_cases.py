"""Tests for cad/hotspot.py. Run: cd cad && python -m pytest -q hotspot_cases.py"""
import math

import build123d as bd
import numpy as np
import pytest

import hotspot as hs


@pytest.fixture(scope="module")
def cube_grid(tmp_path_factory):
    p = tmp_path_factory.mktemp("c") / "cube.stl"
    bd.export_stl(bd.Box(20, 20, 20), str(p))
    return hs.voxelize(str(p), h=0.5)


@pytest.fixture(scope="module")
def cyl_grid(tmp_path_factory):
    p = tmp_path_factory.mktemp("y") / "cyl.stl"
    bd.export_stl(bd.Cylinder(10, 80, rotation=(0, 90, 0)), str(p))
    return hs.voxelize(str(p), h=0.5)


def test_voxel_volume_matches_cube(cube_grid):
    g, h, _ = cube_grid
    assert g.sum() * h ** 3 == pytest.approx(8000, rel=0.03)


def test_inscribed_radius_of_cube_is_half_side(cube_grid):
    r = hs.inscribed_radius(*cube_grid[:2])
    assert r.max() == pytest.approx(10.0, abs=0.5)


def test_inscribed_radius_of_long_cylinder_is_radius_within_one_voxel(cyl_grid):
    g, h, _ = cyl_grid
    assert g.sum() * h ** 3 == pytest.approx(math.pi * 100 * 80, rel=0.03)
    assert hs.inscribed_radius(g, h).max() == pytest.approx(10.0, abs=h + 0.1)


def test_cylinder_radius_error_halves_with_voxel_size(tmp_path):
    p = tmp_path / "c.stl"
    bd.export_stl(bd.Cylinder(10, 30, rotation=(0, 90, 0)), str(p))
    e = [abs(hs.inscribed_radius(*hs.voxelize(str(p), h=h)[:2]).max() - 10.0) for h in (0.5, 0.25)]
    assert e[1] < 0.6 * e[0]


def test_hot_spots_are_local_maxima_sorted_by_radius(cube_grid):
    g, h, org = cube_grid
    spots = hs.hot_spots(g, h, org, min_r=2.0)
    assert spots[0]["r_mm"] == pytest.approx(10.0, abs=0.5)
    assert all(a["r_mm"] >= b["r_mm"] for a, b in zip(spots, spots[1:]))
    c = np.array(spots[0]["xyz_mm"])
    assert np.allclose(c, 0.0, atol=1.0)


def test_neck_radius_is_bottleneck_of_best_path():
    r = np.full((20, 3, 20), 5.0)
    r[10, :, :] = 0.0          # wall between the two halves ...
    r[10, :, 15] = 2.0         # ... with one gap of radius 2
    r[10, :, 3] = 1.0          # and a narrower one
    assert hs.neck_radius(r, (2, 1, 5), (17, 1, 5)) == pytest.approx(2.0, abs=0.02)


@pytest.fixture(scope="module")
def crank(tmp_path_factory):
    import chvorinov
    import fig45
    p = tmp_path_factory.mktemp("k") / "as_cast.stl"
    bd.export_stl(fig45.build(chvorinov.as_cast_params()), str(p))
    return hs.run(str(p))


def test_crankshaft_pin_radius_and_junction_hot_spot(crank):
    import fig45
    pin = fig45.Params().d_pin / 2
    assert crank["region_max_r_mm"]["pin"] == pytest.approx(pin, abs=0.6)
    # largest sphere sits where collar and web meet, larger than the pin alone
    assert crank["spots"][0]["region"] in ("web_left", "web_right", "collar_left", "collar_right")
    assert crank["spots"][0]["r_mm"] > crank["region_max_r_mm"]["pin"]


def test_pin_is_isolated_by_a_web_neck(crank):
    assert crank["pin_web_neck_mm"] < crank["region_max_r_mm"]["pin"] < crank["spots"][0]["r_mm"]
