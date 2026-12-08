"""3-D thermal hot spots of the as-cast crankshaft envelope by the inscribed-
sphere method: the part is voxelised (ray parity along x), the Euclidean
distance transform gives at every interior point the radius of the largest
sphere that fits there, and local maxima of that radius are the last regions
to solidify (Heuvers' circle method in 3-D; the modulus of a sphere is r/3).
Unlike the slab moduli of chvorinov.py it sees junctions such as pin-web.
Run: python hotspot.py ../out/hotspot.json
"""
import json
import os
import sys

import numpy as np
from scipy import ndimage
from stl import mesh

HERE = os.path.dirname(os.path.abspath(__file__))


def voxelize(stl_path, h=0.5):
    """Boolean grid (x, y, z) of voxel centres inside the closed mesh, step h (mm).
    Returns (grid, h, origin) with origin = coordinates of voxel (0, 0, 0)."""
    tri = mesh.Mesh.from_file(stl_path).vectors.astype(float)
    lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
    org = lo + h / 2
    n = np.ceil((hi - lo) / h).astype(int)
    ys = org[1] + h * (np.arange(n[1]) + 0.0137)   # tiny offsets keep rays off shared edges
    zs = org[2] + h * (np.arange(n[2]) + 0.0291)
    hits = {}
    for t in tri:
        y, z, x = t[:, 1], t[:, 2], t[:, 0]
        j0, j1 = np.searchsorted(ys, y.min()), np.searchsorted(ys, y.max(), side="right")
        k0, k1 = np.searchsorted(zs, z.min()), np.searchsorted(zs, z.max(), side="right")
        if j0 >= j1 or k0 >= k1:
            continue
        Y, Z = np.meshgrid(ys[j0:j1], zs[k0:k1], indexing="ij")
        d = (y[1] - y[0]) * (z[2] - z[0]) - (y[2] - y[0]) * (z[1] - z[0])
        if abs(d) < 1e-12:
            continue
        a = ((y[1] - Y) * (z[2] - Z) - (y[2] - Y) * (z[1] - Z)) / d
        b = ((y[2] - Y) * (z[0] - Z) - (y[0] - Y) * (z[2] - Z)) / d
        c = 1 - a - b
        m = (a >= 0) & (b >= 0) & (c >= 0)
        if not m.any():
            continue
        xi = a * x[0] + b * x[1] + c * x[2]
        for jj, kk, xx in zip(*np.nonzero(m), xi[m]):
            hits.setdefault((j0 + jj, k0 + kk), []).append(xx)
    g = np.zeros(n, dtype=bool)
    xc = org[0] + h * np.arange(n[0])
    for (j, k), xs in hits.items():
        xs = np.sort(xs)
        for x0, x1 in zip(xs[0::2], xs[1::2]):
            g[(xc >= x0) & (xc < x1), j, k] = True
    return g, h, org


def inscribed_radius(g, h):
    """Radius (mm) of the largest sphere centred at each voxel that stays inside."""
    d = ndimage.distance_transform_edt(np.pad(g, 1))[1:-1, 1:-1, 1:-1] * h
    return np.where(g, d - h / 2, 0.0)


def hot_spots(g, h, org, min_r=2.0):
    r = inscribed_radius(g, h)
    peak = (r == ndimage.maximum_filter(r, size=3)) & (r >= min_r)
    idx = np.argwhere(peak)
    order = np.argsort(-r[peak])
    acc = []
    for i in order:
        p = org + idx[i] * h
        if all(np.linalg.norm(p - np.array(s["xyz_mm"])) > s["r_mm"] for s in acc):
            acc.append({"xyz_mm": [float(v) for v in p], "r_mm": float(r[tuple(idx[i])])})
    return acc


def neck_radius(r, ia, ib, tol=0.01):
    """Bottleneck of the best feeding path between voxels ia and ib: the largest
    threshold t such that ia and ib stay connected inside {r >= t} (Heuvers' rule:
    feeding needs r to grow towards the feeder, so the neck caps what can pass)."""
    lo, hi = 0.0, float(min(r[ia], r[ib]))
    while hi - lo > tol:
        t = 0.5 * (lo + hi)
        lab, _ = ndimage.label(r >= t)
        lo, hi = (t, hi) if lab[ia] and lab[ia] == lab[ib] else (lo, t)
    return lo


def run(stl_path, h=0.5, section_path=None):
    import chvorinov
    g, h, org = voxelize(stl_path, h)
    r = inscribed_radius(g, h)
    spots = hot_spots(g, h, org, min_r=4.0)
    b = chvorinov.bounds(chvorinov.as_cast_params())
    xc = org[0] + h * np.arange(g.shape[0])
    for s in spots:
        x = s["xyz_mm"][0]
        s["region"] = next((k for k, (x0, x1) in b.items() if x0 <= x < x1), "outside")
        s["modulus_sphere_mm"] = s["r_mm"] / 3
    region_r = {k: float(r[(xc >= x0) & (xc < x1)].max()) for k, (x0, x1) in b.items()}
    j = int(round(-org[1] / h))
    pin = max((s for s in spots if s["region"] == "pin"), key=lambda s: s["r_mm"])
    idx = lambda s: tuple(np.rint((np.array(s["xyz_mm"]) - org) / h).astype(int))  # noqa: E731
    necks = [neck_radius(r, idx(s), idx(pin)) for s in spots[:2]]
    if section_path:
        np.savez_compressed(section_path, r=r[:, j, :], x0=org[0], z0=org[2], h=h)
    return {"h_mm": h, "volume_mm3": float(g.sum() * h ** 3), "region_max_r_mm": region_r,
            "pin_web_neck_mm": max(necks), "spots": spots[:12]}


if __name__ == "__main__":
    import build123d as bd
    import chvorinov
    import fig45
    stl = os.path.join(HERE, "..", "out", "as_cast.stl")
    bd.export_stl(fig45.build(chvorinov.as_cast_params()), stl)
    r = run(stl, section_path=os.path.join(HERE, "..", "out", "hotspot_section.npz"))
    if len(sys.argv) > 1:
        json.dump(r, open(sys.argv[1], "w"), indent=1)
    print(json.dumps(r, indent=1))
