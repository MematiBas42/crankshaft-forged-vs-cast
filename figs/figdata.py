"""Data behind the report figures. Every series comes from calc/inputs.csv,
calc/williams_table31.csv or the calculation modules; nothing is typed in here."""
import csv
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "calc"), os.path.join(ROOT, "cad")]

import component_sn as csn  # noqa: E402
import decision  # noqa: E402
import programmes  # noqa: E402
import fatigue as f  # noqa: E402
import kf_fit  # noqa: E402
import scenarios  # noqa: E402
from inputs import load  # noqa: E402

COST_PARTS = ("materials", "tooling", "labor", "capital", "maintenance", "other")


def load_inputs():
    return load()


def table31():
    with open(os.path.join(ROOT, "calc", "williams_table31.csv")) as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["Ma_Nm"] = float(r["Ma_Nm"])
        r["Nf"] = float(r["Nf_crack_initiation"])
        r["runout"] = r["runout"] == "1"
    return rows


def kf_cast_fit(I):
    return decision.kf_cast(I)


def kf_forged_fit(I):
    return kf_fit.calibrated(I)["forged"]


def moment_curve(I, route, N, Kf):
    """Moment amplitude the real part carries for life N: notched S-N +
    modified Goodman stress, converted with the stress-per-moment of the
    part at the critical fillet (Williams Tables 4.5/4.6, 630 N m)."""
    sfx = "forged" if route == "forged" else "cast"
    sa = np.array([f.allowable_Sa(n, I[f"sf_{sfx}"], I[f"b_{sfx}"], Kf, I[f"Su_{sfx}"], I["R_ratio"])
                   for n in np.atleast_1d(N)])
    return sa * 630.0 / I[f"Sa_630_{sfx}"]


def component_line(route, N):
    """Moment amplitude on the censored component S-N line of one route."""
    fit = csn.fit_line(csn.load_tests(route))
    return fit["M_1e6_Nm"] * (np.atleast_1d(N) / 1e6) ** (1 / fit["k"])


_SHORT = {"williams_unrolled": "Williams & Fatemi 2007\nboth unrolled",
          "chatterley_rolled_iron": "Chatterley & Murrell 1998\nsteel vs rolled iron",
          "pichard_rolled_9kN": "Pichard et al. 1993\nboth rolled (9 kN steel)",
          "pichard_rolled_12kN": "Pichard et al. 1993\nboth rolled (12 kN steel)",
          "pichard_nitrided": "Pichard et al. 1993\nboth nitrided (1042 steel)",
          "pichard_nitrided_35MV7": "Pichard et al. 1993\nboth nitrided (35MV7 steel)",
          "cevik_unrolled": "Çevik 2012\nboth unrolled",
          "cevik_rolled": "Çevik 2012\nboth rolled"}


def programme_xlim(rows, pad=0.2):
    """x range of Figure 5 that leaves room for the value labels on both sides."""
    rs = [r["ratio"] for r in rows]
    return (min(0.6, min(rs) - pad), max(1.8, max(rs) + pad))


def programme_ratios(I):
    return [{**p, "label": _SHORT[p["id"]]} for p in programmes.run(I)["pairs"]]


def hotspot_section(path=os.path.join(ROOT, "out", "hotspot_section.npz")):
    d = np.load(path)
    return {"r": d["r"], "x0": float(d["x0"]), "z0": float(d["z0"]), "h": float(d["h"])}


def hotspot_summary(path=os.path.join(ROOT, "out", "hotspot.json")):
    return json.load(open(path))


def cost_stack():
    res = scenarios.run(load())["cost"]
    return {"components": res["components"], "total": res["total"],
            "index": res["index_forged_100"], "notes": res["source_inconsistencies"]}


def energy_per_part(I):
    import energy
    return energy.per_part(I)


def modulus_profile(path=os.path.join(ROOT, "out", "chvorinov.json")):
    import chvorinov
    b = chvorinov.bounds(chvorinov.as_cast_params())
    reg = json.load(open(path))["regions"]
    return [{"region": k, "x0": b[k][0], "x1": b[k][1], "M_mm": reg[k]["M_mm"]} for k in b]


def _weights(keys, key, x, exclude):
    others = [k for k in keys if k != key and k not in exclude]
    w = {k: 0.0 for k in keys}
    w[key] = x
    for k in others:
        w[k] = (1 - x) / len(others)
    return w


def decision_curves(I, wgrid, exclude=(), key="fatigue_moment_Nm", e_forged=None, e_cast=None):
    C = decision.criteria(I, e_forged, e_cast)
    s = decision.normalise(C)
    out = {r: np.empty(len(wgrid)) for r in decision.ROUTES}
    for i, x in enumerate(wgrid):
        t = decision.total(s, _weights(list(C), key, x, exclude))
        for r in decision.ROUTES:
            out[r][i] = t[r]
    return out


def decision_crossover(I, exclude=(), e_forged=None, e_cast=None):
    return decision.crossover_weight(decision.criteria(I, e_forged, e_cast),
                                     "fatigue_moment_Nm", exclude=exclude)
