"""Forged vs cast comparison without opinion weights.

Toughness is treated as a non-compensatory screen: where impact or overload
governs the design, the 12x Charpy gap decides and no weighting applies.
Elsewhere four compensatory criteria are scored (benefit/cost ratio
normalisation) and reported as (1) the fatigue weight at which the ranking
flips and (2) the share of uniformly random weight vectors (Dirichlet,
alpha = 1) each route wins, with process energies sampled from their
harmonised ranges (energy.py).
Run: python decision.py ../out/decision.json
"""
import json
import sys

import numpy as np

import energy
import component_sn as csn
import kf_fit
from inputs import load

ROUTES = ("forged", "cast")
BENEFIT = {"fatigue_moment_Nm": True, "charpy_J": True, "mass_kg": False,
           "cost_index": False, "energy_MJ": False}
SCREEN = ("charpy_J",)
_KF_CAST = {}


def kf_cast(I):
    """Cast K_f calibrated to the Williams component tests (cached)."""
    return kf_fit.calibrated(I)["cast"]


_CAP = {}


def _cap(I, route):
    if route not in _CAP:
        _CAP[route] = csn.fit_line(csn.load_tests(route))["M_1e6_Nm"]
    return _CAP[route]


def criteria(I, e_forged=None, e_cast=None) -> dict:
    # moment capacity at 1e6 cycles of each real part, censored fit of the component tests
    m_f = _cap(I, "forged")
    m_c = _cap(I, "cast")
    E = energy.per_part(I)
    ef = e_forged if e_forged is not None else 0.5 * (E["forged"]["lo"] + E["forged"]["hi"])
    ec = e_cast if e_cast is not None else 0.5 * (E["cast"]["lo"] + E["cast"]["hi"])
    return {
        "fatigue_moment_Nm": {"forged": m_f, "cast": m_c},
        "charpy_J": {"forged": I["CVN26_forged_LT"], "cast": I["CVN26_cast"]},
        "mass_kg": {"forged": I["m_weighed_forged"], "cast": I["m_weighed_cast"]},
        "cost_index": {"forged": 100.0, "cast": 100 * I["cost_total_cast"] / I["cost_total_forged"]},
        "energy_MJ": {"forged": ef, "cast": ec},
    }


def normalise(C) -> dict:
    s = {}
    for k, v in C.items():
        if BENEFIT[k]:
            m = max(v.values())
            s[k] = {r: v[r] / m for r in ROUTES}
        else:
            m = min(v.values())
            s[k] = {r: m / v[r] for r in ROUTES}
    return s


def total(s, w) -> dict:
    return {r: sum(w[k] * s[k][r] for k in s) for r in ROUTES}


def crossover_weight(C, key, exclude=()) -> float:
    """Weight on `key` at which forged and cast tie, remaining weight split
    equally over the other criteria not in `exclude`. A value outside [0, 1]
    means no tie is possible (one route dominates)."""
    s = normalise(C)
    others = [k for k in C if k != key and k not in exclude]
    d_key = s[key]["forged"] - s[key]["cast"]
    d_oth = np.mean([s[k]["forged"] - s[k]["cast"] for k in others])
    return float(d_oth / (d_oth - d_key))


def win_fraction(C, n=20000, seed=0) -> dict:
    rng = np.random.default_rng(seed)
    keys = list(C)
    W = rng.dirichlet(np.ones(len(keys)), size=n)
    s = normalise(C)
    wins = 0
    for w in W:
        t = total(s, dict(zip(keys, w)))
        wins += t["forged"] > t["cast"]
    return {"forged": wins / n, "cast": 1 - wins / n}


def win_fraction_sampled(I, ef_range, ec_range, exclude=SCREEN, n=20000, seed=0) -> dict:
    """Random weights and process energies ~ U(range) for each route."""
    rng = np.random.default_rng(seed)
    keys = [k for k in BENEFIT if k not in exclude]
    W = rng.dirichlet(np.ones(len(keys)), size=n)
    EF = rng.uniform(*ef_range, size=n)
    EC = rng.uniform(*ec_range, size=n)
    wins = 0
    for i in range(n):
        C = {k: v for k, v in criteria(I, EF[i], EC[i]).items() if k in keys}
        t = total(normalise(C), dict(zip(keys, W[i])))
        wins += t["forged"] > t["cast"]
    return {"forged": wins / n, "cast": 1 - wins / n}


def run(I) -> dict:
    C = criteria(I)
    E = energy.per_part(I)
    rng = ((E["forged"]["lo"], E["forged"]["hi"]), (E["cast"]["lo"], E["cast"]["hi"]))
    four = {k: v for k, v in C.items() if k not in SCREEN}
    three = {k: v for k, v in four.items() if k != "energy_MJ"}
    bound = {**four, "fatigue_moment_Nm": {"forged": I["M_1e6_ratio_test"], "cast": 1.0}}
    return {
        "criteria": C,
        "scores": normalise(C),
        "screen": {"charpy_ratio_forged_over_cast": C["charpy_J"]["forged"] / C["charpy_J"]["cast"],
                   "rule": "impact/overload-governed design -> forged; otherwise four-criteria analysis"},
        "four_criteria_equal_weights_total": total(normalise(four), {k: 0.25 for k in four}),
        "win_fraction_four_criteria": win_fraction_sampled(I, *rng),
        "fatigue_crossover_four_criteria": crossover_weight(C, "fatigue_moment_Nm", exclude=SCREEN),
        # Williams' conservative ratio 431/316 = 1.36 (p. 88; forged run-out moment over cast strength)
        "fatigue_crossover_four_criteria_williams_bound": crossover_weight(bound, "fatigue_moment_Nm"),
        "win_fraction_three_criteria_no_energy": win_fraction(three),
        "fatigue_crossover_three_criteria_no_energy": crossover_weight(three, "fatigue_moment_Nm"),
        "win_fraction_five_criteria_compensatory": win_fraction(C),
        "energy_ranges_MJ": {"forged": rng[0], "cast": rng[1]},
    }


if __name__ == "__main__":
    res = run(load())
    if len(sys.argv) > 1:
        json.dump(res, open(sys.argv[1], "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "scores"}, indent=1))
