"""Tests for build/assemble.py. Run: cd build && python -m pytest -q assemble_cases.py"""
import json
import os

import pytest

import assemble as a

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def test_authors_keep_given_order():
    m = [{"name": "Author One", "role": "r1"}, {"name": "Author Two", "role": "r2"},
         {"name": "Author Three", "role": "r3"}]
    out = a.members_html(m)
    assert out.index("Author One") < out.index("Author Two") < out.index("Author Three")
    c = a.contributions_md(m)
    assert c.index("Author One: r1.") < c.index("Author Two: r2.") < c.index("Author Three: r3.")


def test_placeholders_are_filled_and_unknown_ones_fail():
    out = a.fill("x {{MEMBERS}} {{CONTRIBUTIONS}} y")
    assert "{{" not in out and a.AUTHORS[0]["name"] in out
    with pytest.raises(a.BuildError):
        a.fill("x {{UNKNOWN}} y")


def test_appendix_lists_every_input_with_source():
    md = a.appendix_inputs(os.path.join(ROOT, "calc", "inputs.csv"))
    rows = [ln for ln in md.splitlines() if ln.startswith("| ")
            and not ln.startswith(("| Quantity", "| Cost element", "| ---"))]
    with open(os.path.join(ROOT, "calc", "inputs.csv")) as fh:
        names = [ln.split(",")[0] for ln in fh][1:]
    n_cost = sum(1 for x in names if x.startswith("cost_"))
    assert len(rows) == len(names) - n_cost + n_cost // 4  # cost model: one row per element
    assert "ASSUMPTION" not in md


def test_appendix_cad_reports_model_and_weighed_mass():
    md = a.appendix_cad(os.path.join(ROOT, "out", "fig45.json"))
    assert "3.865" in md and "3.80" in md and "1.7 %" in md


def test_key_numbers_in_text_match_results():
    body = a.read_parts()
    J = lambda n: json.load(open(os.path.join(ROOT, "out", n)))  # noqa: E731
    kf, dec, eq, res = J("kf_fit.json"), J("decision.json"), J("equal_strength.json"), J("results.json")
    cs, sv, en, df = J("component_sn.json"), J("service.json"), J("energy.json"), J("defect.json")
    hs, pg = J("hotspot.json"), J("programmes.json")
    assert f"K<sub>f</sub> is {kf['cast']['Kf']:.2f}" in body
    lo, hi = kf["cast"]["ci95"]
    assert f"{lo:.2f}–{hi:.2f}" in body
    for r in ("forged", "cast"):
        L = cs[r]["line"]
        lo, hi = L["M_1e6_ci95"]
        assert f"{L['M_1e6_Nm']:.0f} N·m ({lo:.0f}–{hi:.0f})" in body
        assert f"{sv[r]['SF']['1e7']:.1f}" in body and f"{sv[r]['M_eq_Nm']:.0f} N·m" in body
    assert f"ratio of {cs['ratio_1e6']['mle']:.2f}" in body
    assert f"431/308 = {cs['ratio_1e6']['runout_bound']:.2f}" in body
    assert f"1.07 for the casting" in body and abs(sv["cast"]["SF"]["design_car"] - 1.07) < 0.005
    assert f"{dec['win_fraction_four_criteria']['cast'] * 100:.0f} %" in body
    m = res["mass"]["cast_same_geometry_kg"]
    for k in ("component_mle", "component_runout_bound"):
        assert f"{m * (1 + eq[k]['mass_increase_pct'] / 100):.2f} kg" in body
    lo_f, hi_f = en["forged"]["lo"], en["forged"]["hi"]
    assert f"{lo_f:.0f}–{hi_f:.0f} MJ" in body
    assert f"{en['cast']['lo']:.0f}–{en['cast']['hi']:.0f} MJ" in body
    assert f"√area = {df['service']['eq3_um'] / 1000:.1f} mm" in body
    rj = sorted(s["r_mm"] for s in hs["spots"][:2])
    assert f"r = {rj[0]:.1f}–{rj[1]:.1f} mm" in body and f"r = {hs['pin_web_neck_mm']:.1f} mm" in body
    lo, hi = pg["ratio_range_excluding_cevik"]
    assert f"{lo:.2f} and {hi:.2f}" in body and f"{lo:.2f}–{hi:.2f}" in body
    assert "1.27–1.56" not in body and "27–56 %" not in body
    for r in ("forged", "cast"):
        assert f"ΔAIC = {cs[r]['dAIC_notched_minus_line']:.1f}" in body or \
            f"{cs[r]['dAIC_notched_minus_line']:.1f} for the iron" in body
    assert "p = 0.006" not in body and "likelihood-ratio test for the steel" not in body
    sd = sv["forged"]["SF_direct_fea"]
    assert f"({sd['1e6']:.1f}, {sd['1e7']:.1f} and {sd['design_car']:.1f})" in body
    assert "240.5 MPa" in body and "285.0 MPa" in body and "4 % above the measured 263" not in body
    assert "80–1500 µm" in body


def test_crop_svg_sets_viewbox_and_keeps_aspect(tmp_path):
    src = os.path.join(ROOT, "out", "drawing.svg")
    dst = tmp_path / "v.svg"
    a.crop_svg(src, str(dst), (57.6, 68.4, 835.2, 352.8))
    head = dst.read_text()[:1500]
    assert 'viewBox="57.6 68.4 835.2 352.8"' in head
    assert 'width="835.2pt"' in head and 'height="352.8pt"' in head


def test_appendix_c_holds_full_drawing_on_landscape_page():
    md = a.appendix_drawing()
    assert 'class="landscape"' in md and "figures/drawing.svg" in md and "{#sappc" in md


def test_appendix_inputs_reads_like_a_report_not_code():
    import csv as _csv
    rows = list(_csv.DictReader(open(os.path.join(ROOT, "calc", "inputs.csv"), encoding="utf-8")))
    md = a.appendix_inputs(os.path.join(ROOT, "calc", "inputs.csv"))
    for bad in ("calc/", "cad/", "inputs.csv", "script", "\\_"):
        assert bad not in md, bad
    for r in rows:  # every input value is shown
        assert a._pretty(r["value"]) in md, r["name"]
    import input_labels as L
    missing = [r["name"] for r in rows if not r["name"].startswith("cost_") and r["name"] not in L.LABELS]
    assert not missing, missing
    assert "Cost element" in md  # cost model as one element x route matrix


def test_appendix_b_and_report_text_have_no_software_traces():
    md = a.appendix_cad(os.path.join(ROOT, "out", "fig45.json")) + a.appendix_drawing()
    body = a.read_parts()
    for bad in ("build123d", ".py", "pytest", "script", "test suite", "We coded", "voxel",
                "Euclidean distance transform", "`"):
        assert bad not in md and bad not in body, bad


def test_drawing_appendix_names_the_shipped_file():
    import package as pk
    assert "ME361-CS-01_A3.pdf" in a.appendix_drawing() and hasattr(pk, "build")


def test_ai_use_statement_present_without_product_names():
    body = a.read_parts()
    assert "Use of AI tools" in body
    for name in ("Claude", "ChatGPT", "Anthropic", "OpenAI", "Gemini"):
        assert name not in body


def test_pretty_notation():
    assert a._pretty("10^7 kcal") == "10<sup>7</sup> kcal"
    assert a._pretty("at 1e6 cycles") == "at 10<sup>6</sup> cycles"
    assert a._pretty("3.6e8") == "3.6×10<sup>8</sup>" and a._pretty("5e6") == "5×10<sup>6</sup>"
    assert a._pretty("3600 um at R=0.1") == "3600 µm at R = 0.1"
    assert a._pretty("R=-1") == "R = −1"
    assert a._pretty("um") == "µm" and a._pretty("maximum medium") == "maximum medium"
    assert a._pretty("kg/m3") == "kg/m³" and a._pretty("MPa m^0.5") == "MPa√m"
    assert a._pretty("USD1991") == "USD (1991)"


def test_appendix_inputs_has_no_code_notation():
    md = a.appendix_inputs(os.path.join(ROOT, "calc", "inputs.csv"))
    import re as _re
    assert not _re.search(r"\^|\b\de\d\b| um\b|R=-|kg/m3", md)


def test_drawing_title_block_has_no_software_names():
    import subprocess as sp
    for f in ("drawing.pdf", "drawing.svg"):
        p = os.path.join(ROOT, "out", f)
        txt = sp.run(["pdftotext", p, "-"], capture_output=True, text=True).stdout if f.endswith("pdf") \
            else open(p, encoding="utf-8").read()
        for bad in ("build123d", "fig45.py", "python"):
            assert bad not in txt.lower(), (f, bad)
    assert "crankshaft.step" in sp.run(["pdftotext", os.path.join(ROOT, "out", "drawing.pdf"), "-"],
                                        capture_output=True, text=True).stdout
