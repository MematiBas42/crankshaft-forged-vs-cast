#!/usr/bin/env python3
"""Markdown with pandoc-style citation keys -> HTML, with APA 7 in-text citations and reference list.

Syntax: [@a; @b] parenthetical, @a narrative. The {{REFERENCES}} placeholder lists only the cited
sources, alphabetically (diacritics ignored). An undefined key, or (with --strict) an uncited
source, raises CitationError. YAML front matter and '> [!...]' callout blocks are stripped.

Usage: python3 render.py doc.md --refs refs.json -o out/doc.html [--strict] [--title T]
"""
import argparse
import html as htmllib
import json
import os
import re
import sys
import unicodedata

import markdown

HERE = os.path.dirname(os.path.abspath(__file__))


class CitationError(Exception):
    pass


def _fold(s):
    s = unicodedata.normalize('NFKD', s)
    return ''.join(c for c in s if not unicodedata.combining(c)).lower()


def _parse_apa(apa):
    m = re.search(r'\((\d{4}[a-z]?|n\.d\.)\)', apa)
    year = m.group(1) if m else 'n.d.'
    authors = apa[:m.start()].strip() if m else ''
    parts = re.split(r'(?<=\.),\s*(?:&\s*)?', authors)
    surnames = [p.split(',')[0].strip() for p in parts if p.strip()]
    return surnames, year


class Citer:
    def __init__(self, refs):
        self.refs = refs
        self.cited = []
        self._info = {}
        for k, v in refs.items():
            surnames, year = _parse_apa(v['apa'])
            self._info[k] = {'surnames': surnames, 'year': v.get('year', year), 'label': v.get('label')}
        self._extra = self._disambiguation_depth()

    def _disambiguation_depth(self):
        """Extra surnames to add for records with >=3 authors that share (first author, year) (APA 7 §8.17)."""
        depth = {k: 1 for k in self._info}
        groups = {}
        for k, i in self._info.items():
            if not i['label'] and len(i['surnames']) >= 3:
                groups.setdefault((i['surnames'][0], i['year']), []).append(k)
        for keys in groups.values():
            if len(keys) < 2:
                continue
            for n in range(1, 6):
                names = {k: tuple(self._info[k]['surnames'][:n]) for k in keys}
                if len(set(names.values())) == len(keys):
                    for k in keys:
                        depth[k] = n
                    break
        return depth

    def label(self, key):
        try:
            i = self._info[key]
        except KeyError:
            raise CitationError(f'undefined citation key: {key}')
        if i['label']:
            return i['label'], i['year']
        s = i['surnames']
        if len(s) == 1:
            return s[0], i['year']
        if len(s) == 2:
            return f'{s[0]} & {s[1]}', i['year']
        n = self._extra.get(key, 1)
        return ', '.join(s[:n]) + ', et al.' if n > 1 else f'{s[0]} et al.', i['year']

    def _track(self, key):
        if key not in self.cited:
            self.cited.append(key)

    def cite_narrative(self, key):
        name, year = self.label(key)
        self._track(key)
        return f"{name.replace(' & ', ' and ')} ({year})"

    def cite_group(self, keys):
        items = []
        for k in keys:
            name, year = self.label(k)
            self._track(k)
            items.append((_fold(name), year, f'{name}, {year}'))
        return '(' + '; '.join(t for _, _, t in sorted(items)) + ')'

    def resolve(self, text):
        def group(m):
            return self.cite_group(re.findall(r'@([A-Za-z][\w-]*)', m.group(1)))
        text = re.sub(r'\[(@[A-Za-z][\w-]*(?:\s*;\s*@[A-Za-z][\w-]*)*)\]', group, text)
        text = re.sub(r'(?<![\w@./-])@([A-Za-z][\w-]*)', lambda m: self.cite_narrative(m.group(1)), text)
        return text

    def uncited(self):
        return sorted(k for k in self.refs if k not in self.cited)

    def reference_list_html(self):
        keys = sorted(self.cited, key=lambda k: _fold(self.refs[k]['apa']))
        out = []
        for k in keys:
            inner = markdown.markdown(self.refs[k]['apa'])
            inner = re.sub(r'^<p>|</p>$', '', inner.strip())
            out.append(f'<p class="ref">{inner}</p>')
        return '\n'.join(out)


def _strip_front_matter(md):
    return re.sub(r'\A---\n.*?\n---\n', '', md, flags=re.S)


def _strip_callouts(md):
    out, skip = [], False
    for line in md.split('\n'):
        if line.startswith('> [!'):
            skip = True
            continue
        if skip and line.startswith('>'):
            continue
        skip = False
        out.append(line)
    return '\n'.join(out)


def build_html(md, refs, title, strict=False, css=None):
    md = _strip_callouts(_strip_front_matter(md))
    citer = Citer(refs)
    body_md = citer.resolve(md)
    if strict and citer.uncited():
        raise CitationError('uncited references: ' + ', '.join(citer.uncited()))
    body = markdown.markdown(body_md, extensions=['tables', 'sane_lists', 'attr_list', 'md_in_html'])
    body = body.replace('<p>{{REFERENCES}}</p>', citer.reference_list_html())
    if css is None:
        p = os.path.join(HERE, 'style.css')
        css = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
    return (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
            f'<title>{htmllib.escape(title)}</title><style>\n{css}\n</style></head><body>\n{body}\n</body></html>\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('md')
    ap.add_argument('--refs', default=os.path.join(HERE, '..', 'refs.json'))
    ap.add_argument('-o', '--out', required=True)
    ap.add_argument('--title', default='ME361')
    ap.add_argument('--strict', action='store_true')
    a = ap.parse_args()
    refs = json.load(open(a.refs, encoding='utf-8'))
    try:
        html = build_html(open(a.md, encoding='utf-8').read(), refs, a.title, a.strict)
    except CitationError as ex:
        print('HATA:', ex, file=sys.stderr)
        sys.exit(1)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(a.out, 'w', encoding='utf-8').write(html)
    print('written:', a.out)


if __name__ == '__main__':
    main()
