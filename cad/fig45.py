"""Single-cylinder forged steel crankshaft modelled from the dimensioned
drawing in Montazersadgh & Fatemi (2007), Report II, Fig. 4.5 (PDF p. 118),
cross-checked against the weighed mass (3.80 kg, p. 77) and the measured
densities in Table 4.1 (7833 / 7197 kg/m^3).

Adapted from: Montazersadgh, F. H., & Fatemi, A. (2007). Stress analysis and
optimization of crankshafts subject to dynamic loading (Final project report to
the Forging Industry Educational Research Foundation and American Iron and Steel
Institute). The University of Toledo, Report II, Fig. 4.5. The dimensions are
facts read from that figure; the model, code and renderings here are new work and
the original figure is not reproduced.

Axis: X = crankshaft axis, x = 0 at the free end of the PTO shaft; crankpin at +Z.
Units: mm. Every Params default is a drawing dimension unless commented
"scaled" (read from the drawing at its measured 2.99 px/mm scale) or
"mean" (average of two drawn values, as Report II did for the drafted webs).

Usage: python fig45.py --step ../out/fig45.step --stl ../out/fig45.stl --json ../out/fig45.json
"""
import argparse
import json
import math
from dataclasses import asdict, dataclass, field

import build123d as bd

# kg/m^3 -> multiply volume in mm^3 by RHO * 1e-9 for kg (Report II, Table 4.1)
RHO = {"forged_steel": 7833.0, "ductile_iron": 7197.0}


@dataclass
class Params:
    # PTO (left) end
    d_pto: float = 25.40
    l_pto: float = 80.01
    d_ctr_bore: float = 8.64        # threaded centre hole at the PTO end
    l_ctr_bore: float = 34.29
    # main journal and thrust collars
    d_main: float = 34.93
    l_main_l: float = 73.66
    d_collar: float = 53.98
    l_collar_l: float = 12.07
    l_collar_r: float = 12.83
    # crank throw
    crank_r: float = 36.98           # Table 3.2 gives 37 mm
    d_pin: float = 36.96
    l_pin: float = 34.355            # mean of 32.13 (at pin) and 36.58 (at counterweight)
    t_web: float = 22.82             # scaled: (104.9 - 12.07 - 12.83 - 34.355) / 2
    w_web_pin: float = 50.80         # pin-end web width, end radius 25.40
    w_cw: float = 65.53              # counterweight width
    r_cw: float = 58.65              # counterweight outer radius about main axis
    d_pin_bore: float = 18.29        # blind bore in pin, from right web face
    l_pin_bore: float = 60.96
    # outer-face taper of the pin-end web (side view silhouette, scaled):
    # removed thickness = slope * (z - z0) for z > z0, per web (left, right)
    taper_z0: tuple = (24.0, 29.7)
    taper_slope: tuple = (0.52, 0.60)
    # side slots in the counterweight flanks (end view dashed, side view U), scaled
    slot_z: tuple = (-32.0, 5.9)     # bottom from the 12.14 step line, top from end view
    slot_depth: float = 6.7          # into each flank from y = +/- w_cw/2
    slot_wall: float = 5.5           # outer wall left on the web's outer face; open to the inner face
    # thinner bottom of the left counterweight below z = -47.0 (side view), scaled
    foot_z: float = -47.0
    foot_t_left: float = 16.5
    # right-hand (flywheel/magneto) end: (diameter, length) steps then taper
    right_steps: list = field(default_factory=lambda: [(34.93, 18.80), (32.00, 12.19), (27.94, 6.73)])
    taper_d0: float = 27.94
    taper_d1: float = 22.35
    l_taper: float = 29.08
    tail_steps: list = field(default_factory=lambda: [(17.27, 23.88), (12.19, 3.81)])

    def __post_init__(self):
        # keep right_steps + taper + tail as the drawn 94.49 mm chain
        self.right_steps = list(self.right_steps)
        self.tail_steps = list(self.tail_steps)


def cylinder_modulus(d: float, length: float) -> float:
    """Chvorinov modulus V/A of a closed cylinder (mm)."""
    v = math.pi / 4 * d * d * length
    a = math.pi * d * length + 2 * math.pi / 4 * d * d
    return v / a


def _cyl(d, length, x0, z=0.0):
    return bd.Pos(x0, 0, z) * bd.Rot(0, 90, 0) * bd.Cylinder(
        d / 2, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def _web(p: Params, x0: float):
    """Web: pin-end slot (width w_web_pin, round end at the pin) plus a
    counterweight block of width w_cw clipped by R r_cw about the main axis."""
    return bd.Pos(x0, 0, 0) * bd.extrude(bd.Plane.YZ * web_face(p), amount=p.t_web)


def web_face(p: Params):
    """2-D web profile in local XY (local x -> global Y, local y -> global Z)."""
    upper = bd.Pos(0, p.crank_r / 2) * bd.Rectangle(p.w_web_pin, p.crank_r)
    upper = upper + bd.Pos(0, p.crank_r) * bd.Circle(p.w_web_pin / 2)
    cw = (bd.Pos(0, -p.r_cw / 2) * bd.Rectangle(p.w_cw, p.r_cw)) & bd.Circle(p.r_cw)
    return upper + cw


def stations(p: Params) -> dict:
    x = {}
    x["main_l"] = p.l_pto
    x["collar_l"] = x["main_l"] + p.l_main_l
    x["web_l"] = x["collar_l"] + p.l_collar_l
    x["pin"] = x["web_l"] + p.t_web
    x["web_r"] = x["pin"] + p.l_pin
    x["collar_r"] = x["web_r"] + p.t_web
    x["right"] = x["collar_r"] + p.l_collar_r
    return x


def build(p: Params):
    s = stations(p)
    solids = [
        _cyl(p.d_pto, p.l_pto, 0.0),
        _cyl(p.d_main, p.l_main_l, s["main_l"]),
        _cyl(p.d_collar, p.l_collar_l, s["collar_l"]),
        _web(p, s["web_l"]),
        _cyl(p.d_pin, p.l_pin + 2, s["pin"] - 1, z=p.crank_r),
        _web(p, s["web_r"]),
        _cyl(p.d_collar, p.l_collar_r, s["collar_r"]),
    ]
    x = s["right"]
    for d, length in p.right_steps:
        solids.append(_cyl(d, length, x))
        x += length
    taper = bd.Pos(x, 0, 0) * bd.Rot(0, 90, 0) * bd.Cone(
        p.taper_d0 / 2, p.taper_d1 / 2, p.l_taper,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    solids.append(taper)
    x += p.l_taper
    for d, length in p.tail_steps:
        solids.append(_cyl(d, length, x))
        x += length
    part = solids[0]
    for sld in solids[1:]:
        part = part.fuse(sld)
    # cuts after fusing
    if p.d_ctr_bore > 0:
        part = part.cut(_cyl(p.d_ctr_bore, p.l_ctr_bore, -0.001))
    if p.d_pin_bore > 0:
        x_end = s["collar_r"]
        part = part.cut(_cyl(p.d_pin_bore, p.l_pin_bore, x_end - p.l_pin_bore, z=p.crank_r))
    for (x_face, sign), z0, k in zip(((s["web_l"], 1), (s["collar_r"], -1)), p.taper_z0, p.taper_slope):
        if k > 0:
            part = part.cut(_taper_cutter(x_face, sign, z0, k, p))
    webs = ((s["web_l"], 1), (s["collar_r"], -1))
    if p.slot_depth > 0:
        for x_face, sign in webs:
            for sy in (1, -1):
                part = part.cut(_box(x_face + sign * p.slot_wall, x_face + sign * (p.t_web + 1),
                                     sy * (p.w_cw / 2 - p.slot_depth), sy * (p.w_cw / 2 + 1),
                                     p.slot_z[0], p.slot_z[1]))
    if p.foot_t_left < p.t_web:
        x_face = s["web_l"]
        part = part.cut(_box(x_face - 1, x_face + p.t_web - p.foot_t_left,
                             -p.w_cw, p.w_cw, -p.r_cw - 5, p.foot_z))
    return part.clean()


def _box(x0, x1, y0, y1, z0, z1):
    lo = (min(x0, x1), min(y0, y1), min(z0, z1))
    hi = (max(x0, x1), max(y0, y1), max(z0, z1))
    return bd.Pos(*lo) * bd.Box(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2],
                                align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN))


def _taper_cutter(x_face, sign, z0, k, p: Params):
    """Prism removing the outer-face wedge of a web above z0 (XZ profile, extruded in Y)."""
    z_top = p.crank_r + p.w_web_pin / 2 + 5
    dz = z_top - z0
    pts = [(x_face - sign * 1.0, z0), (x_face, z0), (x_face + sign * k * dz, z_top), (x_face - sign * 1.0, z_top)]
    face = bd.Plane.XZ * bd.Polygon(*[(x, z) for x, z in pts], align=None)
    return bd.extrude(face, amount=p.w_cw, both=True)


def summary(p: Params, part) -> dict:
    v = part.volume
    c = part.center()
    out = {
        "params": asdict(p),
        "volume_mm3": v,
        "area_mm2": part.area,
        "overall_length_mm": part.bounding_box().size.X,
        "cg_mm": [c.X, c.Y, c.Z],
        "mass_kg": {k: v * r * 1e-9 for k, r in RHO.items()},
        "weighed_kg": {"forged_steel": 3.80, "ductile_iron_cast_design": 3.58},
        "modulus_mm": {
            "pin": cylinder_modulus(p.d_pin, p.l_pin),
            "main": cylinder_modulus(p.d_main, p.l_main_l),
            "collar": cylinder_modulus(p.d_collar, p.l_collar_l),
            "web_plate": p.t_web / 2,
        },
    }
    out["mass_error_pct"] = 100 * (out["mass_kg"]["forged_steel"] - 3.80) / 3.80
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--step")
    ap.add_argument("--stl")
    ap.add_argument("--json")
    a = ap.parse_args()
    p = Params()
    part = build(p)
    res = summary(p, part)
    if a.step:
        bd.export_step(part, a.step)
    if a.stl:
        bd.export_stl(part, a.stl)
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("volume_mm3", "mass_kg", "mass_error_pct", "cg_mm", "overall_length_mm")}, indent=1))
