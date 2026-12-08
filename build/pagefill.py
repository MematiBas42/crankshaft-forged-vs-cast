"""Print the filled fraction of the text block on pages of the report PDF.
Usage: python build/pagefill.py out/report/ME361_Report.pdf FIRST LAST"""
import glob
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image


def fill(pdf, first, last):
    d = tempfile.mkdtemp()
    subprocess.run(["pdftoppm", "-r", "30", "-f", str(first), "-l", str(last), "-png", pdf,
                    os.path.join(d, "p")], check=True)
    out = {}
    for f in sorted(glob.glob(os.path.join(d, "p-*.png"))):
        a = np.array(Image.open(f).convert("L"))
        h = a.shape[0]
        b = a[int(h * 0.06):int(h * 0.93)]
        r = np.where(b.min(1) < 200)[0]
        out[int(f.rsplit("-", 1)[1][:-4])] = round((r.max() + 1) / b.shape[0], 2) if len(r) else 0.0
    return out


if __name__ == "__main__":
    for p, v in fill(sys.argv[1], int(sys.argv[2]), int(sys.argv[3])).items():
        print(p, v)
