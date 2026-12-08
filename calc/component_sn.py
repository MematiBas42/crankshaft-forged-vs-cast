"""Component S-N lines fitted directly to the Williams & Fatemi (2007) crankshaft
tests (Table 3.1, crack initiation, R = -0.2), with run-outs as right-censored
observations (maximum likelihood, normal scatter in log10 N):

    log10 N = 6 + k (log10 M - log10 M6)

M6 is the moment amplitude at 1e6 cycles; its 95 % interval comes from the
profile likelihood (drop of chi2(1, 0.95)/2 = 1.92). The same censored
likelihood is used for the notched-Basquin model of fatigue.py (K_f and sigma
free) so a likelihood-ratio test can check that model form against the data.
Run: python component_sn.py ../out/component_sn.json
"""
import csv
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.stats import chi2, norm

import fatigue as f
from inputs import load

HERE = os.path.dirname(os.path.abspath(__file__))
DROP95 = chi2.ppf(0.95, 1) / 2


def load_tests(route):
    with open(os.path.join(HERE, "williams_table31.csv")) as fh:
        return [{"Ma_Nm": float(r["Ma_Nm"]), "N": float(r["Nf_crack_initiation"]),
                 "runout": r["runout"] == "1"} for r in csv.DictReader(fh) if r["route"] == route]


def point_nll(z, runout, sigma):
    """Negative log-likelihood of one test; z = (log10 N - prediction) / sigma."""
    return -norm.logsf(z) if runout else -(norm.logpdf(z) - math.log(sigma))


def _nll(pred, data, sigma):
    return sum(point_nll((math.log10(r["N"]) - p) / sigma, r["runout"], sigma)
               for r, p in zip(data, pred))


def _line_nll(lm6, k, ls, data):
    pred = [6 + k * (math.log10(r["Ma_Nm"]) - lm6) for r in data]
    return _nll(pred, data, math.exp(ls))


def _start(data):
    x = np.log10([r["Ma_Nm"] for r in data])
    y = np.log10([r["N"] for r in data])
    k, a = np.polyfit(x, y, 1)
    s = max(float(np.std(y - (a + k * x))), 0.05)
    return [(6 - a) / k, k, math.log(s)]


def _profile(lm6, data, k0, ls0):
    r = minimize(lambda p: _line_nll(lm6, p[0], p[1], data), [k0, ls0], method="Nelder-Mead",
                 options={"xatol": 1e-9, "fatol": 1e-11, "maxiter": 20000})
    return r.fun


def fit_line(data, ci=False):
    r = minimize(lambda p: _line_nll(*p, data), _start(data), method="Nelder-Mead",
                 options={"xatol": 1e-10, "fatol": 1e-12, "maxiter": 40000})
    lm6, k, ls = r.x
    out = {"M_1e6_Nm": 10 ** lm6, "k": float(k), "sigma_log10N": math.exp(ls),
           "nll": float(r.fun), "n": len(data), "n_runout": sum(d["runout"] for d in data),
           "M_1e7_Nm": 10 ** (lm6 + 1 / k)}
    if ci:
        g = lambda x: _profile(x, data, k, ls) - r.fun - DROP95  # noqa: E731
        lo = brentq(g, lm6 - 0.5, lm6)
        hi = brentq(g, lm6, lm6 + 0.5) if g(lm6 + 0.5) > 0 else math.inf
        out["M_1e6_ci95"] = [10 ** lo, 10 ** hi if hi != math.inf else math.inf]
    return out


def fit_notched(I, route):
    """Censored ML fit of the notched-Basquin + Goodman model (K_f and sigma free)."""
    sfx = "forged" if route == "forged" else "cast"
    data = load_tests(route)

    def pred(kf):
        return [math.log10(max(f.life_notched_goodman(
            r["Ma_Nm"] * I[f"Sa_630_{sfx}"] / 630, I[f"sf_{sfx}"], I[f"b_{sfx}"], kf,
            I[f"Su_{sfx}"], I["R_ratio"]), 1.0)) for r in data]

    def prof(kf):
        p = pred(kf)
        return minimize_scalar(lambda ls: _nll(p, data, math.exp(ls)), bounds=(-6, 1),
                               method="bounded").fun

    res = minimize_scalar(prof, bounds=(1.0, 8.0), method="bounded", options={"xatol": 1e-8})
    return {"Kf": float(res.x), "nll": float(res.fun)}


def lr_p(nll_restricted, nll_full, df=1):
    return float(chi2.sf(2 * (nll_restricted - nll_full), df))


def same_geometry_ratio(I, m_forged, m_cast, kf_cast):
    """Forged/iron ratio of allowable nominal stress if the iron had the forged
    geometry: tested capacities converted to nominal stress, the iron value moved
    from K_t,cast to K_t,forged with the fitted notch sensitivity q."""
    q = (kf_cast - 1) / (I["Kt_cast"] - 1)
    kf_same = 1 + q * (I["Kt_forged"] - 1)
    s_forged = m_forged * I["Sa_630_forged"] / 630
    s_iron = m_cast * I["Sa_630_cast"] / 630 * kf_cast / kf_same
    return s_forged / s_iron


def run(I):
    import kf_fit
    out = {}
    kls = kf_fit.calibrated(I)["forged"]
    ro = [d for d in load_tests("forged") if d["runout"]]
    ls_at_ro = [{"Ma_Nm": d["Ma_Nm"], "survived": d["N"], "predicted": f.life_notched_goodman(
        d["Ma_Nm"] * I["Sa_630_forged"] / 630, I["sf_forged"], I["b_forged"], kls, I["Su_forged"],
        I["R_ratio"])} for d in ro]
    for route in ("forged", "cast"):
        line = fit_line(load_tests(route), ci=True)
        notch = fit_notched(I, route)
        out[route] = {"line": line, "notched": notch,
                      "lr_p_notched_vs_line": lr_p(notch["nll"], line["nll"]),
                      # models are not nested (Goodman curve vs straight log-log line): AIC, k = 2 vs 3
                      "dAIC_notched_minus_line": 2 * (notch["nll"] - line["nll"]) + 2 * (2 - 3)}
    out["forged"]["ls_model_at_runouts"] = ls_at_ro
    mf, mc = out["forged"]["line"]["M_1e6_Nm"], out["cast"]["line"]["M_1e6_Nm"]
    kc = out["cast"]["notched"]["Kf"]
    runout_floor = 431.0  # forged run-outs at 431 N-m beyond 2e6 cycles
    out["ratio_1e6"] = {"mle": mf / mc, "runout_bound": runout_floor / mc,
                        "williams_bound": runout_floor / 316.0}
    out["same_geometry_stress_ratio"] = {
        "mle": same_geometry_ratio(I, mf, mc, kc),
        "runout_bound": same_geometry_ratio(I, runout_floor, mc, kc)}
    return out


if __name__ == "__main__":
    r = run(load())
    if len(sys.argv) > 1:
        json.dump(r, open(sys.argv[1], "w"), indent=1)
    print(json.dumps(r, indent=1))
