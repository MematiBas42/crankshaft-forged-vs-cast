"""Report figures -> figures/<name>.svg and 300 dpi .png.
Run from project root: python figs/make_figs.py"""
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import cm, colors  # noqa: E402

import figdata as fd  # noqa: E402

OUT = os.path.join(fd.ROOT, "figures")
C_F, C_C, C_G = "#1f4e79", "#c55a11", "0.45"
MM = 1 / 25.4
W_FULL, W_HALF = 160 * MM, 78 * MM

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 8.5,
    "axes.labelsize": 8, "legend.fontsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
    "lines.linewidth": 1.2, "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
    "svg.fonttype": "none",
})


LABELS = {"pto_end": "PTO end", "main_journal": "main journal", "collar_left": "collar",
          "web_left": "web", "pin": "crankpin", "web_right": "web", "collar_right": "collar",
          "right_shaft": "drive end"}


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, name + ".svg"))
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=300)
    plt.close(fig)


def fig_sn(I):
    t = fd.table31()
    N = np.logspace(3, 7, 200)
    fig, ax = plt.subplots(figsize=(W_FULL * 0.62, 70 * MM))
    for route, col, name in (("forged", C_F, "Forged steel"), ("cast", C_C, "Ductile iron")):
        ax.plot(N, fd.component_line(route, N), color=col,
                label=f"{name}, censored fit to the tests")
    kff, kfc = fd.kf_forged_fit(I), fd.kf_cast_fit(I)
    ax.plot(N, fd.moment_curve(I, "forged", N, kff), color=C_F, ls="--", lw=0.8,
            label=f"Forged steel, notched model ($K_f$ = {kff:.2f})")
    ax.plot(N, fd.moment_curve(I, "cast", N, kfc), color=C_C, ls="--", lw=0.8,
            label=f"Ductile iron, notched model ($K_f$ = {kfc:.2f})")
    for route, col, mk in (("forged", C_F, "o"), ("cast", C_C, "s")):
        pts = [r for r in t if r["route"] == route and not r["runout"]]
        ax.scatter([r["Nf"] for r in pts], [r["Ma_Nm"] for r in pts], s=18, marker=mk,
                   facecolor="white", edgecolor=col, lw=1.0, zorder=3,
                   label=f"{'Forged steel' if route == 'forged' else 'Ductile iron'}, test")
        ro = [r for r in t if r["route"] == route and r["runout"]]
        if ro:
            ax.scatter([r["Nf"] for r in ro], [r["Ma_Nm"] for r in ro], s=26, marker=">",
                       color=col, zorder=3, label="Forged steel, run-out")
    ax.axvline(1e6, color="0.6", lw=0.5, ls=":")
    ax.set_xscale("log")
    ax.set_xlim(1e3, 1e7)
    ax.set_ylim(250, 750)
    ax.set_xlabel("Cycles to crack initiation, $N_f$")
    ax.set_ylabel("Moment amplitude, $M_a$ (N·m)")
    ax.grid(True, which="major", lw=0.3, color="0.85")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    save(fig, "fig_sn_component")


def fig_cost():
    st = fd.cost_stack()
    routes = ["cast", "microalloy", "forged", "ADI"]
    names = {"cast": "Ductile iron\n(as-cast)", "microalloy": "Microalloyed\nforged steel",
             "forged": "Q&T forged\nsteel", "ADI": "Austempered\nductile iron"}
    shades = ["#d9d9d9", "#a6a6a6", "#7f7f7f", "#595959", "#3a3a3a", "#bfbfbf"]
    fig, ax = plt.subplots(figsize=(W_FULL * 0.62, 68 * MM))
    x = np.arange(len(routes))
    bottom = np.zeros(len(routes))
    for part, sh in zip(fd.COST_PARTS, shades):
        v = np.array([st["components"][r][part] for r in routes])
        ax.bar(x, v, 0.6, bottom=bottom, color=sh, edgecolor="white", lw=0.5, label=part.capitalize())
        bottom += v
    for i, r in enumerate(routes):
        ax.text(i, st["total"][r] + 0.8, f"{st['total'][r]:.2f}\n(index {st['index'][r]:.0f})",
                ha="center", va="bottom", fontsize=7)
    ax.set_xticks(x, [names[r] for r in routes])
    ax.set_ylabel("Cost per finished crankshaft (USD, 1991)")
    ax.set_ylim(0, 58)
    ax.legend(frameon=False, ncol=1, loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=6.5)
    save(fig, "fig_cost_breakdown")


def fig_energy(I):
    e = fd.energy_per_part(I)
    bar = e["bar_MJ_per_kg"] * e["forged"]["billet_kg"]
    plo, phi = e["forged"]["lo"] - bar, e["forged"]["hi"] - bar
    fig, ax = plt.subplots(figsize=(W_FULL * 0.72, 40 * MM))
    ax.barh(0, bar, color="#8fa9c4", height=0.5, label="Steel bar: EAF, casting, rolling")
    ax.barh(0, plo, left=bar, color=C_F, height=0.5, label="Forging plant (heating electric only)")
    ax.barh(0, phi - plo, left=bar + plo, color="white", edgecolor=C_F, hatch="///", lw=0.6,
            height=0.5, label="… up to all-electric plant")
    ax.text(e["forged"]["hi"] + 2, 0, f"{e['forged']['lo']:.0f}–{e['forged']['hi']:.0f} MJ",
            va="center", fontsize=7)
    lo, hi = e["cast"]["lo"], e["cast"]["hi"]
    ax.barh(1, hi - lo, left=lo, color=C_C, height=0.5, alpha=0.85, label="Foundry, melting to casting")
    for k in ("cupola", "batch_induction", "heel_induction"):
        ax.plot([e["cast"][k]], [1], marker="|", color="k", ms=11, mew=0.9)
    ax.text(hi + 2, 1, f"{lo:.0f}–{hi:.0f} MJ", va="center", fontsize=7)
    ax.set_yticks([0, 1], [f"Forged steel, 3.80 kg\n({e['forged']['billet_kg']:.2f} kg billet)",
                           "Ductile iron, 3.58 kg\n(cupola | batch | heel induction)"])
    ax.invert_yaxis()
    ax.set_xlim(0, 160)
    ax.set_xlabel("Primary energy per part (MJ), scrap to rough part, yield losses included")
    ax.grid(True, axis="x", lw=0.3, color="0.85")
    ax.legend(frameon=False, fontsize=6.3, loc="upper center", bbox_to_anchor=(0.45, -0.42), ncol=2)
    save(fig, "fig_energy")


def fig_modulus():
    sec, hs = fd.hotspot_section(), fd.hotspot_summary()
    prof = fd.modulus_profile()
    r = np.ma.masked_less_equal(sec["r"].T, 0)
    nx, nz = sec["r"].shape
    ext = (sec["x0"], sec["x0"] + nx * sec["h"], sec["z0"], sec["z0"] + nz * sec["h"])
    fig, (a0, a1) = plt.subplots(2, 1, figsize=(W_FULL, 92 * MM), sharex=True,
                                 gridspec_kw={"height_ratios": [1.45, 1], "hspace": 0.1})
    im = a0.imshow(r, origin="lower", extent=ext, cmap="YlOrRd", vmin=0, vmax=22, aspect="equal")
    for s in hs["spots"][:3]:
        x, _, z = s["xyz_mm"]
        a0.add_patch(plt.Circle((x, z), s["r_mm"], fill=False, ec="k", lw=0.7, ls="--"))
        a0.text(x, z + s["r_mm"] + 2, f"r = {s['r_mm']:.1f}", ha="center", va="bottom", fontsize=6.5)
    a0.set_ylim(ext[2], ext[3] + 7)
    a0.axis("off")
    cb = fig.colorbar(im, ax=a0, fraction=0.025, pad=0.01)
    cb.set_label("Inscribed sphere\nradius r (mm)", fontsize=6.5)
    cb.ax.tick_params(labelsize=6)
    xs = [(p["x0"] + p["x1"]) / 2 for p in prof]
    a1.bar(xs, [p["M_mm"] for p in prof], [p["x1"] - p["x0"] for p in prof], color="#f3d3b5",
           edgecolor="k", lw=0.4, label="Slab modulus V/A (Section 5)")
    a1.plot(xs, [hs["region_max_r_mm"][p["region"]] / 3 for p in prof], "o", color=C_C, ms=4,
            label="Largest inscribed sphere, r/3")
    for p, x in zip(prof, xs):
        a1.text(x, 0.4, LABELS[p["region"]], ha="center", va="bottom", rotation=90, fontsize=6)
    a1.set_ylim(0, 12.5)
    a1.set_ylabel("Modulus (mm)")
    a1.set_xlabel("Axial position (mm)")
    a1.legend(frameon=False, fontsize=6.5, loc="upper left", ncol=2)
    save(fig, "fig_modulus_map")


def fig_decision(I, dec):
    w = np.linspace(0, 1, 201)
    fig, (a0, a1) = plt.subplots(1, 2, figsize=(W_FULL, 64 * MM),
                                 gridspec_kw={"width_ratios": [1.5, 1], "wspace": 0.6})
    cases = [("energy at range midpoints", None, None, "-", ("charpy_J",)),
             ("energy excluded", None, None, "-.", ("charpy_J", "energy_MJ"))]
    ylab = iter((1.005, 0.985, 0.965))
    for tag, ef, ec, ls, exc in cases:
        c = fd.decision_curves(I, w, exclude=exc, e_forged=ef, e_cast=ec)
        a0.plot(w, c["forged"], color=C_F, ls=ls, label=f"Forged, {tag}")
        a0.plot(w, c["cast"], color=C_C, ls=ls, label=f"Cast, {tag}")
        x = fd.decision_crossover(I, exclude=exc, e_forged=ef, e_cast=ec)
        if 0 < x < 1:
            a0.axvline(x, color="0.6", lw=0.5, ls=ls)
            a0.text(x + 0.01, next(ylab), f"{x:.2f}", fontsize=6.5, color="0.35")
    a0.set_xlabel("Weight on fatigue moment capacity\n(rest split equally over the other criteria)")
    a0.set_ylabel("Weighted score")
    a0.set_xlim(0, 1)
    a0.set_ylim(0.6, 1.02)
    a0.legend(frameon=False, fontsize=6.2, loc="upper center", bbox_to_anchor=(0.5, -0.32), ncol=2)
    bars = [("Four criteria,\nenergy sampled", dec["win_fraction_four_criteria"]),
            ("Three criteria,\nenergy excluded", dec["win_fraction_three_criteria_no_energy"]),
            ("Five criteria incl.\ntoughness (compensatory)", dec["win_fraction_five_criteria_compensatory"])]
    y = np.arange(len(bars))
    fv = np.array([b[1]["forged"] for b in bars]) * 100
    a1.barh(y, fv, color=C_F, height=0.55, label="Forged ranks first")
    a1.barh(y, 100 - fv, left=fv, color=C_C, height=0.55, label="Cast ranks first")
    for i, v in enumerate(fv):
        if v > 8:
            a1.text(v / 2, i, f"{v:.0f} %", color="white", ha="center", va="center", fontsize=7)
        if 100 - v > 8:
            a1.text(v + (100 - v) / 2, i, f"{100 - v:.0f} %", color="white", ha="center", va="center", fontsize=7)
    a1.set_yticks(y, [b[0] for b in bars])
    a1.invert_yaxis()
    a1.set_xlim(0, 100)
    a1.set_xlabel("Share of 20 000 random weight sets (%)")
    a1.legend(frameon=False, fontsize=6.2, loc="upper center", bbox_to_anchor=(0.4, -0.32), ncol=1)
    save(fig, "fig_decision")


def fig_mass(res, eqs):
    m = res["mass"]
    base = m["cast_same_geometry_kg"]
    rows = [("Forged steel, weighed", m["forged_weighed_kg"], C_F, None),
            ("Ductile iron, weighed (own design)", m["cast_weighed_kg"], C_C, None),
            ("Ductile iron, forged geometry", base, "#e6a57e", None),
            ("Ductile iron, equal fatigue strength:\ncrankpin grown, tested capacities",
             base * (1 + eqs["component_mle"]["mass_increase_pct"] / 100), "#f2d0bb", None),
            ("… crankpin grown, forged run-out bound",
             base * (1 + eqs["component_runout_bound"]["mass_increase_pct"] / 100), "#f2d0bb", None)]
    fig, ax = plt.subplots(figsize=(W_FULL * 0.66, 52 * MM))
    for i, (lab, v, col, h) in enumerate(rows):
        ax.barh(i, v, color=col, height=0.6, edgecolor="k" if h else col, lw=0.4, hatch=h)
        ax.text(max(v, m["forged_weighed_kg"]) + 0.05, i, f"{v:.2f} kg", va="center", fontsize=7)
    ax.axvline(m["forged_weighed_kg"], color=C_F, lw=0.6, ls="--")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, 4.8)
    ax.set_xlabel("Mass (kg)")
    save(fig, "fig_mass")


def fig_programmes(I):
    rows = fd.programme_ratios(I)
    fig, ax = plt.subplots(figsize=(W_FULL * 0.62, 62 * MM))
    y = np.arange(len(rows))
    for yi, r in zip(y, rows):
        col = C_F if r["ratio"] >= 1 else C_C
        ax.plot([1, r["ratio"]], [yi, yi], color=col, lw=0.8)
        ax.scatter([r["ratio"]], [yi], s=22, color=col, zorder=3)
        ax.text(r["ratio"] + (0.03 if r["ratio"] >= 1 else -0.03), yi, f"{r['ratio']:.2f}",
                va="center", ha="left" if r["ratio"] >= 1 else "right", fontsize=6.8)
    ax.axvline(1, color="0.3", lw=0.6)
    ax.set_yticks(y, [r["label"] for r in rows], fontsize=6.5)
    ax.invert_yaxis()
    ax.set_xlim(*fd.programme_xlim(rows))
    ax.set_xlabel("Forged / cast fatigue strength of the crankshaft")
    ax.grid(True, axis="x", lw=0.3, color="0.85")
    save(fig, "fig_programmes")


def fig_process():
    from matplotlib.patches import FancyBboxPatch
    forged = [("Bar cut to billet", "continuously cast 38MnVS6 bar"),
              ("Induction heating", "1250–1290 °C, one billet every 24–28 s"),
              ("Roll / preform", "mass distributed along the axis"),
              ("Blocker + finisher die", "closed-die hot forging, flash to gutter"),
              ("Trim and coin", "flash clipped, throws calibrated"),
              ("Controlled cooling", "air, hold at 600–700 °C (no Q&T)"),
              ("Shot cleaning", "scale removal")]
    cast = [("Pattern and mould", "shell mould, pattern 230–280 °C"),
            ("Melting", "cupola or induction furnace"),
            ("Mg treatment, inoculation", "≈1.3 % FeSiMg, ≈0.25 % FeSi"),
            ("Pouring", "1250–1380 °C in the cited trials"),
            ("Solidification, shakeout", "5–30 min in the mould"),
            ("Fettling, shot blast", "gates and risers removed"),
            ("Normalising (if needed)", "≈800 °C for high pearlite grades")]
    common = [("Machining", "turn/mill journals, drill oil holes"),
              ("Fillet rolling / induction hardening", "journals 800–910 °C, case 1.7–1.9 mm"),
              ("Grinding, balancing, NDT", "MPI / UT / eddy current")]
    fig, ax = plt.subplots(figsize=(W_FULL, 125 * MM))
    ax.set_xlim(0, 160)
    ax.set_ylim(-22, 118)
    ax.axis("off")
    bw, bh, gap = 72, 10.2, 3.2

    def box(x, y, title, sub, col, w=bw):
        ax.add_patch(FancyBboxPatch((x, y), w, bh, boxstyle="round,pad=0,rounding_size=1.2",
                                    fc="white", ec=col, lw=0.9))
        ax.text(x + w / 2, y + bh * 0.66, title, ha="center", va="center", fontsize=7.2,
                fontweight="bold", color=col)
        ax.text(x + w / 2, y + bh * 0.28, sub, ha="center", va="center", fontsize=6.2, color="0.2")

    def arrow(x, y0, y1, col):
        ax.annotate("", xy=(x, y1), xytext=(x, y0),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=0.8))
    top = 108
    ax.text(4 + bw / 2, top + 9, "Closed-die hot forging (steel)", ha="center", fontsize=8,
            fontweight="bold", color=C_F)
    ax.text(84 + bw / 2, top + 9, "Sand/shell casting (ductile iron)", ha="center", fontsize=8,
            fontweight="bold", color=C_C)
    for lane, x, col in ((forged, 4, C_F), (cast, 84, C_C)):
        for i, (t, s) in enumerate(lane):
            y = top - i * (bh + gap) - bh + 7
            box(x, y, t, s, col)
            if i:
                arrow(x + bw / 2, y + bh + gap, y + bh, col)
    ylast = top - 6 * (bh + gap) - bh + 7
    yc = ylast - gap - bh - 3
    cw = 100
    for i, (t, s) in enumerate(common):
        y = yc - i * (bh + gap)
        box(80 - cw / 2, y, t, s, "0.25", w=cw)
        if i:
            arrow(80, y + bh + gap, y + bh, "0.25")
    for x in (4 + bw / 2, 84 + bw / 2):
        ax.annotate("", xy=(80 + (x - 80) * 0.35, yc + bh), xytext=(x, ylast),
                    arrowprops=dict(arrowstyle="-|>", color="0.25", lw=0.8))
    save(fig, "fig_process")


def main():
    I = fd.load_inputs()
    res = json.load(open(os.path.join(fd.ROOT, "out", "results.json")))
    dec = json.load(open(os.path.join(fd.ROOT, "out", "decision.json")))
    fig_sn(I)
    fig_cost()
    fig_energy(I)
    fig_modulus()
    fig_decision(I, dec)
    fig_mass(res, json.load(open(os.path.join(fd.ROOT, "out", "equal_strength.json"))))
    fig_programmes(I)
    fig_process()
    print(sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
