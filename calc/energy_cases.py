"""Tests for calc/energy.py. Run: cd calc && python -m pytest -q energy_cases.py"""
import pytest

import energy as e
from inputs import load

I = load()
R = e.per_part(I)
K = I["grid_primary_factor"] / 3.6  # primary per unit of onsite electricity


def test_bar_primary_energy_chains_eaf_casting_and_section_rolling():
    gas = 0.51 + 0.09 + 2.08
    elec = 1.65 + 0.13 + 0.43
    assert R["bar_MJ_per_kg"] == pytest.approx(gas + K * elec)


def test_bar_energy_below_worldsteel_cradle_to_gate_value():
    # process-energy chain excludes upstream supply (electrodes, alloys): must stay below the LCI value
    assert 0.5 * I["steel_eaf_lci_primary"] < R["bar_MJ_per_kg"] < I["steel_eaf_lci_primary"]


def test_forging_plant_range_from_bee_sec():
    onsite = 0.165 * 41.868
    assert R["forge_plant_MJ_per_kg"]["hi"] == pytest.approx(onsite * K)
    assert R["forge_plant_MJ_per_kg"]["lo"] == pytest.approx(onsite * (0.47 * K + 0.53))


def test_forged_part_energy_is_bar_on_billet_plus_plant_on_part():
    b = R["forged"]["billet_kg"]
    assert b == pytest.approx(3.80 * 10.8 / 7)
    for s in ("lo", "hi"):
        assert R["forged"][s] == pytest.approx(R["bar_MJ_per_kg"] * b + R["forge_plant_MJ_per_kg"][s] * 3.80)


def test_cast_range_is_jones_foundry_subtotals_per_shipped_kg():
    assert R["cast"]["lo"] == pytest.approx(15.61 * 3.58)
    assert R["cast"]["hi"] == pytest.approx(29.03 * 3.58)


def test_same_boundary_ranges_do_not_overlap():
    assert R["cast"]["hi"] < R["forged"]["lo"]


def test_bee_heater_cross_check_with_plant_data():
    # Ciupitu's 0.440 kWh/kg heated lies inside the BEE audit range 375-580 kWh/t
    assert 0.375 <= I["forging_heating_kwh_per_kg"] <= 0.580


def test_forging_material_yield_matches_ductile_iron_part_yield():
    y = I["forging_net_mass_ref"] / I["forging_gross_mass_ref"]
    assert y == pytest.approx(I["part_yield_ductile_iron"], abs=0.005)
