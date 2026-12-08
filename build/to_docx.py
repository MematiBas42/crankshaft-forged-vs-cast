#!/usr/bin/env python3
"""Assembled report markdown -> Word (.docx). Same source and APA 7 citations as the PDF (render.Citer).

Flow: citations are resolved -> HTML fragments become pandoc markdown (equations LaTeX -> Word equations,
SVG figures -> PNG) -> pandoc (pypandoc_binary) writes the docx -> python-docx adjusts page, styles,
table borders, header/footer and equation tab stops.

Usage (from the project root, after `build/assemble.py`):
  python build/to_docx.py out/report/ME361_Report.md -o out/report/ME361_Report.docx
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile

import docx
import pypandoc
from docx.enum.section import WD_ORIENT  # noqa: F401  (A4 portrait; stated explicitly)
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

import render

HERE = os.path.dirname(os.path.abspath(__file__))

LATEX = {
    '1': r't_s = C_m M^2,\quad M = V/A \;\Rightarrow\; t_{s,i}/t_{s,j} = \left(M_i/M_j\right)^2',
    '2': r"S_a = \sigma'_f \left(2N_f\right)^b",
    '3': r'K_f = 1 + q\left(K_t - 1\right)',
    '4': r'S_{a,\text{eq}} = \frac{S_a}{1 - S_m/S_u},\quad \frac{S_m}{S_a} = \frac{1 + R}{1 - R}',
    '5': r'\log N = 6 + k\left(\log M - \log M_6\right),\quad L = \prod_{\text{failures}} \frac{\varphi(z_i)}{\sigma} \prod_{\text{run-outs}} \left[1 - \Phi(z_j)\right]',
    '6': r'Z = \frac{\pi\left(D^4 - d^4\right)}{32 D},\quad \frac{Z(D)}{Z(D_0)} = \frac{S_{a,\text{steel}}}{S_{a,\text{iron}}}',
    '7': r'E_{\text{forged}} = e_{\text{bar}}\, m_{\text{billet}} + e_{\text{forge}}\, m_{\text{part}},\quad E_{\text{cast}} = e_{\text{foundry}}\, m_{\text{part}}',
    '8': r's = x/x_{\max}\ \text{(benefit)},\quad s = x_{\min}/x\ \text{(cost)}',
}
FIG_WIDTH = {'drawing_views': '16cm', 'drawing': '16cm', 'fig_programmes': '11cm', 'fig_sn_component': '12cm',
             'cover_render': '11cm'}
PAGE_BREAK = '```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```'
TOC_FIELD = ('```{=openxml}\n<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r>'
             '<w:r><w:instrText xml:space="preserve"> TOC \\o "1-1" \\h \\z \\u </w:instrText></w:r>'
             '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>Update field (F9) to show the contents.</w:t></w:r>'
             '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>\n```')


def inline_html(s):
    s = re.sub(r'<sub>(.*?)</sub>', lambda m: '~' + m.group(1).replace(' ', '\\ ') + '~', s)
    s = re.sub(r'<sup>(.*?)</sup>', lambda m: '^' + m.group(1).replace(' ', '\\ ') + '^', s)
    s = re.sub(r'<em>(.*?)</em>', r'*\1*', s)
    s = re.sub(r'<strong>(.*?)</strong>', r'**\1**', s)
    return s


def convert_equations(s):
    def one(m):
        block = m.group(0)
        num = re.search(r'\((\d+)\)</span></div>', block).group(1)
        cite = re.search(r'<span class="ecite">(.*?)</span>', block)
        tail = (cite.group(1) + ' ' if cite else '') + f'({num})'
        return f'::: {{custom-style="Equation"}}\nEQTAB${LATEX[num]}$EQTAB{tail}\n:::'
    return re.sub(r'<div class="eq">.*?</div>', one, s)


def _png(src, imgdir):
    base = os.path.splitext(os.path.basename(src))[0]
    return os.path.join(imgdir, base + '.png'), FIG_WIDTH.get(base, '15cm')


def convert_figures(s, imgdir):
    def one(m):
        png, width = _png(m.group(1), imgdir)
        return f'![{inline_html(m.group(2))}]({png}){{width={width}}}'
    s = re.sub(r'<figure[^>]*>\s*<img src="([^"]+)"[^>]*>\s*<figcaption>(.*?)</figcaption>\s*</figure>', one, s, flags=re.S)

    def bare(m):
        png, width = _png(m.group(1), imgdir)
        return f'![]({png}){{width={width}}}'
    return re.sub(r'<img[^>]*src="([^"]+)"[^>]*>', bare, s)


def convert_paragraph_classes(s):
    s = re.sub(r'<p class="tcap"[^>]*>(.*?)</p>',
               lambda m: '::: {custom-style="Table Caption"}\n' + inline_html(m.group(1)) + '\n:::', s)
    s = re.sub(r'<p class="tnote">(.*?)</p>',
               lambda m: '::: {custom-style="Table Note"}\n' + inline_html(m.group(1)) + '\n:::', s)
    return s


def convert_cover(s, imgdir):
    m = re.search(r'<div class="cover">(.*?)\n</div>\n</div>\n', s, re.S)
    if not m:
        return s
    c = m.group(1)
    img, _ = _png(re.search(r'class="cover-img" src="([^"]+)"', c).group(1), imgdir)
    unit = re.search(r'<div class="cover-unit">(.*?)</div>', c).group(1).split('<br>')
    course = re.search(r'<div class="cover-course">(.*?)</div>', c).group(1)
    title = re.search(r'<div class="cover-title">(.*?)</div>', c).group(1)
    meta = re.findall(r'<p>(.*?)</p>', c, re.S)
    out = []
    for u in unit + [course]:
        out += ['::: {custom-style="Course"}', u.strip(), ':::', '']
    out += ['::: {custom-style="Title"}', title, ':::', '', f'![]({img}){{width=11cm}}', '']
    for p in meta:
        for line in p.split('<br>'):
            out += ['::: {custom-style="Author"}', line.strip(), ':::', '']
    out.append(PAGE_BREAK)
    return s[:m.start()] + '\n'.join(out) + '\n' + s[m.end():]


def convert_titleblock(s):
    m = re.search(r'<div class="titleblock" markdown="1">(.*?)\n</div>\n', s, re.S)
    if not m:
        return s
    tb = m.group(1)
    course = re.search(r'<div class="course">(.*?)</div>', tb).group(1)
    title = re.search(r'^# (.+)$', tb, re.M).group(1)
    meta = re.search(r'<p class="meta">(.*?)</p>', tb, re.S).group(1).split('<br>')
    out = ['::: {custom-style="Course"}', course, ':::', '', '::: {custom-style="Title"}', title, ':::', '']
    for line in meta:
        out += ['::: {custom-style="Author"}', line.strip(), ':::', '']
    return s[:m.start()] + '\n'.join(out) + s[m.end():]


def to_pandoc_md(md, refs, imgdir):
    md = render._strip_callouts(render._strip_front_matter(md))
    citer = render.Citer(refs)
    md = citer.resolve(md)
    md = re.sub(r'<span class="runhead">.*?</span>\n', '', md)
    md = convert_cover(md, imgdir)
    toc = '## Contents {.unnumbered}\n\n' + TOC_FIELD + '\n\n' + PAGE_BREAK + '\n'
    md = re.sub(r'<div class="toc" markdown="1">.*?\n</div>\n', lambda m: toc, md, flags=re.S)
    md = re.sub(r'<div class="abstract" markdown="1">\n(.*?)\n</div>',
                lambda m: '::: {custom-style="Abstract"}\n' + m.group(1).strip() + '\n:::', md, flags=re.S)
    md = convert_equations(md)
    md = convert_figures(md, imgdir)
    md = convert_paragraph_classes(md)
    md = re.sub(r'<div class="[a-z-]+" markdown="1">\n', '', md)
    md = re.sub(r'^</div>\n', '', md, flags=re.M)
    md = inline_html(md)
    md = re.sub(r'(\d)–(\d)', '\\1\u2060–\u2060\\2', md)  # keep number ranges together at line ends
    keys = sorted(citer.cited, key=lambda k: render._fold(refs[k]['apa']))
    bib = '::: {custom-style="Bibliography"}\n' + '\n\n'.join(refs[k]['apa'] for k in keys) + '\n:::'
    md = md.replace('{{REFERENCES}}', bib)
    return md, keys


# ---------- python-docx post-processing ----------

def _font(style, name='Times New Roman', size=11, bold=None, italic=None, color=(0, 0, 0)):
    f = style.font
    f.name, f.size = name, Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    f.color.rgb = RGBColor(*color)
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts')
        rpr.append(rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(a), name)
    for a in ('w:asciiTheme', 'w:hAnsiTheme', 'w:cstheme', 'w:eastAsiaTheme'):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]


def _para(style, align=None, before=0, after=6, line=1.15, left=None, first=None):
    pf = style.paragraph_format
    if align is not None:
        pf.alignment = align
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), line
    if left is not None:
        pf.left_indent = Cm(left)
    if first is not None:
        pf.first_line_indent = Cm(first)


def _field(run, code):
    for kind, text in (('begin', None), (None, code), ('end', None)):
        if kind:
            el = OxmlElement('w:fldChar')
            el.set(qn('w:fldCharType'), kind)
        else:
            el = OxmlElement('w:instrText')
            el.set(qn('xml:space'), 'preserve')
            el.text = text
        run._r.append(el)


def _borders(table):
    tblPr = table._tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement(f'w:{side}')
        e.set(qn('w:val'), 'single')
        e.set(qn('w:sz'), '4')
        e.set(qn('w:color'), '808080')
        b.append(e)
    tblPr.append(b)


def _shade(cell, fill='E8E8E8'):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear')
    sh.set(qn('w:color'), 'auto')
    sh.set(qn('w:fill'), fill)
    tcPr.append(sh)


def style_document(path):
    d = docx.Document(path)
    sec = d.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for side in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'):
        setattr(sec, side, Cm(2.5))
    st = d.styles
    J, L, C = WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER
    for name in ('Normal', 'Body Text', 'First Paragraph', 'Compact'):
        if name in st:
            _font(st[name])
            _para(st[name], J if name != 'Compact' else L, after=6 if name != 'Compact' else 2)
    for name, size in (('Heading 1', 13), ('Heading 2', 11.5)):
        _font(st[name], 'Arial', size, bold=True, italic=False)
        _para(st[name], L, before=12 if name == 'Heading 1' else 8, after=4, line=1.0)
    _font(st['Title'], 'Arial', 16, bold=True)
    _para(st['Title'], L, before=4, after=6, line=1.05)
    for name, size, align in (('Course', 8.5, L), ('Author', 9.5, L), ('Abstract', 10, J),
                              ('Table Caption', 10, L), ('Table Note', 8.5, L), ('Image Caption', 9.5, L),
                              ('Bibliography', 10, L), ('Equation', 11, L)):
        _font(st[name], 'Times New Roman', size, italic=name in ('Table Caption', 'Image Caption'))
        _para(st[name], align, after=2 if name in ('Course', 'Author') else 6, line=1.1)
    _para(st['Abstract'], J, before=8, after=6, line=1.1, left=0.5)
    st['Abstract'].paragraph_format.right_indent = Cm(0.5)
    _para(st['Bibliography'], L, after=4, line=1.1, left=1.27, first=-1.27)
    _para(st['Table Caption'], L, before=8, after=3, line=1.1)
    st['Table Caption'].paragraph_format.keep_with_next = True
    _para(st['Image Caption'], L, before=2, after=10, line=1.1)
    if 'Captioned Figure' in st:
        _para(st['Captioned Figure'], C, before=6, after=0, line=1.0)
    for p in d.paragraphs:
        if p.style.name == 'Equation':
            p.paragraph_format.tab_stops.add_tab_stop(Cm(2), WD_TAB_ALIGNMENT.LEFT)
            p.paragraph_format.tab_stops.add_tab_stop(Cm(16), WD_TAB_ALIGNMENT.RIGHT)
            for r in p.runs:
                if 'EQTAB' in r.text:
                    parts = r.text.split('EQTAB')
                    r.text = ''
                    for i, part in enumerate(parts):
                        if i:
                            r.add_tab()
                        if part:
                            r.add_text(part)
                    if r.font.size is None:
                        r.font.size = Pt(9.5 if parts[-1].startswith('(') and len(parts[-1]) > 5 else 11)
    for tb in d.tables:
        _borders(tb)
        tb.alignment = WD_TABLE_ALIGNMENT.CENTER
        trPr = tb.rows[0]._tr.get_or_add_trPr()
        rh = OxmlElement('w:tblHeader')
        rh.set(qn('w:val'), 'true')
        trPr.append(rh)
        for i, row in enumerate(tb.rows):
            for cell in row.cells:
                if i == 0:
                    _shade(cell)
                for p in cell.paragraphs:
                    p.paragraph_format.alignment = L
                    p.paragraph_format.space_after = Pt(0)
                    p.paragraph_format.line_spacing = 1.0
                    for r in p.runs:
                        r.font.size = Pt(8.5)
                        r.font.name = 'Arial'
                        if i == 0:
                            r.font.bold = True
    for p in d.paragraphs:  # cover: everything before the first page break is centred
        if 'w:br w:type="page"' in p._p.xml:
            break
        p.paragraph_format.alignment = C
    upd = OxmlElement('w:updateFields')
    upd.set(qn('w:val'), 'true')
    d.settings.element.append(upd)
    hdr = sec.header.paragraphs[0]
    hdr.text = 'ME361 – Manufacturing Processes'
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for r in hdr.runs:
        r.font.size, r.font.name = Pt(8), 'Arial'
    ft = sec.footer.paragraphs[0]
    ft.paragraph_format.tab_stops.add_tab_stop(Cm(16), WD_TAB_ALIGNMENT.RIGHT)
    ft.add_run('Forged vs cast crankshafts\t')
    _field(ft.add_run(), 'PAGE')
    ft.add_run(' / ')
    _field(ft.add_run(), 'NUMPAGES')
    for r in ft.runs:
        r.font.size, r.font.name = Pt(8), 'Arial'
    d.core_properties.title = 'Comparative Evaluation of Forged and Cast Automotive Crankshafts'
    d.core_properties.author = 'ME361 group'
    d.save(path)


def build(md_path, refs_path, out_path):
    with open(md_path, encoding='utf-8') as fh:
        md = fh.read()
    with open(refs_path, encoding='utf-8') as fh:
        refs = json.load(fh)
    imgdir = tempfile.mkdtemp(prefix='docx_img_')
    base = os.path.dirname(os.path.abspath(md_path))
    for src in set(re.findall(r'src="([^"]+)"', md)):
        path, dst = os.path.join(base, src), _png(src, imgdir)[0]
        if src.endswith('.svg'):
            subprocess.run(['rsvg-convert', '-d', '300', '-p', '300', '-z', '3', '-b', 'white', path, '-o', dst], check=True)
        else:
            shutil.copy(path, dst)
    pmd, keys = to_pandoc_md(md, refs, imgdir)
    pypandoc.convert_text(pmd, 'docx', format='markdown+pipe_tables+fenced_divs+tex_math_dollars+subscript+superscript',
                          outputfile=out_path, extra_args=['--shift-heading-level-by=-1', '--columns=60'])
    style_document(out_path)
    return keys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('md')
    ap.add_argument('--refs', default=os.path.join(os.path.dirname(HERE), 'refs.json'))
    ap.add_argument('-o', '--out', required=True)
    a = ap.parse_args()
    keys = build(a.md, a.refs, a.out)
    print(f'written: {a.out} ({len(keys)} references)')


if __name__ == '__main__':
    main()
