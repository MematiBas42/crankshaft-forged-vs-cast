"""Forged/cast fatigue ratios across the component test programmes on record.

Williams & Fatemi (2007): unrolled Toledo pair, capacity at 1e6 cycles from the
censored component S-N fit (component_sn.py). Chatterley & Murrell (1998) and
Pichard et al. (1993), both as reproduced in Williams' Tables 1.1/1.2 (p. 15):
bending-moment fatigue limits of whole crankshafts with stated surface
treatments (32CDV13 was nitrided 7 h, so it is not paired with the 4 h iron). Cevik (2012): local fillet strength of one five-cylinder design,
unrolled and rolled at 15 kN (R = -1). Only pairs with a stated, comparable
treatment are formed; the iron grades differ between programmes.
Run: python programmes.py ../out/programmes.json
"""
import json
import sys

import component_sn as csn
from inputs import load


def _pair(pid, prog, treatment, forged, cast, basis):
    return {"id": pid, "programme": prog, "treatment": treatment, "forged": forged,
            "cast": cast, "ratio": forged / cast, "basis": basis}


def run(I) -> dict:
    mf = csn.fit_line(csn.load_tests("forged"))["M_1e6_Nm"]
    mc = csn.fit_line(csn.load_tests("cast"))["M_1e6_Nm"]
    pairs = [
        _pair("williams_unrolled", "Williams & Fatemi 2007", "both unrolled, untreated",
              mf, mc, "moment at 1e6 cycles, censored fit, N m"),
        _pair("chatterley_rolled_iron", "Chatterley & Murrell 1998",
              "forged steel (treatment not stated) vs rolled 700/2 iron",
              I["chat_forged_1e7"], I["chat_DI7002_rolled_1e7"], "moment at 1e7 cycles, N m"),
        _pair("pichard_rolled_9kN", "Pichard et al. 1993", "both fillet rolled (steel 9 kN, iron 8 kN)",
              I["pich_35MV7_rolled_9kN"], I["pich_DI_rolled"], "moment, N m"),
        _pair("pichard_rolled_12kN", "Pichard et al. 1993", "both fillet rolled (steel 12 kN, iron 8 kN)",
              I["pich_35MV7_rolled_12kN"], I["pich_DI_rolled"], "moment, N m"),
        _pair("pichard_nitrided", "Pichard et al. 1993", "both ion nitrided 4 h (1042 vs alloyed iron)",
              I["pich_1042_nitrided"], I["pich_DI_alloyed_nitrided"], "moment, N m"),
        _pair("pichard_nitrided_35MV7", "Pichard et al. 1993", "both ion nitrided 4 h (35MV7 vs alloyed iron)",
              I["pich_35MV7_nitrided"], I["pich_DI_alloyed_nitrided"], "moment, N m"),
        _pair("cevik_unrolled", "Cevik 2012", "both unrolled (38MnVS6 vs EN-GJS-800-2)",
              I["Sf_unrolled_steel_cevik"], I["Sf_unrolled_cast_cevik"], "local fillet stress, MPa"),
        _pair("cevik_rolled", "Cevik 2012", "both rolled at 15 kN",
              I["Sf_rolled_steel_cevik"], I["Sf_rolled_cast_cevik"], "local fillet stress, MPa"),
    ]
    rs = [p["ratio"] for p in pairs if not p["id"].startswith("cevik")]
    return {
        "pairs": pairs,
        "ratio_range_excluding_cevik": [min(rs), max(rs)],
        "rolling_factor_iron": {
            "pichard_DI": I["pich_DI_rolled"] / I["pich_DI_ascast"],
            "chatterley_ADI": I["chat_ADI_rolled_1e7"] / I["chat_ADI_unrolled_1e7"],
            "cevik_GJS800": I["Sf_rolled_cast_cevik"] / I["Sf_unrolled_cast_cevik"]},
        "rolling_factor_steel": {"cevik_38MnVS6": I["Sf_rolled_steel_cevik"] / I["Sf_unrolled_steel_cevik"]},
        "note": "Cevik's iron (UTS 878 MPa) is stronger than the Williams iron (658 MPa)",
    }


if __name__ == "__main__":
    r = run(load())
    if len(sys.argv) > 1:
        json.dump(r, open(sys.argv[1], "w"), indent=1)
    print(json.dumps(r, indent=1))
