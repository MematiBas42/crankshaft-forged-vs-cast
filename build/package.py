#!/usr/bin/env python3
"""Bundle the report, figures, drawing and 3-D model into one ZIP (< 100 MB).

Run from project root after assemble.py and to_docx.py:
  python build/package.py [--out out]
"""
import argparse
import datetime as dt
import glob
import os
import shutil
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPORT = os.path.join(ROOT, "out", "report")
TOP = "ME361_Forged_vs_Cast_Crankshafts"
LIMIT = 100 * 1024 * 1024

README = """ME361 Manufacturing Processes - Term assignment
Comparative Evaluation of Forged and Cast Automotive Crankshafts in Terms of
Mechanical Performance, Fatigue Life, and Manufacturing Economics

Contents
  ME361_Report.pdf      the report (reference layout)
  ME361_Report.docx     the report in Word format
  figures/              report figures, SVG (vector) and PNG (300 dpi)
  drawing/              A3 technical drawing (PDF) and the 3-D model (STEP)
"""


class PackageError(Exception):
    pass


def _copy(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy(src, dst)


def build(outdir):
    for f in ("ME361_Report.pdf", "ME361_Report.docx"):
        if not os.path.exists(os.path.join(REPORT, f)):
            raise PackageError(f"{f} not built")
    stage = tempfile.mkdtemp(prefix="pkg_")
    top = os.path.join(stage, TOP)
    for f in ("ME361_Report.pdf", "ME361_Report.docx"):
        _copy(os.path.join(REPORT, f), os.path.join(top, f))
    for f in glob.glob(os.path.join(ROOT, "figures", "*")):
        _copy(f, os.path.join(top, "figures", os.path.basename(f)))
    _copy(os.path.join(ROOT, "out", "drawing.pdf"), os.path.join(top, "drawing", "ME361-CS-01_A3.pdf"))
    _copy(os.path.join(ROOT, "out", "fig45.step"), os.path.join(top, "drawing", "crankshaft.step"))
    open(os.path.join(top, "README.txt"), "w").write(README)
    stamp = dt.date.today().strftime("%d-%m")
    name = f"ME361_Crankshaft_{stamp}.zip"
    os.makedirs(outdir, exist_ok=True)
    zpath = os.path.join(outdir, name)
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for dirpath, _, files in os.walk(top):
            for f in sorted(files):
                full = os.path.join(dirpath, f)
                z.write(full, os.path.relpath(full, stage))
    shutil.rmtree(stage)
    if os.path.getsize(zpath) >= LIMIT:
        raise PackageError(f"{zpath} exceeds 100 MB")
    return zpath


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "out"))
    a = ap.parse_args()
    try:
        p = build(a.out)
    except PackageError as ex:
        print("ERROR:", ex, file=sys.stderr)
        sys.exit(1)
    print(f"written: {p} ({os.path.getsize(p) / 1e6:.1f} MB)")
