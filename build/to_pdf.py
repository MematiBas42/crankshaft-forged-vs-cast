#!/usr/bin/env python3
"""HTML -> PDF (WeasyPrint). Usage: python to_pdf.py in.html out.pdf

Relative image paths are resolved against the directory of the HTML file.
"""
import os
import sys

from weasyprint import HTML

src, dst = sys.argv[1], sys.argv[2]
HTML(filename=src, base_url=os.path.dirname(os.path.abspath(src)) + '/').write_pdf(dst)
print('written:', dst)
