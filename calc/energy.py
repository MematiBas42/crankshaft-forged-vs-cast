"""Process energy per rough part on one boundary for both routes: scrap or
charge to rough part, primary energy (electricity x 11.08 MJ/kWh, Jones 2007),
yield losses in; machining and the production of purchased charge materials,
electrodes, alloys and coke out.

Forged: steel bar from scrap = EAF + continuous casting + section rolling,
U.S. current typical onsite intensities (DOE 2015, Tables A3-6/8/9) with
electricity converted to primary, on the billet mass (10.8 kg billet per 7 kg
forging, Ciupitu et al. 2015); plus the forging plant = specific energy of
induction-heated forging units from BEE (2021) energy audits (0.165 toe/t,
electricity counted at 860 kcal/kWh, i.e. onsite). Its electric share is
bracketed: only the heating share (47 %, lower) to all-electric (upper).
Cast: Jones (2007) ductile-iron foundry subtotals, primary MJ per kg shipped,
cupola to heel induction melting (15.61-29.03).
Run: python energy.py ../out/energy.json
"""
import json
import sys

from inputs import load


def per_part(I) -> dict:
    k = I["grid_primary_factor"] / 3.6
    bar = sum(I[f"bar_{s}_gas"] + k * I[f"bar_{s}_elec"] for s in ("eaf", "cc", "roll"))
    onsite = I["forge_plant_sec_toe"] * I["toe_GJ"]
    sh = I["forge_heating_share_lo"]
    plant = {"lo": onsite * (sh * k + (1 - sh)), "hi": onsite * k, "onsite": onsite}
    mf, mc = I["m_weighed_forged"], I["m_weighed_cast"]
    billet = mf * I["forging_gross_mass_ref"] / I["forging_net_mass_ref"]
    cast = [I[k_] * mc for k_ in ("energy_foundry_cupola", "energy_foundry_batch_induction",
                                  "energy_foundry_heel_induction")]
    forged = {s: bar * billet + plant[s] * mf for s in ("lo", "hi")}
    return {
        "bar_MJ_per_kg": bar,
        "forge_plant_MJ_per_kg": plant,
        "forged": {**forged, "billet_kg": billet, "bar_share_lo": bar * billet / forged["lo"]},
        "cast": {"lo": min(cast), "hi": max(cast), "cupola": cast[0], "batch_induction": cast[1],
                 "heel_induction": cast[2]},
        "ratio_forged_over_cast": {"min": forged["lo"] / max(cast), "max": forged["hi"] / min(cast)},
        "basis": "primary MJ per part, scrap/charge to rough part, yield losses in, machining out",
    }


if __name__ == "__main__":
    r = per_part(load())
    if len(sys.argv) > 1:
        json.dump(r, open(sys.argv[1], "w"), indent=1)
    print(json.dumps(r, indent=1))
