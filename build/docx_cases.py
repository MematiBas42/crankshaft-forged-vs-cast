"""Tests for build/to_docx.py (ME361). Run: cd build && python -m pytest -q docx_cases.py
Needs out/report/ME361_Report.md and out/report/figures/ from `assemble.py --draft`."""
import json
import os
import re
import zipfile

import pytest

import to_docx as t

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MD = os.path.join(ROOT, "out", "report", "ME361_Report.md")
REFS = json.load(open(os.path.join(ROOT, "refs.json"), encoding="utf-8"))


@pytest.fixture(scope="module")
def docx_path(tmp_path_factory):
    out = str(tmp_path_factory.mktemp("d") / "r.docx")
    t.build(MD, os.path.join(ROOT, "refs.json"), out)
    return out


def _xml(path, part="word/document.xml"):
    with zipfile.ZipFile(path) as z:
        return z.read(part).decode("utf-8")


def test_every_equation_has_latex():
    md = open(MD, encoding="utf-8").read()
    nums = re.findall(r'\((\d+)\)</span></div>', md)
    assert sorted(nums, key=int) == [str(i) for i in range(1, 9)]
    assert set(nums) <= set(t.LATEX)


def test_pandoc_markdown_has_no_raw_html_or_placeholders():
    pmd, keys = t.to_pandoc_md(open(MD, encoding="utf-8").read(), REFS, "/tmp/img")
    for bad in ("<div", "<span", "<figure", "<img", "<p class", "{{"):
        assert bad not in pmd, bad
    assert len(keys) == len(REFS)


def test_docx_has_equations_figures_and_me361_header(docx_path):
    doc = _xml(docx_path)
    assert doc.count("<m:oMath>") + doc.count("<m:oMath ") >= 8
    assert doc.count("<pic:pic") >= 11  # cover render, 9 figures, drawing
    hdr = "".join(_xml(docx_path, p) for p in zipfile.ZipFile(docx_path).namelist()
                  if p.startswith("word/header"))
    assert "ME361" in hdr and "ME463" not in hdr


def test_docx_text_has_no_markup_leftovers(docx_path):
    text = re.sub(r"<[^>]+>", "", _xml(docx_path))
    for bad in ("EQTAB", "{{", "</", "custom-style", ":::"):
        assert bad not in text, bad
