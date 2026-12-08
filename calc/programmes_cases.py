"""Tests for calc/programmes.py. Run: cd calc && python -m pytest -q programmes_cases.py"""
import pytest

import component_sn as csn
import programmes as pg
from inputs import load

I = load()
R = pg.run(I)
ROWS = {r["id"]: r for r in R["pairs"]}


def test_every_pair_ratio_is_forged_over_cast():
    for r in R["pairs"]:
        assert r["ratio"] == pytest.approx(r["forged"] / r["cast"])


def test_williams_pair_uses_censored_component_fit():
    w = ROWS["williams_unrolled"]
    assert w["forged"] == pytest.approx(csn.fit_line(csn.load_tests("forged"))["M_1e6_Nm"])
    assert w["cast"] == pytest.approx(csn.fit_line(csn.load_tests("cast"))["M_1e6_Nm"])


def test_pichard_like_for_like_pairs():
    assert ROWS["pichard_rolled_9kN"]["ratio"] == pytest.approx(3715 / 2935)
    assert ROWS["pichard_rolled_12kN"]["ratio"] == pytest.approx(4472 / 2935)
    assert ROWS["pichard_nitrided"]["ratio"] == pytest.approx(3480 / 2230)


def test_chatterley_pair_rolled_iron_against_forged():
    assert ROWS["chatterley_rolled_iron"]["ratio"] == pytest.approx(1050 / 800)


def test_cevik_pair_is_the_only_one_below_parity():
    below = [r["id"] for r in R["pairs"] if r["ratio"] < 1]
    assert below == ["cevik_unrolled", "cevik_rolled"]


def test_measured_rolling_factors_for_iron():
    f = R["rolling_factor_iron"]
    assert f["pichard_DI"] == pytest.approx(2935 / 1500)
    assert f["chatterley_ADI"] == pytest.approx(750 / 500)
    assert f["cevik_GJS800"] == pytest.approx(806.74 / 193.60, rel=0.005)


def test_range_excludes_cevik_and_spans_like_for_like_pairs():
    lo, hi = R["ratio_range_excluding_cevik"]
    rs = [r["ratio"] for r in R["pairs"] if not r["id"].startswith("cevik")]
    assert (lo, hi) == (pytest.approx(min(rs)), pytest.approx(max(rs)))
    assert 1.2 < lo < 1.3 and 2.0 < hi < 2.1


def test_every_pichard_4h_nitrided_steel_is_paired_with_the_4h_nitrided_iron():
    # 1042 and 35MV7 were nitrided 4 h like the iron; 32CDV13 (7 h) is not like for like
    assert ROWS["pichard_nitrided"]["ratio"] == pytest.approx(3480 / 2230)
    assert ROWS["pichard_nitrided_35MV7"]["ratio"] == pytest.approx(4660 / 2230)
    assert not any("32CDV13" in r["treatment"] for r in R["pairs"])
