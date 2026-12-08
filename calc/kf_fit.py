"""Calibrate the fatigue notch factor K_f of each crankshaft to its own
component tests (Williams & Fatemi 2007, Table 3.1, crack-initiation lives,
run-outs excluded) by least squares on log N, with a bootstrap 95 % interval.
The forged fit is the method check (Williams: K_f = 3.78 from FEA + Peterson);
the cast fit replaces the 2.93 / 1.42 bracket with one test-based value.
Run: python kf_fit.py ../out/kf_fit.json
"""
import csv
import json
import os
import sys

import numpy as np
from scipy.optimize import minimize_scalar

import fatigue as f
from inputs import load

HERE = os.path.dirname(os.path.abspath(__file__))


def failures(route):
    with open(os.path.join(HERE, "williams_table31.csv")) as fh:
        return [{"Ma_Nm": float(r["Ma_Nm"]), "Nf": float(r["Nf_crack_initiation"])}
                for r in csv.DictReader(fh) if r["route"] == route and r["runout"] == "0"]


def _sse(kf, I, sfx, data):
    e = 0.0
    for r in data:
        sa = r["Ma_Nm"] * I[f"Sa_630_{sfx}"] / 630.0
        n = f.life_notched_goodman(sa, I[f"sf_{sfx}"], I[f"b_{sfx}"], kf, I[f"Su_{sfx}"], I["R_ratio"])
        e += (np.log10(max(n, 1.0)) - np.log10(r["Nf"])) ** 2
    return e


def fit_kf(I, route, data=None, n_boot=0, seed=0):
    sfx = "forged" if route == "forged" else "cast"
    data = data if data is not None else failures(route)
    res = minimize_scalar(_sse, bounds=(1.0, 8.0), method="bounded", args=(I, sfx, data),
                          options={"xatol": 1e-8})
    out = {"Kf": float(res.x), "rms_log10N": float(np.sqrt(res.fun / len(data))), "n": len(data)}
    if n_boot:
        rng = np.random.default_rng(seed)
        ks = []
        for _ in range(n_boot):
            d = [data[i] for i in rng.integers(0, len(data), len(data))]
            ks.append(minimize_scalar(_sse, bounds=(1.0, 8.0), method="bounded",
                                      args=(I, sfx, d)).x)
        out["ci95"] = [float(np.percentile(ks, 2.5)), float(np.percentile(ks, 97.5))]
    return out


_CAL = {}


def calibrated(I):
    """Point estimates of K_f fitted to the component tests, both routes (cached)."""
    if id(I) not in _CAL:
        _CAL[id(I)] = {r: fit_kf(I, r)["Kf"] for r in ("forged", "cast")}
    return _CAL[id(I)]


def run(I, n_boot=2000):
    fo = fit_kf(I, "forged", n_boot=n_boot, seed=1)
    ca = fit_kf(I, "cast", n_boot=n_boot, seed=2)
    q = (ca["Kf"] - 1) / (I["Kt_cast"] - 1)
    return {"forged": fo, "cast": ca, "q_cast_fit": q,
            "Kf_cast_same_geometry_fit": 1 + q * (I["Kt_forged"] - 1),
            "williams_Kf": {"forged": I["Kf_forged"], "cast_high": I["Kf_cast_high"],
                            "cast_low": I["Kf_cast_low"]}}


if __name__ == "__main__":
    r = run(load())
    if len(sys.argv) > 1:
        json.dump(r, open(sys.argv[1], "w"), indent=1)
    print(json.dumps(r, indent=1))
