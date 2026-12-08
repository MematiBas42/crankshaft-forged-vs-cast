#!/usr/bin/env python3
"""Assemble report/*.md + generated appendices -> out/report/ME361_Report.{md,html,pdf}.

The author line and the contribution statement come from AUTHORS below
([{"name", "role"}]); an unfilled {{placeholder}} makes the build fail.
Run from project root: python build/assemble.py [--no-pdf]
"""
import argparse
import csv
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPORT = os.path.join(ROOT, "report")
OUT = os.path.join(ROOT, "out", "report")
AUTHORS = [{"name": "Furkan Şahin",
            "role": "conceptualisation and outline, literature review, CAD model and technical drawing, "
                    "fatigue, mass, energy and decision calculations (Sections 4–10), writing of the report"}]
PARTS = ("00_front.md", "10_body1.md", "20_body2.md", "30_body3.md")
sys.path.insert(0, HERE)


class BuildError(Exception):
    pass


def read_parts():
    return "\n".join(open(os.path.join(REPORT, p), encoding="utf-8").read() for p in PARTS)


def members_html(members):
    """Author lines for the cover, in the order given."""
    return "<br>".join(m["name"] for m in members)


def contributions_md(members):
    return " ".join(f"{m['name']}: {m['role']}." for m in members if m.get("role"))


def fill(md, members=None):
    members = members or AUTHORS
    md = md.replace("{{MEMBERS}}", members_html(members))
    md = md.replace("{{CONTRIBUTIONS}}", contributions_md(members))
    if "{{" in md.replace("{{REFERENCES}}", ""):
        raise BuildError("unfilled placeholder in report")
    return md


def _pretty(s):
    """Typographic notation for table text written in plain ASCII in inputs.csv."""
    s = s.replace("MPa m^0.5", "MPa√m").replace("kg/m3", "kg/m³").replace("USD1991", "USD (1991)")
    s = re.sub(r"10\^(\d+)", r"10<sup>\1</sup>", s)
    s = re.sub(r"\b(\d+(?:\.\d+)?)e(\d+)\b",
               lambda m: ("" if m.group(1) == "1" else m.group(1) + "×") + f"10<sup>{m.group(2)}</sup>", s)
    s = re.sub(r"(?<![A-Za-z])um\b", "µm", s)
    s = re.sub(r"\bR=(-?)([\d.]+)", lambda m: "R = " + ("−" if m.group(1) else "") + m.group(2), s)
    return s


def _cite(r):
    page = f", p. {r['page']}" if r["page"] else ""
    return f"@{r['source']}{page}"


def appendix_inputs(path):
    """Input data grouped by topic with readable names; the 1991 cost model as one matrix."""
    import input_labels as L
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    by = {r["name"]: r for r in rows}
    out = ['## Appendix A. Input data {#sappa .unnumbered}', '',
           'All values used in the calculations, with their source and page. Lives are in cycles, '
           'moments are amplitudes.', '']
    for g in L.GROUPS:
        items = [r for r in rows if r["name"] in L.LABELS and L.LABELS[r["name"]][0] == g]
        if not items:
            continue
        out += [f"**{g}**", '', '<div class="small-table" markdown="1">', '',
                '| Quantity | Value | Unit | Source | Note |', '| --- | --- | --- | --- | --- |']
        for r in items:
            out.append(f"| {L.LABELS[r['name']][1]} | {_pretty(r['value'])} | {_pretty(r['unit'])} | {_cite(r)} "
                       f"| {_pretty(r['note'])} |")
        out += ['', '</div>', '']
    cost = [by[f"cost_{e}_{k}"] for e in L.COST_ELEMENTS for k in L.COST_ROUTES]
    out += ['**Unit cost model (1991 USD per crankshaft)**', '',
            f"Nallicheri et al. (1991, as cited in Montazersadgh & Fatemi, 2007, p. {cost[0]['page']}), "
            "Table 5.9.", '',
            '<div class="small-table" markdown="1">', '',
            '| Cost element | ' + ' | '.join(L.COST_ROUTE_NAMES[k] for k in L.COST_ROUTES) + ' |',
            '| --- |' + ' --- |' * len(L.COST_ROUTES)]
    for e in L.COST_ELEMENTS:
        vals = ' | '.join(by[f"cost_{e}_{k}"]["value"] for k in L.COST_ROUTES)
        out.append(f"| {e.capitalize()} | {vals} |")
    out += ['', '</div>', '']
    return "\n".join(out)


def appendix_cad(path):
    d = json.load(open(path, encoding="utf-8"))
    p = d["params"]
    labels = {"d_pto": "PTO shaft diameter", "d_main": "main journal diameter", "d_collar": "collar diameter",
              "crank_r": "crank radius", "d_pin": "crankpin diameter", "l_pin": "crankpin length",
              "d_pin_bore": "crankpin oil bore", "t_web": "web thickness", "w_web_pin": "web width at pin",
              "w_cw": "counterweight width", "r_cw": "counterweight radius"}
    out = ['## Appendix B. CAD model and calculation steps {#sappb .unnumbered}', '',
           'The crankshaft was modelled parametrically from the dimensioned drawing of the forged '
           'part in @montazersadgh2007. Main parameters (mm):', '',
           '| Parameter | Value | Parameter | Value |', '| --- | --- | --- | --- |']
    items = [(labels[k], p[k]) for k in labels]
    for i in range(0, len(items), 2):
        a, b = items[i], items[i + 1] if i + 1 < len(items) else ("", "")
        out.append(f"| {a[0]} | {a[1]} | {b[0]} | {b[1]} |")
    m = d["mass_kg"]
    out += ['', f"Model volume {d['volume_mm3'] / 1e3:.1f} cm³, overall length {d['overall_length_mm']:.1f} mm. "
            f"Model mass in steel {m['forged_steel']:.3f} kg against {d['weighed_kg']['forged_steel']:.2f} kg weighed "
            f"({d['mass_error_pct']:.1f} % difference); in ductile iron {m['ductile_iron']:.3f} kg.", '',
            'Each calculation was first checked on a case with a known answer before it was applied '
            'to the crankshaft.', '',
            '| Calculation | Check before use | Used in |', '| --- | --- | --- |',
            '| Mass and section properties of the model | weighed mass of the forged part (1.7 %) | Sections 1.1, 7 |',
            '| Slab modulus V/A of eight regions | cube (a/6) and bar slice (d/4) | Section 4.3, Figure 3 |',
            '| Largest inscribed sphere in 0.5 mm cells | cube (a/2), cylinder (radius) | Section 4.3, Figure 3 |',
            '| Notched S–N life with Goodman correction | published predictions within 3 % | Section 6.3 |',
            '| S–N line with run-outs as censored lives | equals least squares without run-outs | Section 6.3, Table 5 |',
            '| Service safety factor | two routes to the local stress (Kt and FEA) | Section 6.4 |',
            '| Crankpin growth and counterweight balance | beam stress against the published FEA | Section 7, Figure 6 |',
            '| Process energy on one boundary | bar energy below the life-cycle value of EAF steel | Section 8.2, Figure 8 |',
            '| Tolerable defect size | smooth limit inside the specimen bracket | Section 9.2 |',
            '| Weight crossover and random weights | the crossover weight gives a tie | Section 10, Figure 9 |', '']
    return "\n".join(out)


DRAWING_VIEWS_BOX = (57.6, 68.4, 835.2, 352.8)  # front + left view of out/drawing.svg, pt


def crop_svg(src, dst, box):
    """Crop an SVG by rewriting its root width/height/viewBox (vector, no resampling)."""
    s = open(src, encoding="utf-8").read()
    x, y, w, h = box
    i = s.index("<svg")
    j = s.index(">", i)
    root = re.sub(r'width="[^"]+"', f'width="{w}pt"', s[i:j], count=1)
    root = re.sub(r'height="[^"]+"', f'height="{h}pt"', root, count=1)
    root = re.sub(r'viewBox="[^"]+"', f'viewBox="{x} {y} {w} {h}"', root, count=1)
    open(dst, "w", encoding="utf-8").write(s[:i] + root + s[j:])


def appendix_drawing():
    return "\n".join([
        '<div class="landscape" markdown="1">', '',
        '## Appendix C. Technical drawing {#sappc .unnumbered}', '',
        '<img class="drawing-full" src="figures/drawing.svg" alt="Technical drawing of the reference crankshaft">', '',
        '<p class="tnote">Own drawing from the parametric CAD model, ISO first-angle projection; '
        'drawn for A3 at 1:2 and reduced here. The A3 original is included in the submission as '
        'drawing/ME361-CS-01_A3.pdf, with the 3-D model as drawing/crankshaft.step.</p>', '',
        '</div>', ''])


def copy_assets():
    os.makedirs(os.path.join(OUT, "figures"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    for f in os.listdir(os.path.join(ROOT, "figures")):
        shutil.copy(os.path.join(ROOT, "figures", f), os.path.join(OUT, "figures", f))
    for f in ("drawing.svg", "drawing.png"):
        shutil.copy(os.path.join(ROOT, "out", f), os.path.join(OUT, "figures", f))
    crop_svg(os.path.join(ROOT, "out", "drawing.svg"), os.path.join(OUT, "figures", "drawing_views.svg"),
             DRAWING_VIEWS_BOX)
    assets = os.path.join(REPORT, "assets")  # optional: the report needs no logo or other asset
    for f in os.listdir(assets) if os.path.isdir(assets) else []:
        shutil.copy(os.path.join(assets, f), os.path.join(OUT, "assets", f))


def build(pdf=True):
    import render
    md = read_parts()
    md += "\n" + appendix_inputs(os.path.join(ROOT, "calc", "inputs.csv"))
    md += "\n" + appendix_cad(os.path.join(ROOT, "out", "fig45.json"))
    md += "\n" + appendix_drawing()
    md = fill(md)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "ME361_Report.md"), "w", encoding="utf-8").write(md)
    refs = json.load(open(os.path.join(ROOT, "refs.json"), encoding="utf-8"))
    html = render.build_html(md, refs, "ME361 Crankshaft Report", strict=True)
    copy_assets()
    hpath = os.path.join(OUT, "ME361_Report.html")
    open(hpath, "w", encoding="utf-8").write(html)
    if pdf:
        from weasyprint import HTML
        ppath = os.path.join(OUT, "ME361_Report.pdf")
        HTML(filename=hpath, base_url=OUT + "/").write_pdf(ppath)
    return hpath


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-pdf", action="store_true")
    a = ap.parse_args()
    try:
        print("written:", build(not a.no_pdf))
    except BuildError as ex:
        print("ERROR:", ex, file=sys.stderr)
        sys.exit(1)
