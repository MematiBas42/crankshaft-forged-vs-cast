"""Mass of a ductile-iron crankshaft made as fatigue-strong as the forged one
by growing only the critical section (crankpin, where Williams & Fatemi 2007
locate the critical fillet and compute S = M c / I on the hollow pin section).

Steps: (1) pin diameter D so the hollow-section modulus grows by the required
stress ratio (oil bore kept); (2) pin-end web width grows by the same amount;
(3) counterweight width re-solved so the first moment of mass about the axis
equals the baseline (same balance state). Fillet radius assumed to scale with
D so K_t is unchanged (beam-theory estimate, not FEA).
Run: python equal_strength.py ../out/equal_strength.json [ratio]
"""
import json
import math
import sys

from scipy.optimize import brentq

import fig45

RHO_IRON = fig45.RHO["ductile_iron"]


def z_hollow(D, d):
    return math.pi * (D ** 4 - d ** 4) / (32 * D)


def required_pin_d(ratio, D0, d):
    z0 = z_hollow(D0, d)
    return brentq(lambda D: z_hollow(D, d) / z0 - ratio, D0 * 0.5, D0 * 2.0, xtol=1e-10)


def _props(p):
    part = fig45.build(p)
    m = part.volume * RHO_IRON * 1e-9
    return m, m * part.center().Z


def grow(ratio, p0=None):
    p0 = p0 or fig45.Params()
    m_base, fm_base = _props(p0)
    D = required_pin_d(ratio, p0.d_pin, p0.d_pin_bore)
    p = fig45.Params()
    p.d_pin = D
    p.w_web_pin = p0.w_web_pin + (D - p0.d_pin)

    def unbalance(w):
        p.w_cw = w
        return _props(p)[1] - fm_base

    p.w_cw = brentq(unbalance, p0.w_cw * 0.8, p0.w_cw * 1.6, xtol=1e-3)
    m, fm = _props(p)
    return {
        "stress_ratio": ratio, "d_pin": D, "w_web_pin": p.w_web_pin, "w_cw": p.w_cw,
        "mass_base_iron_kg": m_base, "mass_iron_kg": m,
        "mass_increase_pct": 100 * (m / m_base - 1),
        "first_moment_base_kgmm": fm_base, "first_moment_kgmm": fm,
    }


if __name__ == "__main__":
    ratio = float(sys.argv[2]) if len(sys.argv) > 2 else json.load(
        open("../out/results.json"))["equal_strength"]["stress_ratio"]
    res = {"component_mle": grow(ratio)}
    r = json.load(open("../out/results.json"))
    res["component_runout_bound"] = grow(r["equal_strength"]["stress_ratio_runout_bound"])
    res["williams_peterson_kf"] = grow(r["equal_strength"]["stress_ratio_williams_kf"])
    if len(sys.argv) > 1:
        json.dump(res, open(sys.argv[1], "w"), indent=1)
    print(json.dumps(res, indent=1))
