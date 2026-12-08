"""Tests for build/package.py. Run: cd build && python -m pytest -q package_cases.py
Needs the assembled report (assemble.py) and the DOCX (to_docx.py)."""
import os
import zipfile

import package as pk


def test_zip_manifest_and_size(tmp_path):
    z = pk.build(str(tmp_path))
    names = zipfile.ZipFile(z).namelist()
    top = names[0].split("/")[0]
    must = ["ME361_Report.pdf", "ME361_Report.docx", "README.txt",
            "drawing/ME361-CS-01_A3.pdf", "drawing/crankshaft.step", "figures/fig_energy.svg"]
    for m in must:
        assert f"{top}/{m}" in names, m
    # report package only: no source code, tests or environment files
    assert not any("/code/" in n or n.endswith((".py", ".pyc", ".csv")) or "requirements" in n
                   for n in names)
    readme = zipfile.ZipFile(z).read(f"{top}/README.txt").decode()
    for bad in ("python", "pip", "pytest", "script"):
        assert bad not in readme.lower(), bad
    assert os.path.getsize(z) < 100 * 1024 * 1024
    assert os.path.basename(z).startswith("ME361_Crankshaft_")
