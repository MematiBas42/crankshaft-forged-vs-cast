"""Tests for render.py (the file name is deliberately not test_*; pytest.ini collects *_cases.py).

Run: cd build && python3 -m unittest render_cases -v
"""
import unittest

import render as r

REFS = {
    'wei2021': {'apa': 'Wei, L., Choy, Y. S., Cheung, C. S., & Chu, H. K. (2021). Title one. *Wear*, *466–467*, 203577.'},
    'eriksson2000': {'apa': 'Eriksson, M., & Jacobson, S. (2000). Title two. *Tribology International*, *33*(12), 817–827.'},
    'zhengAL2026': {'apa': 'Zheng, K., Liu, Y., Hu, J., Ren, Z., Lin, Y., & Cheng, Y. (2026). Title three. *CJME*, *39*, 100243.'},
    'zhengRM2026': {'apa': 'Zheng, K., Zheng, F., Lin, J., Ren, Z., & Lin, Y. (2026). Title four. *Tribology International*, *214*, 111324.'},
    'zheng2025': {'apa': 'Zheng, K., Min, Z., Zhang, F., Ren, Z., & Lin, Y. (2025). Title five. *CJME*, *38*(1).'},
    'oncul2025': {'apa': 'Öncül, M., Atagür, M., Atan, E., & Ersoy, K. (2025). Title six. *Polymer Composites*, *46*(4), 3655–3667.'},
    'euro7': {'apa': 'Regulation (EU) 2024/1257 of the European Parliament and of the Council. (2024). Official Journal of the European Union.', 'label': 'Regulation (EU) 2024/1257', 'year': '2024'},
}


class LabelTests(unittest.TestCase):
    def setUp(self):
        self.c = r.Citer(REFS)

    def test_three_plus_authors_use_et_al(self):
        self.assertEqual(self.c.label('wei2021'), ('Wei et al.', '2021'))

    def test_two_authors_use_ampersand_in_parentheses_and_and_in_narrative(self):
        self.assertEqual(self.c.label('eriksson2000'), ('Eriksson & Jacobson', '2000'))
        self.assertEqual(self.c.cite_narrative('eriksson2000'), 'Eriksson and Jacobson (2000)')

    def test_same_first_author_and_year_get_more_names(self):
        self.assertEqual(self.c.label('zhengAL2026')[0], 'Zheng, Liu, et al.')
        self.assertEqual(self.c.label('zhengRM2026')[0], 'Zheng, Zheng, et al.')

    def test_same_first_author_different_year_stays_short(self):
        self.assertEqual(self.c.label('zheng2025'), ('Zheng et al.', '2025'))

    def test_explicit_label_for_institutional_author(self):
        self.assertEqual(self.c.label('euro7'), ('Regulation (EU) 2024/1257', '2024'))


class MarkupTests(unittest.TestCase):
    def setUp(self):
        self.c = r.Citer(REFS)

    def test_parenthetical_group_is_alphabetical_and_semicolon_separated(self):
        out = self.c.resolve('See [@wei2021; @eriksson2000].')
        self.assertEqual(out, 'See (Eriksson & Jacobson, 2000; Wei et al., 2021).')

    def test_diacritics_ignored_in_sorting(self):
        out = self.c.resolve('[@wei2021; @oncul2025]')
        self.assertEqual(out, '(Öncül et al., 2025; Wei et al., 2021)')

    def test_narrative_citation(self):
        self.assertEqual(self.c.resolve('@wei2021 showed'), 'Wei et al. (2021) showed')

    def test_email_addresses_are_not_citations(self):
        self.assertEqual(self.c.resolve('mail a@b.com'), 'mail a@b.com')

    def test_unknown_key_raises(self):
        with self.assertRaises(r.CitationError):
            self.c.resolve('[@nobody1999]')

    def test_cited_keys_tracked_in_first_use_order(self):
        self.c.resolve('[@wei2021] and @eriksson2000 and [@wei2021]')
        self.assertEqual(self.c.cited, ['wei2021', 'eriksson2000'])


class ReferenceListTests(unittest.TestCase):
    def test_only_cited_keys_alphabetical_without_diacritics(self):
        c = r.Citer(REFS)
        c.resolve('[@wei2021; @oncul2025; @eriksson2000]')
        html = c.reference_list_html()
        self.assertLess(html.index('Eriksson'), html.index('Öncül'))
        self.assertLess(html.index('Öncül'), html.index('Wei'))
        self.assertNotIn('Zheng', html)

    def test_italics_rendered_in_reference_html(self):
        c = r.Citer(REFS)
        c.resolve('[@wei2021]')
        self.assertIn('<em>Wear</em>', c.reference_list_html())

    def test_uncited_registered_refs_are_reported_in_strict_mode(self):
        c = r.Citer(REFS)
        c.resolve('[@wei2021]')
        self.assertIn('eriksson2000', c.uncited())


class DocumentTests(unittest.TestCase):
    def test_build_html_places_reference_list_and_strips_front_matter_and_callouts(self):
        md = ('---\ntags: [x]\n---\n# Title\n\n> [!warning] internal\n> secret note\n\n'
              'Body [@wei2021].\n\n## References\n\n{{REFERENCES}}\n')
        html = r.build_html(md, REFS, title='T', strict=False)
        self.assertNotIn('tags:', html)
        self.assertNotIn('secret note', html)
        self.assertIn('Wei, L.', html)
        self.assertNotIn('{{REFERENCES}}', html)

    def test_strict_mode_fails_on_uncited_references(self):
        md = '# T\n\nBody [@wei2021].\n\n## References\n\n{{REFERENCES}}\n'
        with self.assertRaises(r.CitationError):
            r.build_html(md, REFS, title='T', strict=True)


if __name__ == '__main__':
    unittest.main()
