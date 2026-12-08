"""Shaded isometric render of the reference crankshaft for the report cover.
Run from project root: python cad/render_cover.py figures/cover_render.png
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig45  # noqa: E402


def triangles(part, tol=0.08, ang=0.15):
    verts, faces = part.tessellate(tol, ang)
    v = np.array([[p.X, p.Y, p.Z] for p in verts])
    return v[np.array(faces)]


def shade(tris, light=(0.45, -0.55, 0.7), base=(0.60, 0.64, 0.70)):
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    L = np.array(light) / np.linalg.norm(light)
    d = np.abs(n @ L)
    k = 0.35 + 0.65 * d
    return np.clip(np.outer(k, base), 0, 1)


def main(out):
    tris = triangles(fig45.build(fig45.Params()))
    fig = plt.figure(figsize=(8, 4), dpi=300)
    ax = fig.add_subplot(projection="3d")
    fc = shade(tris)
    pc = Poly3DCollection(tris, facecolors=fc, edgecolors=fc, linewidths=0.15)
    ax.add_collection3d(pc)
    lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
    ax.set_xlim(lo[0], hi[0])
    ax.set_ylim(lo[1], hi[1])
    ax.set_zlim(lo[2], hi[2])
    ax.set_box_aspect(tuple(hi - lo), zoom=1.0)
    ax.view_init(elev=22, azim=-58)
    ax.set_axis_off()
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(out, dpi=300, transparent=False, facecolor="white")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "figures/cover_render.png")
