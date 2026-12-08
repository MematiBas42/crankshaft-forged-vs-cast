"""Service safety factor of the two Toledo crankshafts in their own engine.

Service stress: dynamic FEA of Montazersadgh & Fatemi (2007, pp. 84, 89),
maximum signed von Mises stress at the critical crankpin fillet (location 2)
at the critical speed of 2000 rpm, with the stress ratio R at that location.
The value is local (fillet mesh converged, p. 79), so it is converted to an
equivalent test moment with the local stress per unit moment of the Williams
test set-up, K_t x S_nom(630 N m) / 630 (Williams & Fatemi, 2007, pp. 113-114).
The small mean-stress difference between service R and test R = -0.2 is moved
with modified Goodman on nominal stress. Capacity: censored component S-N line
(component_sn.py); beyond the test range (> 4e6 cycles) it is an extrapolation
without a fatigue limit, i.e. conservative.
Run: python service.py ../out/service.json
"""
import json
import sys

import component_sn as csn
from fatigue import mean_over_amp
from inputs import load


def local_amplitude(smax, R):
    return smax * (1 - R) / 2


def _goodman_factor(sa, R_from, R_to, Su):
    """Amplitude at R_to with the same Goodman-equivalent fully reversed amplitude."""
    sar = sa / (1 - mean_over_amp(R_from) * sa / Su)
    k = mean_over_amp(R_to)
    return (sar / (1 + k * sar / Su)) / sa


def run(I) -> dict:
    out = {}
    for r in ("forged", "cast"):
        per_nm_nom = I[f"Sa_630_{r}"] / 630
        a_loc = local_amplitude(I[f"sigmax_service_{r}"], I[f"R_service_{r}"])
        a_nom = a_loc / I[f"Kt_{r}"]
        g = _goodman_factor(a_nom, I[f"R_service_{r}"], I["R_ratio"], I[f"Su_{r}"])
        m_eq = a_nom / per_nm_nom * g
        fit = csn.fit_line(csn.load_tests(r))
        cap = lambda n: fit["M_1e6_Nm"] * (n / 1e6) ** (1 / fit["k"])  # noqa: E731
        out[r] = {
            "local_amplitude_MPa": a_loc, "nominal_amplitude_MPa": a_nom,
            "mean_stress_factor": g, "M_eq_Nm": m_eq,
            "capacity_Nm": {"1e6": cap(1e6), "1e7": cap(I["N_fatigue_limit_convention"]),
                            "design_car": cap(I["N_design_car"])},
        }
        out[r]["SF"] = {k: v / m_eq for k, v in out[r]["capacity_Nm"].items()}
        # cross-check: local stress per unit moment straight from the FEA of Williams Tables 4.3-4.4
        per_nm_fea = I[f"fea_loc2_stress_{r}"] / (I["fea_load_kN"] * 1000 * I[f"fea_loc2_arm_{r}"] / 100)
        m_fea = a_loc / per_nm_fea * g
        out[r]["M_eq_direct_fea_Nm"] = m_fea
        out[r]["SF_direct_fea"] = {k: v / m_fea for k, v in out[r]["capacity_Nm"].items()}
    out["note"] = "design_car = 3.6e8 cycles (Williams p. 5), extrapolated beyond the tests"
    return out


if __name__ == "__main__":
    res = run(load())
    if len(sys.argv) > 1:
        json.dump(res, open(sys.argv[1], "w"), indent=1)
    print(json.dumps(res, indent=1))
