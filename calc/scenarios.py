"""Original calculations for the report: mass, fatigue and cost comparisons.

All inputs come from calc/inputs.csv (each row has a source key).
Run: python scenarios.py ../out/results.json
"""
import json
import sys

import component_sn as csn
import fatigue as f
import kf_fit
from inputs import load

ROUTES = ("cast", "forged", "microalloy", "ADI")
FACTORS = ("materials", "tooling", "labor", "capital", "maintenance", "other")


def run(I) -> dict:
    R = I["R_ratio"]
    # --- mass -----------------------------------------------------------
    m_f, m_c = I["m_weighed_forged"], I["m_weighed_cast"]
    m_c_same = m_f * I["rho_cast"] / I["rho_forged"]
    mass = {
        "forged_weighed_kg": m_f,
        "cast_weighed_kg": m_c,
        "cast_same_geometry_kg": m_c_same,
        "same_geometry_saving_pct": 100 * (1 - m_c_same / m_f),
        "cast_design_vs_same_geometry_pct": 100 * (m_c / m_c_same - 1),
        "cast_design_saving_vs_forged_pct": 100 * (1 - m_c / m_f),
    }
    # --- fatigue --------------------------------------------------------
    kf_c_same = f.kf(I["Kt_forged"], I["q_peterson_cast"])
    forged = (I["sf_forged"], I["b_forged"], I["Kf_forged"], I["Su_forged"], R)
    cast_own = (I["sf_cast"], I["b_cast"], I["Kf_cast_high"], I["Su_cast"], R)
    cast_same = (I["sf_cast"], I["b_cast"], kf_c_same, I["Su_cast"], R)
    allow = {
        "forged": f.allowable_Sa(1e6, *forged),
        "cast_own_geometry": f.allowable_Sa(1e6, *cast_own),
        "cast_same_geometry": f.allowable_Sa(1e6, *cast_same),
    }
    Sa630 = I["Sa_630_forged"]
    N_f = f.life_notched_goodman(Sa630, *forged)
    N_c_same = f.life_notched_goodman(Sa630, *cast_same)
    fat = {
        "Kf_cast_same_geometry": kf_c_same,
        "allowable_Sa_1e6_MPa": allow,
        "specimen_strength_ratio_1e6": I["Sf1e6_cast"] / I["Sf1e6_forged"],
        "life_630Nm_forged": N_f,
        "life_630Nm_cast_same_geometry": N_c_same,
        "life_ratio_forged_over_cast_same_geometry_at_630Nm": N_f / N_c_same,
        "life_630Nm_cast_own_geometry_pred": f.life_notched_goodman(I["Sa_630_cast"], *cast_own),
    }
    # --- K_f calibrated to the component tests (kf_fit.py) --------------
    kcal = kf_fit.calibrated(I)
    kfc, kff = kcal["cast"], kcal["forged"]
    q_fit = (kfc - 1) / (I["Kt_cast"] - 1)
    kf_c_same_fit = 1 + q_fit * (I["Kt_forged"] - 1)
    cast_own_fit = (I["sf_cast"], I["b_cast"], kfc, I["Su_cast"], R)
    cast_same_fit = (I["sf_cast"], I["b_cast"], kf_c_same_fit, I["Su_cast"], R)
    forged_fit = (I["sf_forged"], I["b_forged"], kff, I["Su_forged"], R)
    allow_fit = {
        "forged": f.allowable_Sa(1e6, *forged_fit),
        "cast_own_geometry": f.allowable_Sa(1e6, *cast_own_fit),
        "cast_same_geometry": f.allowable_Sa(1e6, *cast_same_fit),
    }
    N_c_same_fit = f.life_notched_goodman(Sa630, *cast_same_fit)
    fat_cal = {
        "Kf_forged": kff,
        "Kf_cast_own_geometry": kfc,
        "life_630Nm_forged": f.life_notched_goodman(Sa630, *forged_fit),
        "life_630Nm_cast_own_geometry": f.life_notched_goodman(I["Sa_630_cast"], *cast_own_fit),
        "q_cast": q_fit,
        "Kf_cast_same_geometry": kf_c_same_fit,
        "allowable_Sa_1e6_MPa": allow_fit,
        "life_630Nm_cast_same_geometry": N_c_same_fit,
        "life_ratio_forged_over_cast_same_geometry_at_630Nm":
            f.life_notched_goodman(Sa630, *forged_fit) / N_c_same_fit,
        "moment_capacity_1e6_Nm": {
            "forged": allow_fit["forged"] * 630 / I["Sa_630_forged"],
            "cast": allow_fit["cast_own_geometry"] * 630 / I["Sa_630_cast"]},
    }
    # --- component capacities from the censored S-N fit (component_sn.py) ---
    comp = csn.run(I)
    mf, mc = comp["forged"]["line"]["M_1e6_Nm"], comp["cast"]["line"]["M_1e6_Nm"]
    fat_comp = {
        "M_1e6_Nm": {"forged": mf, "cast": mc},
        "M_1e6_ci95": {r: comp[r]["line"]["M_1e6_ci95"] for r in ("forged", "cast")},
        "slope_k": {r: comp[r]["line"]["k"] for r in ("forged", "cast")},
        "lr_p_notched_model": {r: comp[r]["lr_p_notched_vs_line"] for r in ("forged", "cast")},
        "Kf_censored_notched_fit": {r: comp[r]["notched"]["Kf"] for r in ("forged", "cast")},
        "ratio_1e6": comp["ratio_1e6"],
    }
    # --- equal fatigue strength by section growth -----------------------
    ratio = comp["same_geometry_stress_ratio"]["mle"]
    sc = f.section_scale(ratio, 1.0)
    sc_w = f.section_scale(allow["forged"], allow["cast_same_geometry"])
    eq = {
        "stress_ratio": ratio,
        "stress_ratio_runout_bound": comp["same_geometry_stress_ratio"]["runout_bound"],
        "stress_ratio_williams_kf": allow["forged"] / allow["cast_same_geometry"],
        "linear_scale": sc,
        "cast_mass_upper_bound_kg": m_c_same * sc ** 3,
        "linear_scale_williams_kf": sc_w,
        "cast_mass_upper_bound_williams_kf_kg": m_c_same * sc_w ** 3,
        "note": "tested capacities (censored fit) moved to the forged geometry with fitted q; "
                "upper bound: whole part scaled; local pin growth in cad/equal_strength.py",
    }
    # --- cost (Nallicheri et al., 1991, as cited in Montazersadgh & Fatemi, 2007) ---
    total = {r: I[f"cost_total_{r}"] for r in ROUTES}
    comps = {r: {k: I[f"cost_{k}_{r}"] for k in FACTORS} for r in ROUTES}
    cost = {
        "total": total,
        "components": comps,
        "index_forged_100": {r: 100 * total[r] / total["forged"] for r in ROUTES},
        "machining_share_pct": {r: 100 * I[f"cost_machining_{r}"] / total[r] for r in ROUTES},
        # microalloy fixed/variable split is internally inconsistent in the source
        "fixed_share_pct": {r: 100 * I[f"cost_fixed_{r}"] / total[r] for r in ROUTES if r != "microalloy"},
        "source_inconsistencies": [
            "Table 5.9 forged factor rows sum to 45.57 vs total 45.48",
            "Table 5.9 microalloy variable + fixed = 38.16 vs total 41.15; split not used",
        ],
        "material_cost_per_kg_part": {r: comps[r]["materials"] / I["part_mass_cost_model"] for r in ROUTES},
        "currency": "USD (1991)",
    }
    return {"mass": mass, "fatigue": fat, "fatigue_calibrated": fat_cal,
            "fatigue_component": fat_comp, "equal_strength": eq, "cost": cost}


if __name__ == "__main__":
    res = run(load())
    out = sys.argv[1] if len(sys.argv) > 1 else None
    if out:
        json.dump(res, open(out, "w"), indent=1)
    print(json.dumps(res, indent=1))
