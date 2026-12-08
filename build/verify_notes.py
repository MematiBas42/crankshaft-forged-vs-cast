#!/usr/bin/env python3
"""Check that the quotes in the paper notes occur verbatim in the source text.

Note JSON: {"key", "source_file", ...}; every object with a "quote" field at any depth is checked.
If it also has a "value" field, every number in the value must appear in the quote.
The source texts are not distributed (copyright); put your own copy at the path in "source_file".

Usage: python3 verify_notes.py <notes.json> [...]   (exit code 1 on any error)
"""
import json
import re
import sys

MIN_QUOTE = 25


def _alnum(s):
    s = re.sub(r'-\s*\n\s*', '', s)  # hyphenation at line ends
    s = s.replace('\u2212', '-').replace('\u2013', '-').replace('\u2014', '-')
    return re.sub(r'[^0-9a-z\u00c0-\u024f.]+', '', s.lower())


def quote_in_source(quote, source):
    if len(re.sub(r'\s+', '', quote)) < MIN_QUOTE:
        return False
    return _alnum(quote) in _alnum(source)


def _walk(node, path=''):
    if isinstance(node, dict):
        if 'quote' in node:
            yield path, node
        for k, v in node.items():
            yield from _walk(v, f'{path}.{k}' if path else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _walk(v, f'{path}[{i}]')


def validate(notes_path):
    try:
        notes = json.load(open(notes_path, encoding='utf-8'))
        source = open(notes['source_file'], encoding='utf-8', errors='replace').read()
    except Exception as ex:
        return [f'{notes_path}: could not be read ({ex})']
    errors = []
    for path, node in _walk(notes):
        q = node.get('quote') or ''
        if not quote_in_source(q, source):
            errors.append(f"{path}: quote not in source or too short: {q[:70]!r}")
            continue
        for num in re.findall(r'\d+(?:[.,]\d+)?', str(node.get('value', ''))):
            if num.replace(',', '.') not in q.replace(',', '.'):
                errors.append(f"{path}: value {num} not in quote")
    return errors


if __name__ == '__main__':
    bad = 0
    for p in sys.argv[1:]:
        errs = validate(p)
        print(('OK   ' if not errs else 'HATA ') + p)
        for e in errs:
            print('   -', e)
        bad += bool(errs)
    sys.exit(1 if bad else 0)
