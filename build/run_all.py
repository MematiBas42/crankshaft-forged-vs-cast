#!/usr/bin/env python3
"""Regenerate every computed artefact in out/ and figures/ from the inputs, in dependency order.

Run from anywhere:  python build/run_all.py [--no-report]
Steps: CAD models -> calculations -> figures -> drawing -> report (HTML/PDF/DOCX).
The test suite reads the JSON files this script writes to out/, so run it once before `pytest`.
"""
import argparse
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable

# (working directory relative to ROOT, arguments)
CALC = [
    ("cad", ["fig45.py", "--step", "../out/fig45.step", "--stl", "../out/fig45.stl", "--json", "../out/fig45.json"]),
    ("cad", ["crank.py", "--step", "../out/crank.step", "--stl", "../out/crank.stl", "--json", "../out/crank.json"]),
    ("cad", ["chvorinov.py", "../out/chvorinov.json"]),
    ("cad", ["hotspot.py", "../out/hotspot.json"]),
    ("calc", ["kf_fit.py", "../out/kf_fit.json"]),
    ("calc", ["component_sn.py", "../out/component_sn.json"]),
    ("calc", ["programmes.py", "../out/programmes.json"]),
    ("calc", ["defect.py", "../out/defect.json"]),
    ("calc", ["service.py", "../out/service.json"]),
    ("calc", ["energy.py", "../out/energy.json"]),
    ("calc", ["scenarios.py", "../out/results.json"]),
    ("cad", ["equal_strength.py", "../out/equal_strength.json"]),
    ("calc", ["decision.py", "../out/decision.json"]),
]
FIGS = [
    (".", ["cad/render_cover.py", "figures/cover_render.png"]),
    (".", ["figs/make_figs.py"]),
    ("cad", ["drawing.py", "../out/drawing"]),
]
REPORT = [
    (".", ["build/assemble.py"]),
    (".", ["build/to_docx.py", "out/report/ME361_Report.md", "-o", "out/report/ME361_Report.docx"]),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-report", action="store_true", help="stop after the calculations and figures")
    a = ap.parse_args()
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    steps = CALC + FIGS + ([] if a.no_report else REPORT)
    for cwd, args in steps:
        print("==>", cwd, " ".join(args), flush=True)
        subprocess.run([PY] + args, cwd=os.path.join(ROOT, cwd), check=True)


if __name__ == "__main__":
    main()
