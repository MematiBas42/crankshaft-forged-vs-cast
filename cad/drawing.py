"""Dimensioned engineering drawing of the Fig 4.5 forged crankshaft model.

Orthographic projections are computed from the build123d solid (hidden-line
removal by OCCT), drawn on an ISO A3 sheet at 1:2, first-angle projection.
Run: python drawing.py ../out/drawing   -> drawing.pdf / .svg / .png
"""
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle, Circle  # noqa: E402

import fig45  # noqa: E402

SCALE = 0.5          # 1:2
A3 = (420.0, 297.0)  # mm, landscape
LW_VIS, LW_THIN = 0.5, 0.25
TXT = 3.0            # mm text height
FONT = "DejaVu Sans"


def _pt(mm):
    return mm / 25.4 * 72


def polylines(edges, n=24):
    out = []
    for e in edges:
        k = 2 if e.geom_type.name == "LINE" else n
        pts = [e.position_at(t) for t in np.linspace(0, 1, k)]
        out.append(np.array([[v.X, v.Y] for v in pts]))
    return out


def project(part, view):
    bb = part.bounding_box()
    xm = (bb.min.X + bb.max.X) / 2
    cam = {"front": ((xm, -2000, 0), (0, 0, 1)),
           "top": ((xm, 0, 2000), (0, 1, 0)),
           "left": ((-2000, 0, 0), (0, 0, 1))}[view]
    vis, hid = part.project_to_viewport(cam[0], cam[1], look_at=(xm, 0, 0))
    return polylines(vis), polylines(hid), xm


class Sheet:
    def __init__(self):
        self.fig = plt.figure(figsize=(A3[0] / 25.4, A3[1] / 25.4))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, A3[0])
        self.ax.set_ylim(0, A3[1])
        self.ax.set_aspect("equal")
        self.ax.axis("off")

    def lines(self, polys, origin, lw=LW_VIS, ls="-", mirror_x=False):
        ox, oy = origin
        for p in polys:
            x = p[:, 0] * SCALE * (-1 if mirror_x else 1) + ox
            self.ax.plot(x, p[:, 1] * SCALE + oy, color="k", lw=_pt(lw), ls=ls,
                         solid_capstyle="round")

    def centre(self, p0, p1):
        self.ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color="k", lw=_pt(LW_THIN),
                     ls=(0, (12, 3, 2, 3)))

    def text(self, x, y, s, size=TXT, bg=False, **kw):
        kw.setdefault("ha", "center")
        kw.setdefault("va", "center")
        if bg:
            kw["bbox"] = dict(facecolor="white", edgecolor="none", pad=0.6)
        self.ax.text(x, y, s, fontsize=_pt(size) / 0.72, family=FONT, zorder=5 if bg else 3, **kw)

    def dim_h(self, x0, x1, y_feat0, y_feat1, y, label, above=True):
        """Horizontal dimension between paper x0, x1 with extension lines."""
        for x, yf in ((x0, y_feat0), (x1, y_feat1)):
            s = 1 if y > yf else -1
            self.ax.plot([x, x], [yf + s * 1.0, y + s * 1.5], color="k", lw=_pt(LW_THIN))
        self.ax.annotate("", (x0, y), (x1, y), arrowprops=dict(
            arrowstyle="<|-|>", lw=_pt(LW_THIN), color="k", shrinkA=0, shrinkB=0,
            mutation_scale=6))
        self.text((x0 + x1) / 2, y + (1.9 if above else -1.9), label, size=2.6)

    def dim_v(self, x, y0, y1, x_feat, label, left=True):
        for yy in (y0, y1):
            s = -1 if x < x_feat else 1
            self.ax.plot([x_feat + s * 1.0, x - s * 1.5], [yy, yy], color="k", lw=_pt(LW_THIN))
        self.ax.annotate("", (x, y0), (x, y1), arrowprops=dict(
            arrowstyle="<|-|>", lw=_pt(LW_THIN), color="k", shrinkA=0, shrinkB=0,
            mutation_scale=6))
        self.text(x + (-2.0 if left else 2.0), (y0 + y1) / 2, label, size=2.6, rotation=90, bg=True)

    def frame(self, p, res):
        ax = self.ax
        ax.add_patch(Rectangle((20, 10), A3[0] - 30, A3[1] - 20, fill=False, lw=_pt(0.7)))
        # title block (ISO 7200 fields), bottom right, 180 x 36 mm
        x0, y0, w, h = A3[0] - 10 - 195, 10, 195, 36
        ax.add_patch(Rectangle((x0, y0), w, h, fill=False, lw=_pt(0.7)))
        for yy in (y0 + 12, y0 + 24):
            ax.plot([x0, x0 + w], [yy, yy], color="k", lw=_pt(LW_THIN))
        for xx in (x0 + 65, x0 + 130):
            ax.plot([xx, xx], [y0, y0 + h], color="k", lw=_pt(LW_THIN))
        cells = [
            ("Title", "Single-throw forged crankshaft", x0, y0 + 24),
            ("Source geometry", "Montazersadgh & Fatemi 2007, Fig 4.5", x0 + 65, y0 + 24),
            ("Course", "ME361 Manufacturing Processes", x0 + 130, y0 + 24),
            ("Material", "Forged steel (AISI 1045 type)", x0, y0 + 12),
            ("Model mass", f"{res['mass_kg']['forged_steel']:.3f} kg (weighed 3.80 kg)", x0 + 65, y0 + 12),
            ("Scale / sheet / unit", "1:2   A3   mm", x0 + 130, y0 + 12),
            ("Projection", "First angle (ISO 128)", x0, y0),
            ("Drawing no.", "ME361-CS-01", x0 + 65, y0),
            ("3-D model", "crankshaft.step", x0 + 130, y0),
        ]
        for lab, val, xx, yy in cells:
            self.text(xx + 2, yy + 9, lab, size=2.0, ha="left", color="0.3")
            self.text(xx + 2, yy + 4.2, val, size=2.3, ha="left")
        # first-angle symbol next to the title block
        sx, sy = x0 - 30, y0 + 10
        ax.add_patch(Circle((sx + 16, sy + 5), 4, fill=False, lw=_pt(0.35)))
        ax.add_patch(Circle((sx + 16, sy + 5), 2, fill=False, lw=_pt(0.35)))
        ax.plot([sx, sx + 8, sx + 8, sx, sx], [sy + 2, sy, sy + 10, sy + 8, sy + 2], color="k", lw=_pt(0.35))

    def save(self, stem):
        for ext in ("pdf", "svg"):
            self.fig.savefig(f"{stem}.{ext}")
        self.fig.savefig(f"{stem}.png", dpi=200)


def build_sheet(p=None):
    p = p or fig45.Params()
    part = fig45.build(p)
    res = fig45.summary(p, part)
    s = fig45.stations(p)
    L = res["overall_length_mm"]
    sh = Sheet()

    # ---- front view (X right, Z up) --------------------------------------
    fx, fy = 40 + L * SCALE / 2, 205          # paper position of the view centre (x = L/2, z = 0)
    vis, hid, xm = project(part, "front")
    sh.lines(vis, (fx, fy))
    sh.lines(hid, (fx, fy), lw=LW_THIN, ls=(0, (3, 1.5)))
    X = lambda x: fx + (x - xm) * SCALE          # noqa: E731
    Z = lambda z: fy + z * SCALE                 # noqa: E731
    sh.centre((X(-6), Z(0)), (X(L + 6), Z(0)))
    sh.centre((X(s["pin"] - 4), Z(p.crank_r)), (X(s["web_r"] + 4), Z(p.crank_r)))

    # chain of axial lengths: overall layout below, crank zone (staggered) above
    y_chain = Z(-p.r_cw) - 8
    zone = s["right"] - s["main_l"] - p.l_main_l
    row = [(0, s["main_l"], f"{p.l_pto:.2f}"), (s["main_l"], s["collar_l"], f"{p.l_main_l:.2f}"),
           (s["collar_l"], s["right"], f"{zone:.2f}"), (s["right"], L, f"{L - s['right']:.2f}")]
    for a, b, lab in row:
        sh.dim_h(X(a), X(b), Z(-p.d_main / 2), Z(-p.d_main / 2), y_chain, lab, above=False)
    sh.dim_h(X(0), X(L), Z(-p.d_pto / 2), Z(-p.tail_steps[-1][0] / 2), y_chain - 9, f"{L:.2f}", above=False)
    top = Z(p.crank_r + p.w_web_pin / 2)
    det = [(s["collar_l"], s["web_l"], f"{p.l_collar_l:.2f}"), (s["web_l"], s["pin"], f"{p.t_web:.2f}*"),
           (s["pin"], s["web_r"], f"{p.l_pin:.2f}"), (s["web_r"], s["collar_r"], f"{p.t_web:.2f}*"),
           (s["collar_r"], s["right"], f"{p.l_collar_r:.2f}")]
    for i, (a, b, lab) in enumerate(det):
        sh.dim_h(X(a), X(b), top, top, top + (6 if i % 2 == 0 else 13), lab)

    # diameters (dimension lines inside the features, text on white)
    for x_c, d, pre in ((p.l_pto / 2, p.d_pto, ""), (s["main_l"] + p.l_main_l / 2, p.d_main, "2× "),
                        (s["collar_l"] + p.l_collar_l / 2, p.d_collar, "")):
        sh.dim_v(X(x_c), Z(-d / 2), Z(d / 2), X(x_c), f"{pre}Ø{d:.2f}")
    x_pin = s["pin"] + p.l_pin / 2
    sh.dim_v(X(x_pin), Z(p.crank_r - p.d_pin / 2), Z(p.crank_r + p.d_pin / 2), X(x_pin), f"Ø{p.d_pin:.2f}")
    sh.text(X(s["web_r"]) + 30, top + 22,
            f"Pin blind bore Ø{p.d_pin_bore:.2f} × {p.l_pin_bore:.2f} (hidden lines)", size=2.5)
    sh.text(fx, top + 30, "FRONT VIEW", size=3.5, weight="bold")

    # ---- top view (below front, first angle) -------------------------------
    ty = 112
    vis, _, _ = project(part, "top")
    sh.lines(vis, (fx, ty))
    sh.centre((X(-6), ty), (X(L + 6), ty))
    sh.dim_v(X(s["web_l"]) - 6, ty - p.w_cw / 2 * SCALE, ty + p.w_cw / 2 * SCALE, X(s["web_l"]),
             f"{p.w_cw:.2f}")
    sh.text(fx, ty - 24, "TOP VIEW", size=3.5, weight="bold")

    # ---- left side view (right of front, first angle) ----------------------
    lx = 40 + L * SCALE + 50
    vis, _, _ = project(part, "left")
    sh.lines(vis, (lx, fy))
    sh.centre((lx - 40, fy), (lx + 40, fy))
    sh.centre((lx, fy - 40), (lx, fy + 45))
    sh.centre((lx - 18, Z(p.crank_r)), (lx + 18, Z(p.crank_r)))
    sh.dim_v(lx + 24, Z(0), Z(-p.r_cw), lx, f"R{p.r_cw:.2f}", left=False)
    sh.dim_h(lx - p.w_web_pin / 2 * SCALE, lx + p.w_web_pin / 2 * SCALE, Z(p.crank_r), Z(p.crank_r),
             Z(p.crank_r + p.w_web_pin / 2) + 6, f"{p.w_web_pin:.2f} (end R{p.w_web_pin / 2:.2f})")
    sh.dim_v(lx - 24, Z(0), Z(p.crank_r), lx, f"R{p.crank_r:.2f} (throw)")
    sh.text(lx, top + 30, "LEFT VIEW", size=3.5, weight="bold")

    # ---- notes -------------------------------------------------------------
    notes = [
        "NOTES",
        "1. Dimensions in mm, taken from the dimensioned drawing in Montazersadgh & Fatemi (2007).",
        "2. * = not printed on the source drawing; scaled from a 600 dpi render (2.99 px/mm).",
        "3. Web outer-face taper, counterweight side pockets and left foot step are modelled; balance",
        "    holes and fillets are not modelled.",
        f"4. Model volume {res['volume_mm3'] / 1e3:.1f} cm³; ρ = 7833 kg/m³ → {res['mass_kg']['forged_steel']:.3f} kg"
        f" ({res['mass_error_pct']:+.1f} % vs weighed part).",
    ]
    for i, t in enumerate(notes):
        sh.text(25, 68 - i * 5, t, size=2.6 if i else 3.0, ha="left", weight="bold" if i == 0 else None)
    sh.frame(p, res)
    return sh, res


if __name__ == "__main__":
    stem = sys.argv[1] if len(sys.argv) > 1 else "drawing"
    sh, res = build_sheet()
    sh.save(stem)
    print(json.dumps({"saved": stem, "mass": res["mass_kg"]["forged_steel"]}))
