"""Contact sheet of report pages for visual review.
Usage: python build/sheet.py PDF FIRST LAST OUT.png [cols]"""
import glob
import os
import subprocess
import sys
import tempfile

from PIL import Image


def sheet(pdf, first, last, out, cols=3, dpi=60):
    d = tempfile.mkdtemp()
    subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(first), "-l", str(last), "-png", pdf,
                    os.path.join(d, "p")], check=True)
    ims = [Image.open(f) for f in sorted(glob.glob(os.path.join(d, "p-*.png")))]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    s = Image.new("RGB", (cols * w, rows * h), "white")
    for i, im in enumerate(ims):
        s.paste(im, ((i % cols) * w, (i // cols) * h))
    s.save(out)
    return out


if __name__ == "__main__":
    a = sys.argv
    print(sheet(a[1], int(a[2]), int(a[3]), a[4], int(a[5]) if len(a) > 5 else 3))
