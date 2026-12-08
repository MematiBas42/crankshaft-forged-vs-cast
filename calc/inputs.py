"""Load calc/inputs.csv; every value carries its source key."""
import csv
from pathlib import Path

CSV = Path(__file__).with_name("inputs.csv")


class Inputs:
    def __init__(self, rows):
        self.rows = rows

    def __getitem__(self, name):
        return float(self.rows[name]["value"])

    def src(self, name):
        return self.rows[name]["source"]


def load(path=CSV) -> Inputs:
    with open(path, newline="", encoding="utf-8") as fh:
        return Inputs({r["name"]: r for r in csv.DictReader(fh)})
