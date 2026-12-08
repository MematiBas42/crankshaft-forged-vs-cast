"""Tolerable defect size at the critical fillet of the cast crankshaft with the
sqrt(area) model for ductile iron of Deguchi et al. (2017):
Eq. 1  sigma_w0 = 0.25 sigma_B + 110            (smooth, R = -1)
Eq. 3  sigma_w  = F_loc (0.34 sigma_B + 170) / sqrt(area)^(1/6) * ((1 - R)/2)^alpha
Eq. 4  K_Imax = 0.65 sigma_0 sqrt(pi sqrt(area)), with K_Imax = dK_th/2 (long cracks)
sigma in MPa (amplitude), sqrt(area) in um. Applied to the local service stress
amplitude at the fillet (service.py). Deguchi's iron is ferritic-pearlitic
(sigma_B = 552 MPa); the transfer to the Toledo iron (658 MPa) is checked with
Eq. 1 against its specimen strength.
Run: python defect.py ../out/defect.json
"""
import json
import math
import sys

import service
from inputs import load


def sigma_w0(sb):
    return 0.25 * sb + 110


def sigma_w(sb, sqa, floc, R, alpha):
    return floc * (0.34 * sb + 170) / sqa ** (1 / 6) * ((1 - R) / 2) ** alpha


def allowable_sqrt_area(sa, R, sb, floc, alpha):
    return (floc * (0.34 * sb + 170) * ((1 - R) / 2) ** alpha / sa) ** 6


def lefm_sqrt_area(sa, dkth):
    """sqrt(area) in um at which K_Imax = dK_th / 2 for amplitude sa (Eq. 4)."""
    return (dkth / (2 * 0.65 * sa)) ** 2 / math.pi * 1e6


def run(I) -> dict:
    sb, floc = I["Su_cast"], I["deg_Floc_surface"]
    sv = service.run(I)["cast"]
    sa, R = sv["local_amplitude_MPa"], I["R_service_cast"]
    return {
        "sigma_w0_MPa": sigma_w0(sb),
        "sqrt_area0_um": allowable_sqrt_area(sigma_w0(sb), -1.0, sb, floc, I["deg_alpha"]),
        "service": {
            "local_amplitude_MPa": sa, "R": R,
            "eq3_um": allowable_sqrt_area(sa, R, sb, floc, I["deg_alpha"]),
            "eq3_alpha_lit_um": allowable_sqrt_area(sa, R, sb, floc, I["deg_alpha_lit"]),
            "lefm_um": lefm_sqrt_area(sa, I["deg_dKth_lc"]),
            "eq3_um_at_1p5x_stress": allowable_sqrt_area(1.5 * sa, R, sb, floc, I["deg_alpha"]),
            # Deguchi validated Eq. 3 on defects of 80-1500 um
            "beyond_eq3_validation": bool(allowable_sqrt_area(sa, R, sb, floc, I["deg_alpha"])
                                          > I["deg_sqrt_area_region2_max"]),
        },
        "note": "region II of Deguchi ends near 1500 um (R=-1) to 3600 um (R=0.1); beyond it the LEFM value governs",
    }


if __name__ == "__main__":
    r = run(load())
    if len(sys.argv) > 1:
        json.dump(r, open(sys.argv[1], "w"), indent=1)
    print(json.dumps(r, indent=1))
