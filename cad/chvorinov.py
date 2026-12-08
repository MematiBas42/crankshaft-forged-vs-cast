"""Regional casting modulus M = V / A_cooling of the Fig 4.5 crankshaft geometry.

Chvorinov's rule t_s = c * M^2 (Weber et al., 2023): the mould constant c
depends on alloy, mould and pouring temperature, so only time *ratios*
between regions of one casting are reported (c cancels).

A region is the slab x0 < x < x1 of the part. Its cooling area is the slab's
surface minus the two planar cut faces, which are internal interfaces with the
neighbouring regions, not mould contact.
Run: python chvorinov.py ../out/chvorinov.json
"""
import json
import sys

import build123d as bd

import fig45

EPS = 0.01  # mm offset so a cut plane never coincides with a real face


def _slab(x0, x1, big=500.0):
    return bd.Pos(x0, -big / 2, -big / 2) * bd.Box(
        x1 - x0, big, big, align=(bd.Align.MIN,) * 3)


def slab_modulus(part, x0, x1) -> dict:
    sl = part & _slab(x0, x1)
    solids = sl.solids() if hasattr(sl, "solids") else [sl]
    vol = sum(s.volume for s in solids)
    area = cut = 0.0
    for s in solids:
        for f in s.faces():
            a = f.area
            area += a
            if f.geom_type == bd.GeomType.PLANE:
                c = f.center()
                n = f.normal_at(c)
                if abs(abs(n.X) - 1) < 1e-6 and min(abs(c.X - x0), abs(c.X - x1)) < 1e-6:
                    cut += a
    a_cool = area - cut
    return {"x0": x0, "x1": x1, "V_mm3": vol, "A_cool_mm2": a_cool, "A_cut_mm2": cut,
            "M_mm": vol / a_cool}


def bounds(p: fig45.Params) -> dict:
    s = fig45.stations(p)
    end = p.l_pto + p.l_main_l + p.l_collar_l + 2 * p.t_web + p.l_pin + p.l_collar_r \
        + sum(l for _, l in p.right_steps) + p.l_taper + sum(l for _, l in p.tail_steps)
    return {
        "pto_end": (0.0, s["main_l"]),
        "main_journal": (s["main_l"], s["collar_l"]),
        "collar_left": (s["collar_l"], s["web_l"]),
        "web_left": (s["web_l"], s["pin"]),
        "pin": (s["pin"], s["web_r"]),
        "web_right": (s["web_r"], s["collar_r"]),
        "collar_right": (s["collar_r"], s["right"]),
        "right_shaft": (s["right"], end),
    }


def section_area(part, x, h=1e-3) -> float:
    """Cross-section area at x from a thin slab volume."""
    return (part & _slab(x, x + h)).volume / h


def regions(p: fig45.Params, part) -> dict:
    """Slabs are trimmed by EPS at internal boundaries so the cut planes never
    touch real faces; a real planar face lying on a boundary (step in cross
    section, e.g. the web face around a journal) is the section difference and
    belongs to the region with the larger section."""
    b = bounds(p)
    keys = list(b)
    out = {}
    for i, k in enumerate(keys):
        x0, x1 = b[k]
        lo = x0 - 1 if i == 0 else x0 + EPS
        hi = x1 + 1 if i == len(keys) - 1 else x1 - EPS
        out[k] = slab_modulus(part, lo, hi)
        out[k]["A_step_mm2"] = 0.0
    for k0, k1 in zip(keys, keys[1:]):
        xb = b[k0][1]
        s0, s1 = section_area(part, xb - 2 * EPS), section_area(part, xb + EPS)
        owner = k0 if s0 >= s1 else k1
        out[owner]["A_step_mm2"] += abs(s0 - s1)
    for r in out.values():
        r["A_cool_mm2"] += r["A_step_mm2"]
        r["M_mm"] = r["V_mm3"] / r["A_cool_mm2"]
    return out


def relative_times(reg: dict, ref: str) -> dict:
    m0 = reg[ref]["M_mm"]
    return {k: (r["M_mm"] / m0) ** 2 for k, r in reg.items()}


def hot_spot(reg: dict) -> str:
    return max(reg, key=lambda k: reg[k]["M_mm"])


def as_cast_params() -> fig45.Params:
    """Casting envelope: drilled centre and crankpin bores are machined after
    casting, so they are filled in (no core)."""
    p = fig45.Params()
    p.d_ctr_bore = 0.0
    p.d_pin_bore = 0.0
    return p


def run(p=None) -> dict:
    p = p or as_cast_params()
    part = fig45.build(p)
    reg = regions(p, part)
    return {
        "regions": reg,
        "whole_part_M_mm": part.volume / part.area,
        "hot_spot": hot_spot(reg),
        "t_rel_to_pin": relative_times(reg, "pin"),
        "note": "as-cast envelope of the forged geometry (bores filled); ratios only, c cancels",
    }


if __name__ == "__main__":
    res = run()
    if len(sys.argv) > 1:
        json.dump(res, open(sys.argv[1], "w"), indent=1)
    for k, r in res["regions"].items():
        print(f"{k:14s} V={r['V_mm3']:10.0f}  A={r['A_cool_mm2']:9.0f}  M={r['M_mm']:6.2f} mm"
              f"  t/t_pin={res['t_rel_to_pin'][k]:5.2f}")
    print("hot spot:", res["hot_spot"], " whole-part M:", round(res["whole_part_M_mm"], 2))
