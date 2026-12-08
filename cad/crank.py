"""Parametric inline-4 crankshaft (5 main journals, 4 crankpins, 8 webs with
counterweights) built with build123d.

Axis: X = crankshaft axis, origin at the centre of main journal 1.
Units: mm, g/cm^3 for density.

Usage:
    python crank.py --step out.step --json out.json
"""
import argparse
import json
import math
from dataclasses import asdict, dataclass

import build123d as bd

# Densities (g/cm^3). Sources are recorded in calc/inputs.csv.
RHO = {"steel": 7.85, "GJS": 7.10}


@dataclass
class Params:
    stroke: float = 80.0        # mm
    pitch: float = 88.0         # cylinder spacing (bore centre distance)
    d_main: float = 50.0        # main journal diameter
    l_main: float = 22.0        # main journal length
    d_pin: float = 45.0         # crankpin diameter
    l_pin: float = 24.0         # crankpin length
    w_web: float = 60.0         # web width (slot height)
    r_cw: float = 72.0          # counterweight outer radius
    cw_angle: float = 150.0     # counterweight included angle (deg)
    d_pin_bore: float = 0.0     # hollow crankpin bore (0 = solid)
    d_main_bore: float = 0.0    # hollow main journal bore (0 = solid)
    d_nose: float = 30.0        # front nose (timing gear/pulley) diameter
    nose_len: float = 40.0
    d_flange: float = 80.0      # flywheel flange diameter
    flange_t: float = 12.0
    web_scale: float = 1.0      # uniform thickness scale for webs (scenario c)

    @property
    def t_web(self) -> float:
        return (self.pitch - self.l_main - self.l_pin) / 2


PHASE = (0.0, 180.0, 180.0, 0.0)   # crank angle of pins 1..4 (deg)


def pin_centres(p: Params):
    out = []
    for i, a in enumerate(PHASE):
        x = (i + 0.5) * p.pitch
        r = p.stroke / 2
        out.append((x, r * math.sin(math.radians(a)) + 0.0, r * math.cos(math.radians(a))))
    return [(x, round(y, 9), round(z, 9)) for x, y, z in out]


def _web_sketch(p: Params):
    """Web profile in the YZ plane for a pin at +Z: a slot joining main and pin,
    plus a counterweight sector on the opposite side."""
    with bd.BuildSketch(bd.Plane.YZ) as sk:
        with bd.Locations((0, p.stroke / 4)):
            bd.SlotCenterToCenter(p.stroke / 2, p.w_web, rotation=90)
        half = math.radians(p.cw_angle / 2)
        pts = [(0, 0)]
        n = 48
        for k in range(n + 1):
            a = -half + 2 * half * k / n
            pts.append((p.r_cw * math.sin(a), -p.r_cw * math.cos(a)))
        bd.Polygon(*pts, align=None)
    return sk.sketch


def web_profile_area(p: Params) -> float:
    return _web_sketch(p).area


def build(p: Params):
    parts = []
    # main journals
    for k in range(5):
        x0 = k * p.pitch - p.l_main / 2
        parts.append(_cyl(p.d_main, p.l_main, x0, 0, 0, p.d_main_bore))
    # crankpins and webs
    for i, (x, y, z) in enumerate(pin_centres(p)):
        parts.append(_cyl(p.d_pin, p.l_pin, x - p.l_pin / 2, y, z, p.d_pin_bore))
        for side in (-1, 1):
            t = p.t_web * p.web_scale
            x_face = x + side * p.l_pin / 2   # web face touching the pin
            x0 = x_face if side > 0 else x_face - p.t_web
            web = bd.extrude(_web_sketch(p), amount=t)
            if side < 0:
                web = web.moved(bd.Location((p.t_web - t, 0, 0)))
            web = web.moved(bd.Location((x0, 0, 0)))
            if PHASE[i] == 180.0:
                web = web.rotate(bd.Axis.X, 180)
            parts.append(web)
    # nose and flywheel flange
    parts.append(_cyl(p.d_nose, p.nose_len, -p.l_main / 2 - p.nose_len, 0, 0, 0))
    parts.append(_cyl(p.d_flange, p.flange_t, 4 * p.pitch + p.l_main / 2, 0, 0, 0))
    solid = parts[0]
    for s in parts[1:]:
        solid = solid.fuse(s)
    # bores are cut after fusing so webs do not refill them
    for i, (x, y, z) in enumerate(pin_centres(p)):
        if p.d_pin_bore:
            solid = solid.cut(_cyl(p.d_pin_bore, p.l_pin, x - p.l_pin / 2, y, z, 0))
    if p.d_main_bore:
        for k in range(5):
            solid = solid.cut(_cyl(p.d_main_bore, p.l_main, k * p.pitch - p.l_main / 2, 0, 0, 0))
    return solid.clean()


def _cyl(d, length, x0, y, z, bore):
    c = bd.Cylinder(d / 2, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    c = c.rotate(bd.Axis.Y, 90).moved(bd.Location((x0, y, z)))
    return c


def masses(volume_mm3: float) -> dict:
    return {k: volume_mm3 * 1e-3 * rho / 1000.0 for k, rho in RHO.items()}  # kg


def feature_moduli(p: Params) -> dict:
    """Casting moduli M = V/A (mm) of individual features, counting only the
    surface that contacts the mould (Chvorinov). Long cylinders: D/4."""
    web_area = web_profile_area(p)
    pin_disc = math.pi / 4 * p.d_pin**2
    main_disc = math.pi / 4 * p.d_main**2
    web_v = web_area * p.t_web
    # mould contact: two faces minus the discs where journal and pin attach, plus rim
    rim = sum(e.length for e in _web_sketch(p).edges()) * p.t_web
    web_a = 2 * web_area - pin_disc - main_disc + rim
    return {
        "crankpin": p.d_pin / 4,
        "main_journal": p.d_main / 4,
        "web": web_v / web_a,
    }


def inertia_kgm2(part, rho):
    """Mass moment of inertia about the crank axis (X), kg m^2."""
    ixx = part.matrix_of_inertia[0][0]   # mm^5 per unit density
    return ixx * rho * 1e-3 * 1e-3 * 1e-6


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step")
    ap.add_argument("--stl")
    ap.add_argument("--json")
    a = ap.parse_args()
    p = Params()
    part = build(p)
    res = {"params": asdict(p) | {"t_web": p.t_web}, "volume_mm3": part.volume,
           "area_mm2": part.area, "mass_kg": masses(part.volume),
           "Ixx_kgm2": {k: inertia_kgm2(part, r) for k, r in RHO.items()},
           "moduli_mm": feature_moduli(p)}
    if a.step:
        bd.export_step(part, a.step)
    if a.stl:
        bd.export_stl(part, a.stl)
    if a.json:
        with open(a.json, "w") as f:
            json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
