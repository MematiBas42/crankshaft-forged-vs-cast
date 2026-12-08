"""Tests for verify_notes.py (the file name is deliberately not test_*; pytest.ini collects *_cases.py).

Run: cd build && python3 -m unittest verify_notes_cases -v
"""
import json
import os
import tempfile
import unittest

import verify_notes as vn

SRC = (
    "The coefficients of fric-\ntion (COFs) of the Cu-free brake materials are lower than that of the "
    "Cu-containing brake material at low and medium loads.  Cu-free brake materials present larger "
    "specific wear rates (2.1 × 10−7 mm3/Nm) than the reference."
)


class QuoteMatchTests(unittest.TestCase):
    def test_exact_substring_passes(self):
        self.assertTrue(vn.quote_in_source("Cu-free brake materials present larger specific wear rates", SRC))

    def test_hyphenated_linebreak_and_whitespace_are_ignored(self):
        self.assertTrue(vn.quote_in_source("The coefficients of friction (COFs) of the Cu-free brake materials", SRC))

    def test_case_and_markdown_noise_ignored(self):
        self.assertTrue(vn.quote_in_source("**cu-free** brake materials PRESENT larger specific wear", SRC))

    def test_paraphrase_is_rejected(self):
        self.assertFalse(vn.quote_in_source("Cu-free pads wear faster than the reference at all loads", SRC))

    def test_too_short_quote_is_rejected(self):
        self.assertFalse(vn.quote_in_source("Cu-free", SRC))


class NotesValidationTests(unittest.TestCase):
    def _write(self, d, notes, src=SRC):
        sp = os.path.join(d, 'src.txt')
        open(sp, 'w', encoding='utf-8').write(src)
        notes = dict(notes, source_file=sp)
        np_ = os.path.join(d, 'n.json')
        json.dump(notes, open(np_, 'w'))
        return np_

    def test_valid_notes_have_no_errors(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._write(d, {"key": "a", "findings": [
                {"claim": "Cu-free lower COF", "quote": "COFs) of the Cu-free brake materials are lower than that of the Cu-containing"}]})
            self.assertEqual(vn.validate(p), [])

    def test_fabricated_quote_is_reported_with_path(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._write(d, {"key": "a", "findings": [
                {"claim": "x", "quote": "Carbon fibre reduced particle number emissions by 40 percent"}]})
            errs = vn.validate(p)
            self.assertEqual(len(errs), 1)
            self.assertIn('findings[0]', errs[0])

    def test_number_must_appear_in_its_quote(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._write(d, {"key": "a", "numbers": [
                {"what": "wear", "value": "9.9", "quote": "present larger specific wear rates (2.1 × 10−7 mm3/Nm) than the reference"}]})
            errs = vn.validate(p)
            self.assertTrue(any('9.9' in e for e in errs))

    def test_nested_quotes_are_checked(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._write(d, {"key": "a", "emissions": {"measured": True, "claim": "c", "quote": "totally invented sentence about particles"}})
            self.assertEqual(len(vn.validate(p)), 1)

    def test_missing_source_file_is_error(self):
        with tempfile.TemporaryDirectory() as d:
            np_ = os.path.join(d, 'n.json')
            json.dump({"key": "a", "source_file": "/nonexistent.txt", "findings": []}, open(np_, 'w'))
            self.assertTrue(vn.validate(np_))


if __name__ == '__main__':
    unittest.main()
